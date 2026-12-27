"""Soundtrack for the one-shot: voice + original music + layered CC0 samples, all driven by data/events.json.
Usage: python sound.py <samples_dir> <out.wav>     (samples: see samples.md)"""
import json,os,sys,subprocess,numpy as np,soundfile as sf
from scipy.signal import fftconvolve
from pedalboard import Pedalboard,Reverb,HighpassFilter,LowpassFilter,Compressor,Limiter,HighShelfFilter,LowShelfFilter,PeakFilter,Distortion,LadderFilter,Delay,Chorus,Gain,Resample
H=os.path.dirname(os.path.abspath(__file__));SD,OUT=sys.argv[1:3];SR=48000;rng=np.random.default_rng(11)
cue=json.load(open(H+'/data/cues.json'));EV=sorted(json.load(open(H+'/data/events.json')),key=lambda e:e['t']);PC=json.load(open(H+'/data/pace.json'));END=PC['end'];BT=PC['beat'];_s=np.array(PC['s']);_f=np.append(np.arange(len(_s)-1)/PC['fps'],PC['film_end'])
S=lambda f:float(np.interp(f,_f,_s));FT=lambda t:float(np.interp(t,_s,_f))      # film time <-> screen time (see pace.py)
N=int(round(END*SR));PADN=N+4*SR
bus={k:np.zeros((PADN,2)) for k in ('fx','rev','sub','drum','bass','keys','amb')}
MLEV,MDIP,MCUT=[float(os.environ.get(k,d)) for k,d in (('MLEV','-2'),('MDIP','-2.5'),('MCUT','-5'))]          # music level, how far it steps back under the voice, tone room for the voice
tt=lambda d:np.arange(int(d*SR))/SR;db=lambda x:10**(x/20)
def st(x):return x if x.ndim==2 else np.repeat(x[:,None],2,1)
def put(b,x,t,g=0,pan=0,rev=None):                                   # g, rev in dB
    x=st(x)*db(g);x=x*np.array([np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4)])*1.414;i=int(round(t*SR))
    if i<0:i+=N                                                     # wraps round the loop
    n=min(len(x),PADN-i);bus[b][i:i+n]+=x[:n]
    if rev is not None:bus['rev'][i:i+n]+=x[:n]*db(rev)
_c={}
def smp(name,pitch=0,dur=None,off=0,fade=.03,rev=False):               # pitch in semitones by resampling
    k=(name,off);
    if k not in _c:
        x,sr=sf.read(f'{SD}/{name}',always_2d=True);x=x[:,:2] if x.shape[1]>1 else np.repeat(x,2,1);x=x[int(off*sr):]
        e=np.abs(x).max(1);s=np.argmax(e>.05*e.max());x=x[max(0,s-20):];_c[k]=(x/np.abs(x).max(),sr)
    x,sr=_c[k];r=sr/SR*2**(pitch/12);n=int(len(x)/r)-1;
    if dur:n=min(n,int(dur*SR))
    p=np.arange(n)*r;y=np.stack([np.interp(p,np.arange(len(x)),x[:,c]) for c in (0,1)],1);f=min(int(fade*SR),n//2)
    if f:y[-f:]*=np.linspace(1,0,f)[:,None]
    return y[::-1].copy() if rev else y/max(1e-6,np.abs(y).max())
def fft_bp(x,lo,hi):
    X=np.fft.rfft(x,axis=0);f=np.fft.rfftfreq(len(x),1/SR);g=1/np.sqrt(1+(lo/np.maximum(f,1))**8)/np.sqrt(1+(f/hi)**8);return np.fft.irfft(X*(g[:,None] if x.ndim==2 else g),len(x),axis=0)
def sweep(d,f0,f1,peak=.55,q=.9,shape=2.):                            # stereo noise whose band glides f0→f1, overlap-add
    n=int(d*SR);hop=512;L=2048;y=np.zeros((n+L,2));win=np.hanning(L);nz=rng.normal(size=(n+L,2));f=np.fft.rfftfreq(L,1/SR)
    for i in range(0,n,hop):
        k=i/n;c=f0*(f1/f0)**k;g=np.exp(-.5*(np.log2(np.maximum(f,20)/c)/q)**2);y[i:i+L]+=np.fft.irfft(np.fft.rfft(nz[i:i+L]*win[:,None],axis=0)*g[:,None],axis=0)*win[:,None]
    k=np.arange(n)/n;e=np.where(k<peak,(k/peak)**shape,((1-k)/(1-peak))**(shape*.8));y=y[:n]*e[:,None];return y/np.abs(y).max()
def pan_lr(x,a,b):k=np.linspace(a,b,len(x));return x*np.stack([np.cos((k+1)*np.pi/4),np.sin((k+1)*np.pi/4)],1)*1.414
def boom(d=1.4,f0=120,f1=36,k=9,dec=3.2):t=tt(d);x=np.sin(2*np.pi*(f1*t+(f0-f1)*(1-np.exp(-k*t))/k))*np.exp(-dec*t);x=np.tanh(x*1.8)/.95;m=int(.02*SR);x[-m:]*=np.linspace(1,0,m);return x
def whoosh(d,up=1,g=0,t=0,pan=None,rev=-14):
    s=pan if pan is not None else (1 if rng.random()>.5 else -1)*.8;a=sweep(d,380,3600) if up>0 else sweep(d,3200,300);b=smp('misc/airwhoosh.wav',rng.uniform(2,6),d,off=[.6,1.7,2.8,3.9][rng.integers(4)],fade=d*.4);b*=np.sin(np.linspace(0,np.pi,len(b)))[:,None]
    n=min(len(a),len(b));put('fx',pan_lr(a[:n]*.8+b[:n]*.6,-s,s),t-d*.55,g,0,rev);t2=tt(d);put('sub',np.sin(2*np.pi*(70*t2-22*t2*t2/d))*np.sin(np.pi*t2/d)**2,t-d*.55,g-7)
SCALE=[62,65,67,69,72,74,77,79,81,84]                                # D minor pentatonic
hz=lambda m:440*2**((m-69)/12)
def bell(m,d=.5,br=1.,at=.002):t=tt(d);f=hz(m);x=np.sin(2*np.pi*f*t+br*1.6*np.exp(-t*18)*np.sin(2*np.pi*f*3.01*t))*np.exp(-t*5.5/d)+.25*np.sin(2*np.pi*2*f*t)*np.exp(-t*14/d);return x*np.minimum(1,t/at)
def rx(L):return L[rng.integers(len(L))]
B='breaking/bfh1_';S1='sfx1/';S2='sfx2/sfx100v2_';WD='wood/'

# ---------- effects ----------
pops=0
for e in EV:
    t,ty,g,F=e['t'],e['type'],20*np.log10(max(.05,e['g'])),e['f'];pn=rng.uniform(-.35,.35)
    if ty=='whoosh':whoosh(rng.uniform(.42,.62),1 if rng.random()>.4 else -1,g-9,t+.02)
    elif ty=='pop':
        m=SCALE[(pops*3+pops//4)%7+1];pops+=1;put('fx',smp(rx([S1+'plop_01.ogg',S1+'plop_02.ogg','ui/rollover2.wav']),rng.uniform(3,8)),t-.01,g-15,pn,-16);put('fx',bell(m,.32,.7),t,g-17,pn,-8)
    elif ty=='slam':
        put('fx',smp(rx([S1+'slam_01.ogg',S1+'slam_02.ogg',S1+'slam_03.ogg',S1+'slam_07.ogg']),rng.uniform(-3,1)),t+.05,g-5,pn,-12);put('fx',smp(B+rx(['hit_01','hit_02','hit_06','hit_07','hit_12'])+'.ogg',-2),t+.05,g-7,-pn,-14);put('sub',boom(.55,150,48,16,7),t+.05,g-4);put('fx',sweep(.20,500,2600,.9),t-.13,g-15)
    elif ty=='smash':
        t+=.06;put('sub',boom(1.7,140,33,8,2.6),t,0);put('fx',smp('bang/cannon_02.ogg',-2),t,-4 if F<5 else -9,0,-8);put('fx',smp(B+'rock_breaking_01.ogg',-3),t+.01,-5 if F<5 else -11,-.3,-12);put('fx',smp(B+'hit_02.ogg',-5),t,-4,.2)
        if F<5:
            for n,d,p,k in [('glass_breaking_04',.03,.4,-7),('glass_breaking_06',.12,-.5,-9),('glass_falling_02',.30,.6,-10),('rock_falling_01',.2,-.4,-7),('glass_falling_04',.55,-.6,-12)]:put('fx',smp(B+n+'.ogg',rng.uniform(-2,2)),t+d,k,p,-12)
        else:put('fx',smp(S1+'spring_01.ogg',2),t+.05,-13,.4,-10);put('fx',smp(WD+'wood_slam_02.ogg',-4),t,-4,.3)
    elif ty=='thud':put('fx',smp(WD+'wood_slam_01.ogg',-5),t+.1,-6,pn,-14);put('sub',boom(.4,130,50,18,9),t+.1,-6);put('fx',smp(WD+'metal_falling_02.ogg',3),t+.13,-20,.3,-12)
    elif ty=='stone':put('fx',smp(S2+'stones_0%d.ogg'%rng.integers(1,4),-5),t+.05,g-3,pn,-15);put('fx',smp(B+rx(['rock_falling_02','rock_falling_05','rock_falling_08'])+'.ogg',-4),t+.05,g-6,-pn,-15);put('sub',boom(.5,110,42,14,7),t+.05,g-4)
    elif ty=='rubble':
        for i in range(9):put('fx',smp(B+rx(['rock_falling_01','rock_falling_03','rock_falling_06','rock_falling_09','rock_breaking_02']) +'.ogg',rng.uniform(-6,0)),t+i*.085+rng.uniform(0,.03),-6-i*.7,rng.uniform(-.7,.7),-14)
        put('sub',boom(.9,90,36,8,4),t+.12,-4)
    elif ty=='coins':
        put('fx',smp(S1+'slam_06.ogg',-6),t,-3,0,-14)
        for i in range(15):put('fx',smp(rx(['rpg/RPG_Sound_Pack_inventory_coin.wav','rpg/RPG_Sound_Pack_inventory_coin3.wav','rpg/RPG_Sound_Pack_inventory_metal-small2.wav','rpg/RPG_Sound_Pack_inventory_coin2.wav']),rng.uniform(-1,5)),t+.02+(i/15)**1.4*.85+rng.uniform(0,.03),-9-i*.6,rng.uniform(-.8,.8),-10)
        for d in (.08,.2,.33):put('fx',smp(S1+'paper_0%d.ogg'%rng.integers(1,5),2),t+d,-14,rng.uniform(-.6,.6))
    elif ty=='shout':
        for i in range(3):put('fx',sweep(.34,900,2600,.12,.5,1.2),t+i*.09,-14-i*3,(-.6,.6,0)[i],-6)
        put('fx',smp('bang/bang_07.ogg',-3),t+.03,-10,0,-8)
    elif ty=='spin':
        x=sweep(.95,260,3000,.6,1.1);a=np.linspace(0,2*np.pi*1.5,len(x));x=x*np.stack([1+.8*np.sin(a),1-.8*np.sin(a)],1);put('fx',x,t-.2,-7,0,-10);[put('fx',smp('rpg/RPG_Sound_Pack_battle_swing.wav',-5+i),t+i*.13,-10,(-1)**i*.7,-8) for i in range(4)]
    elif ty=='swipe':put('fx',smp('swish/swishes_swish-%d.wav'%rng.integers(7,10),-9),t+.02,-6,pn,-12);put('fx',sweep(.30,700,3800,.45),t-.02,-10,0,-12);put('fx',smp('ui/switch12.wav'),t+.26,-14)
    elif ty=='launch':put('fx',smp(S1+'spring_06.ogg',-1),t,-10,-.3,-10);put('fx',sweep(.8,300,5200,.3),t,-9,-.2,-8);x=tt(.7);put('fx',np.sin(2*np.pi*(260*x+700*x*x))*np.exp(-x*4)*np.minimum(1,x*60),t,-20,-.3,-6)
    elif ty=='scrub':put('fx',sweep(.13,2400,4200,.5,.5),t,-10,.3);put('fx',sweep(.12,3600,1900,.5,.5),t+.105,-12,.2);put('fx',smp('water/slime_1%d.ogg'%rng.integers(1,5),4),t,-17,.2)
    elif ty=='bubble':put('fx',smp('water/bubble_01.ogg',3),t-.05,-9,.2,-8);put('fx',smp('water/bubble_02.ogg',6),t+.12,-10,-.3,-8);put('fx',smp(S1+'plop_01.ogg',-3),t+.36,-5,0,-6)
    elif ty=='tick':put('fx',smp('ui/click2.wav',4),t,g-6,pn);put('fx',bell(86,.08,1.5),t,g-13,pn)
    elif ty=='suck':x=sweep(.62,400,7500,.97,1.3,2.6);put('fx',x,t-.10,-4);x=smp('bang/cannon_01.ogg',2,.6,rev=True);put('fx',x,t+.52-len(x)/SR,-9,0,-12)
    elif ty=='boom':
        big=F<30;put('sub',boom(2.2,150,32,7,2.0),t,1 if big else -4);put('fx',smp('bang/cannon_02.ogg',-4),t,-4 if big else -14,0,-6);put('fx',smp('bang/fw_04.ogg',-1),t+.05,-12,.3,-6);put('fx',sweep(1.6,6500,1500,.03,1.4,1.5),t,-12 if big else -20,0,-6)
        for i,m in enumerate([62,69,74,77,81,86] if big else [65,69,72,77]):put('keys',bell(m,2.2,1.2),t+i*.012,-11,(i-2.5)*.25,-4)
    elif ty=='riser_end':
        for i in range(18):put('fx',bell(rx([86,89,91,93,96,98]),.5,.3),t+.1+rng.uniform(0,1.1),-26,rng.uniform(-.9,.9),-4)
    elif ty=='flip':put('fx',smp(WD+'metal_spring_01.ogg',-3),t+.02,-13,.2,-10);x=sweep(.55,3400,260,.5);put('fx',x,t-.05,-8,0,-10)
    elif ty=='stroke':
        put('fx',sweep(.17,2300+rng.uniform(-300,500),3600,.5,.5),t,-13,.3-F%1*.4);put('fx',sweep(.05,4200,3000,.3,.5),t+.16,-17,.2)
        if F<30.4:put('fx',smp(S1+'paper_03.ogg'),t,-14,-.2)
    elif ty=='shutter':put('fx',smp('ui/switch12.wav',2),t+.04,-2,0,-16);put('fx',smp(WD+'lock_open_01.ogg',7,.18),t+.05,-8,.1);put('fx',smp('ui/switch26.wav',4),t+.115,-3,0,-14);put('fx',sweep(.5,1800,7000,.9),t+.12,-18)
    elif ty=='snap':put('fx',smp('ui/switch%d.wav'%rx([12,26,28]),rng.uniform(1,6)),t,g-3,rng.uniform(-.7,.7),-16);put('fx',smp(WD+'wood_hit_0%d.ogg'%rng.integers(1,8),5),t,g-7,pn,-16)
    elif ty=='key':put('fx',smp('ui/'+rx(['click1','click2','click3','mouseclick1'])+'.wav',rng.uniform(-2,3)),t,g-5,pn)
    elif ty=='grow':
        x=tt(1.2);put('fx',np.sin(2*np.pi*(90*x+150*x*x))*np.sin(np.pi*x/1.2)**2,t,-18,0,-8);[put('fx',smp(WD+'wood_hit_0%d.ogg'%(1+i%9),i*.7-3),t+.05+i*.055,-19,rng.uniform(-.8,.8),-10) for i in range(14)]
    elif ty=='click':put('fx',smp('ui/switch12.wav',-3),t+.08,0,0,-14);put('fx',smp(S2+'switch_01.ogg'),t+.08,-4);x=tt(.5);put('fx',(np.sin(2*np.pi*100*x)+.5*np.sin(2*np.pi*200*x)+.3*np.sin(2*np.pi*3100*x))*np.exp(-x*7)*(1+.5*np.sin(2*np.pi*23*x)),t+.1,-24)
    elif ty=='rise':put('fx',smp(S1+'spring_03.ogg',-3),t+.02,-9,0,-12);put('fx',smp(S1+'metal_12.ogg',-2),t+.24,-14,.1,-8);put('fx',sweep(.5,250,2400,.7),t-.05,-9)
# stopwatch ticks while the clock is on screen, then the clock winds up into the portal
for i,x in enumerate(np.arange(S(5.34),S(6.5),BT/2)):put('fx',smp('ui/click%d.wav'%(1+i%2),7 if i%2 else 3),x,-12,.1)
put('fx',sweep(.9,200,6000,.92,1.2,2.4),S(6.76)-.83,-9);put('fx',sweep(1.0,180,6500,.95,1.2,2.6),S(2.036)-.90,-8);put('fx',sweep(.8,200,5000,.95,1.2,2.4),S(19.103)-.72,-11)
for t0,t1,n,g in [(6.85,12.25,S2+'loop_highway.ogg',-24),(12.2,16.0,S2+'loop_highway.ogg',-29),(24.5,27.8,'scifi/loop_ambient_01.ogg',-22),(37.0,38.8,'scifi/loop_ambient_01.ogg',-26)]:
    t0,t1=S(t0),S(t1);x=smp(n,0);x=np.tile(x,(int(np.ceil((t1-t0)*SR/len(x))),1))[:int((t1-t0)*SR)];f=int(.35*SR);x[:f]*=np.linspace(0,1,f)[:,None];x[-f:]*=np.linspace(1,0,f)[:,None];put('amb',x,t0,g)
for i in range(9):put('fx',smp('water/bubble_0%d.ogg'%(1+i%3),4+rng.uniform(0,6)),S(23.1+i*.12),-19,rng.uniform(-.8,.8),-10)
# ---------- music: 120 BPM, D minor, maqsum hand-drum over a modern low end; a bar line lands exactly on the reveal ----------
NB=round(END/BT/4);RV=round(S(28.145)/BT)*BT;PH=(RV/(4*BT))%1*4*BT;PH-=4*BT*(PH>0);RB=round((RV-PH)/BT/4);bar=lambda n:n*4*BT+PH
def kick():return boom(.34,190,50,30,9)
def dum():t=tt(.42);return (np.sin(2*np.pi*(78*t+2.2*(1-np.exp(-26*t))))*np.exp(-9*t)+.12*fft_bp(rng.normal(size=len(t)),200,1400)*np.exp(-60*t)*3)
def tek(b=1):t=tt(.16);n=fft_bp(rng.normal(size=len(t)),1500,6000);return (n/np.abs(n).max()*np.exp(-48*t)+.45*np.sin(2*np.pi*(430 if b else 520)*t)*np.exp(-34*t))
def hat(d=.05):t=tt(d*3);n=rng.normal(size=(len(t),2));return fft_bp(n,7500,16000)*np.exp(-t/d*1.4)[:,None]
def clap():t=tt(.22);n=fft_bp(rng.normal(size=(len(t),2)),900,7000);e=sum(np.where(t>=d,np.exp(-(t-d)*(90 if d<.02 else 22)),0) for d in (0,.009,.018,.027));n=n*e[:,None];return n/np.abs(n).max()
def saw(f,d,det=.12,v=5):
    t=tt(d);y=np.zeros((len(t),2))
    for i in range(v):
        q=f*2**(det*(i-(v-1)/2)/(v-1)*2/12);p=(q*t+rng.random())%1;s=2*p-1;dt=q/SR;m=p<dt;s[m]+=(1-p[m]/dt)**2;m=p>1-dt;s[m]-=((p[m]-1)/dt+1)**2;c=i/(v-1);y[:,0]+=s*np.sqrt(1-c);y[:,1]+=s*np.sqrt(c)
    return y/v*1.5
# energy of the music in every bar: 0 = off … 1 = full. It drops when the story is dull and opens when it gets interesting, like the bulb.
LV=dict(kick=[0,0,1,1,.0,0,0,.0,.6,1,1,0,0,1,0,.6,1,1,1,1,1,0],drum=[.4,.5,1,1,.35,.25,.2,.5,.8,1,1,.35,.2,1,.6,.8,1,1,1,1,1,.4],bass=[.5,.3,1,1,.35,.25,.2,.6,.9,1,1,.25,.2,1,.7,.8,1,1,1,1,1,.5],hat=[.3,.5,1,1,0,0,0,.5,.7,1,1,0,0,1,.7,1,1,1,1,1,1,.3],ch=[.5,.5,.6,.7,.4,.3,.25,.5,.7,.7,.8,.3,.2,.8,.6,.7,1,1,.9,.9,1,.7])
_b=38.8667/88;OB=[min(21,max(0,int((FT(bar(b)+2*BT)+.1167)/(4*_b)))) for b in range(NB)];LV={k:[v[i] for i in OB] for k,v in LV.items()}      # the same story curve, stretched with the picture
m_,M_='m','M';PR=[(50,m_),(50,m_),(46,M_),(48,M_)]*8;PR=PR[:RB-2]+[(46,M_),(45,M_)]+[(50,m_),(46,M_),(53,M_),(48,M_)]*2+[(43,m_),(46,M_),(45,M_)]
mute=[(S(1.90),S(2.036)+1.5*BT),(S(13.0),S(13.2)),(S(14.15),S(14.182)+BT),(S(18.98),S(19.103)+BT),(S(27.62),S(28.145)-.01),(S(23.78),S(23.855)+BT)]
on=lambda t:not any(a<=t<b for a,b in mute)
KD=[];kk,cl=kick(),clap()
for b in range(NB):
    r,q=PR[b];third=3 if q=='m' else 4;c=[r,r+third,r+7,r+12];L={k:v[b] for k,v in LV.items()};T=bar(b)
    for i in range(16):
        t=T+i*BT/4+(.012 if i%2 else 0)
        if not on(t if t>=0 else t+END):continue
        full=L['kick']>.5
        if L['kick'] and i%4==0:put('drum',kk,t,-3+20*np.log10(L['kick']));KD.append(t)
        if full and i in(4,12):put('drum',cl,t,-10,0);
        a={0:'D',2:'T',6:'T',8:'D',12:'T',14:'t',5:'t',15:'t'}.get(i)                   # maqsum: dum tek . tek dum . tek .
        if a and L['drum']:
            v=20*np.log10(L['drum'])
            if a=='D':put('drum',dum(),t,-8+v,-.1)
            else:put('drum',tek(a=='T'),t,(-11 if a=='T' else -17)+v,.25 if a=='T' else -.3);bus['rev'][max(0,int(t*SR)):max(0,int(t*SR))+1]+=0
        if L['hat'] and i%2==0:put('drum',hat(.09 if i%4==2 else .035),t,(-17 if i%4==2 else -23)+20*np.log10(L['hat']),.2)
        if L['bass'] and i in((0,3,6,8,11,14) if full else (0,6,8)):
            f=hz(r-12+(12 if i in(3,14) else 7 if i==11 else 0));d=BT*.62;x=saw(f,d,.08,3).mean(1)+.9*np.sin(2*np.pi*f*tt(d));x*=np.minimum(1,tt(d)*400)*np.exp(-tt(d)*3.2)*np.minimum(1,(d-tt(d))*120);put('bass',x,t,-9+20*np.log10(L['bass']))
        if i in((0,3,6,10,13) if L['ch']>.6 else (0,6)):                                    # plucked chord stabs
            for j,m in enumerate([c[(i+0)%4]+12,c[(i+2)%4]+12+(12 if i in(6,13) else 0)]):put('keys',bell(m+0,.42,1.),t,-15+20*np.log10(L['ch']),(-.45,.45)[j],-9)
    if L['ch']>=.5:                                                                        # wide pad, side-chained below
        d=4*BT+.25;e=np.minimum(1,tt(d)*6)*np.minimum(1,(d-tt(d))*4)
        if on(T+.01 if T>=0 else END+T):
            for m in c[:3]:put('keys',saw(hz(m+12),d,.22,5)*e[:,None],T,-27+20*np.log10(L['ch']))
# lead hook, first at the reveal and under the final call
HK=[(0,74),(.75,77),(1.5,76),(2,74),(2.75,69),(3.5,72),(4,74),(4.75,77),(5.5,81),(6,79),(6.75,77),(7.5,76)]
for b0 in (RB,RB+2,round((S(34.909)-PH)/BT/4)):
    for d,m in HK:put('keys',bell(m,.7,1.8),bar(b0)+d*BT,-15,.1,-6);put('keys',saw(hz(m),.22,.15,3)*np.exp(-tt(.22)*9)[:,None],bar(b0)+d*BT,-21,-.1,-6)

# ---------- mix ----------
wrap=lambda x:np.concatenate([x[:PADN-N]+x[N:],x[PADN-N:N]])           # tails run on into the start, so the loop is seamless
pb=lambda x,*p:Pedalboard(list(p))(x.T.astype(np.float32),SR).T.astype(float)
bus['rev']=pb(bus['rev'],HighpassFilter(220),Reverb(room_size=.72,damping=.45,wet_level=1,dry_level=0,width=1),HighShelfFilter(6000,-4))
bus['sub']=pb(bus['sub'],LowpassFilter(170),LowpassFilter(260));bus={k:wrap(v) for k,v in bus.items()};t=np.arange(N)/SR
sc=np.ones(N)
for k in KD:
    i=int(k*SR)%N;n=min(N-i,int(.24*SR));sc[i:i+n]=np.minimum(sc[i:i+n],.28+.72*np.linspace(0,1,n)**1.5)
music=bus['drum']+pb(bus['bass'],LadderFilter(LadderFilter.Mode.LPF24,cutoff_hz=620,resonance=.25,drive=1.6))*sc[:,None]*1.1+pb(bus['keys'],HighpassFilter(170),Chorus(rate_hz=.6,depth=.12,mix=.25))*(.35+.65*sc[:,None])
KF=[(S(a),b) for a,b in [(0,1400),(1.5,2600),(2.1,500),(2.7,16000),(6.6,16000),(6.9,3000),(8.6,1600),(10.7,1100),(11.5,1100),(12.3,2600),(13.1,14000),(18.9,16000),(19.15,16000),(19.6,1900),(21.0,1200),(22.4,900),(22.65,1600),(22.9,16000),(24.3,16000),(24.6,2200),(26.4,5000),(27.6,9000),(28.1,16000),(35.6,16000),(36.4,6000),(37.4,1600),(38.8667,900)]]
cf=np.exp(np.interp(t,[a for a,_ in KF],[np.log(b) for _,b in KF]));lp=LadderFilter(LadderFilter.Mode.LPF12,cutoff_hz=900,resonance=.12);o=np.zeros_like(music);bl=512
mm=np.concatenate([music[-SR:],music]);cc=np.concatenate([cf[-SR:],cf]);y=np.zeros_like(mm)
for i in range(0,len(mm),bl):lp.cutoff_hz=float(min(19000,cc[i]));y[i:i+bl]=lp.process(mm[i:i+bl].T.astype(np.float32),SR,reset=False).T
music=y[SR:]
v,sr=sf.read(H+'/audio/voice_final.wav');v=np.interp(np.arange(N)/SR,np.arange(len(v))/sr,v,right=0);W=[(x[0],x[1]) for x in PC['words']];WE=[max(a+.12,b) for _,a,b in PC['words']]
def follow(x,up,dn):                                                  # smooth level follower: up, dn in seconds
    k=x[::48];o=np.empty(len(k));g=k[0];a,b=1-np.exp(-1/(1000*up)),1-np.exp(-1/(1000*dn))
    for i,q in enumerate(k):g+=(q-g)*(a if q>g else b);o[i]=g
    return np.interp(np.arange(N),np.arange(len(k))*48,o)
v=pb(st(v),HighpassFilter(85),PeakFilter(260,-1.5,.9),Compressor(-24,2.6,6,160),PeakFilter(3200,2.5,.8),HighShelfFilter(9000,2),Reverb(room_size=.12,wet_level=.04,dry_level=1,width=.6))
PH_=[];                                                               # even out whole phrases (gain only moves in the silence between them)
for (_,a),b in zip(W,WE):
    if PH_ and a-PH_[-1][1]<.16:PH_[-1][1]=b
    else:PH_.append([a,b])
rm=[20*np.log10(np.sqrt((v[int(a*SR):int(b*SR),0]**2).mean())+1e-6) for a,b in PH_];gp=np.clip((np.median(rm)-np.array(rm))*.8,-3,9);v=v*db(np.interp(t,sum([[a-.03,b+.03] for a,b in PH_],[]),np.repeat(gp,2)))[:,None]
v=pb(v,Compressor(-16,2.,5,140));v*=.80/np.abs(v).max()
# talking = 1, from just before a phrase to just after it; short gaps between words stay closed, so the music never flutters
tk=np.zeros(N)
for (_,a),b in zip(W,WE):tk[max(0,int((a-.10)*SR)):int((b+.45)*SR)]=1
dk=np.clip(fftconvolve(np.concatenate([tk[-SR:],tk,tk[:SR]]),np.hanning(int(.36*SR))/np.hanning(int(.36*SR)).sum(),'same')[SR:-SR],0,1)
def under(x,cut,q,hz_,lvl):return x*(1-dk[:,None])+pb(x,PeakFilter(hz_,cut,q))*db(lvl)*dk[:,None]      # make room by tone first, by level only a little
ml=follow(np.abs(music).max(1),.5,.9);music*=np.clip((np.percentile(ml,75)/np.maximum(ml,1e-4))**.5,.8,2.6)[:,None];music=pb(music,Compressor(-20,2.2,12,220));music/=np.sqrt((music**2).mean())/.115;music*=db(np.interp(t,[S(35.85),S(36.05),S(38.1),S(38.5)],[0,-5,-5,0]))[:,None]     # quiet scenes stay audible; the closing whisper gets some air
fx=bus['fx']+bus['rev']*.5;el=follow(np.abs(fx).max(1),.004,.18);fx=fx/np.maximum(1,(el/.40)**.65)[:,None]
MU=under(music,MCUT,.55,2100,MDIP)*db(MLEV);FX=under(fx,-8,.5,1900,-4)*db(-7.5);M=MU+FX+bus['sub']*db(-7)*(1-.2*dk[:,None])+bus['amb']*db(-3)*(1-.3*dk[:,None])
mix=v+M;PRE=SR;mix=np.concatenate([mix[-PRE:],mix]);stems={'v':v,'music':MU,'fx':FX,'M':M}
def lufs(x):
    sf.write(OUT+'.tmp.wav',x,SR);r=subprocess.run(['ffmpeg','-hide_banner','-i',OUT+'.tmp.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;os.remove(OUT+'.tmp.wav');r=r[r.rindex('Summary'):];return float(r.split('I:')[1].split()[0]),float(r.split('Peak:')[1].split()[0])
gain=0.
for _ in range(3):
    m=pb(mix*db(gain),Compressor(-10,1.5,25,260),Limiter(-1.6,120))[PRE:];L,p=lufs(m);gain+=-14-L
m=np.clip(m,-db(-1.0),db(-1.0));sf.write(OUT,m,SR,subtype='PCM_16');print('LUFS %.1f peak %.1f'%lufs(m))
if len(sys.argv)>3:                                                  # speech-band margin of every word over everything else
    B=[fft_bp(x.mean(1),300,4000) for x in (v,M)];r=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
    for a in np.arange(0,END-1,2.):print('%4.0f'%a,' '.join('%s %5.1f'%(k,r(x[int(a*SR):int((a+2)*SR)])) for k,x in stems.items()))
    q=[(r(B[0][int(a*SR):int(b*SR)])-r(B[1][int(a*SR):int(b*SR)]),x) for (x,a),b in zip(W,WE)];q=[(a,x+'@%.1f'%W[i][1]) for i,(a,x) in enumerate(q)];print('margin dB: median %.1f'%np.median([a for a,_ in q]),'| lowest:',' '.join('%s:%.0f'%(x,a) for a,x in sorted(q)[:16]))
