"""Soundtrack for the fried-chicken reel: voice + original music + layered CC0 samples, all driven by data/events.json (screen time).
Usage: python sound.py <samples_dir> <out.wav>     (samples: see ../reel-oneshot/samples.md)"""
import json,os,sys,subprocess,numpy as np,soundfile as sf
from scipy.signal import fftconvolve
from pedalboard import Pedalboard,Reverb,HighpassFilter,LowpassFilter,Compressor,Limiter,HighShelfFilter,LowShelfFilter,PeakFilter,Distortion,LadderFilter,Delay,Chorus,Gain,Resample
H=os.path.dirname(os.path.abspath(__file__));SD,OUT=sys.argv[1:3];SR=48000;rng=np.random.default_rng(11)
EV=sorted(json.load(open(H+'/data/events.json')),key=lambda e:e['t']);PC=json.load(open(H+'/data/words.json'));END=PC['end'];BT=PC['beat']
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
def glide(f0,f1,d,vib=0):t=tt(d);k=t/d;f=f0*(f1/f0)**k*(1+vib*np.sin(2*np.pi*7*t));p=2*np.pi*np.cumsum(f)/SR;return (np.sin(p)+.25*np.sin(2*p))*np.minimum(1,t*80)*np.minimum(1,(d-t)*18)
def bed(n,t0,t1,g,pitch=0,fi=.3,fo=.35,lo=None,hi=None):
    x=smp(n,pitch,fade=0);x=np.tile(x,(int(np.ceil((t1-t0)*SR/len(x))),1))[:int((t1-t0)*SR)].copy()
    if lo:x=fft_bp(x,lo,hi)
    a,b=int(fi*SR),int(fo*SR);x[:a]*=np.linspace(0,1,a)[:,None];x[-b:]*=np.linspace(1,0,b)[:,None];put('amb',x,t0,g)
pops=0
for e in EV:
    t,ty,g=e['t'],e['type'],20*np.log10(max(.05,e['g']));pn=rng.uniform(-.35,.35)
    if ty=='whoosh':whoosh(rng.uniform(.42,.62),1 if rng.random()>.4 else -1,g-9,t+.02)
    elif ty=='pop':
        m=SCALE[(pops*3+pops//4)%7+1];pops+=1;put('fx',smp(rx([S1+'plop_01.ogg',S1+'plop_02.ogg','ui/rollover2.wav']),rng.uniform(3,8)),t-.01,g-15,pn,-16);put('fx',bell(m,.32,.7),t,g-18,pn,-8)
    elif ty=='slam':
        put('fx',smp(rx([S1+'slam_01.ogg',S1+'slam_02.ogg',S1+'slam_03.ogg',S1+'slam_07.ogg']),rng.uniform(-3,1)),t+.05,g-5,pn,-12);put('fx',smp(B+rx(['hit_01','hit_02','hit_06','hit_07','hit_12'])+'.ogg',-2),t+.05,g-7,-pn,-14);put('sub',boom(.55,150,48,16,7),t+.05,g-4);put('fx',sweep(.20,500,2600,.9),t-.13,g-15)
    elif ty=='open':
        put('fx',smp(WD+'wood_slam_03.ogg',3),t,g-8,0,-12);put('fx',smp(S1+'spring_03.ogg',2),t+.03,g-13,.2,-12);put('fx',sweep(.9,350,6500,.35,1.2),t-.02,g-8,0,-8);put('sub',boom(.8,130,44,12,5),t,g-3)
        for i,m in enumerate([74,77,81,86,89]):put('fx',bell(m,.9,1.),t+.05+i*.045,g-17,(i-2)*.3,-5)
    elif ty=='crowd':
        for i in range(20):put('fx',smp(S2+rx(['footstep_wood_01','footstep_wood_02','footstep_wood_03','footstep_wood_04','footstep_01','footstep_02'])+'.ogg',rng.uniform(1,6)),t+.05+i*.034+rng.uniform(0,.02),g-10-3*abs(i-10)/10,rng.uniform(-.9,.9),-14)
        for i in range(6):put('fx',smp(S1+'plop_0%d.ogg'%(1+i%2),rng.uniform(4,10)),t+.6+i*.05,g-17,rng.uniform(-.8,.8),-10)
    elif ty=='thud':put('fx',smp(WD+'wood_slam_01.ogg',-5),t+.1,g-5,pn,-14);put('sub',boom(.5,130,46,18,8),t+.1,g-4);put('fx',smp(WD+'metal_falling_02.ogg',3),t+.13,g-19,.3,-12)
    elif ty=='unlock':put('fx',smp(WD+'lock_open_01.ogg',0),t-.05,-3,0,-12);put('fx',smp(WD+'metal_spring_01.ogg',2),t+.02,-12,.2,-10);put('fx',smp(S1+'metal_12.ogg',1),t+.02,-13,-.2,-8);[put('fx',bell(m,.8,1.2),t+.03+i*.05,-15,(i-1)*.4,-5) for i,m in enumerate((81,86,93))]
    elif ty=='swipe':put('fx',smp('swish/swishes_swish-%d.wav'%rng.integers(7,10),-7),t+.02,g-6,pn,-12);put('fx',sweep(.28,700,3800,.45),t-.02,g-11,0,-12);put('fx',smp('ui/switch12.wav'),t+.26,g-13)
    elif ty=='shake':
        for i in range(7):x=tt(.075);n=fft_bp(rng.normal(size=(len(x),2)),4200,12500)*(np.sin(np.pi*x/.075)**1.5)[:,None];put('fx',n/np.abs(n).max(),t+i*.105,-9-(i%2)*4,(-.5,.5)[i%2],-16)
        put('fx',smp(S2+'stones_02.ogg',9),t+.05,-17,0,-14)
    elif ty=='flour':x=sweep(.95,2600,260,.10,1.5,1.);put('fx',x,t-.03,-1,0,-8);put('fx',smp(S2+'air_02.ogg',-3,1.),t,-8,0,-8);put('sub',boom(.7,120,42,14,5),t+.02,-2);put('fx',smp('bang/cannon_03.ogg',-6),t+.01,-15,0,-8)
    elif ty=='splash':put('fx',smp('water/splash_08.ogg',-2),t,-2,-.2,-12);put('fx',smp('water/splash_13.ogg',-4),t+.03,-5,.3,-12);put('fx',smp(S1+'splash_01.ogg',-3),t+.02,-5,0,-12);put('sub',boom(.8,120,40,12,4.5),t+.03,-1)
    elif ty=='fry':
        x=tt(2.2);n=fft_bp(rng.normal(size=(len(x),2)),3000,14000);c=np.repeat(rng.random(len(x)//240+1)**5,240)[:len(x)];n=n/np.abs(n).max()*(.35+1.3*c)[:,None]*np.exp(-x*.9)[:,None]*np.minimum(1,x*30)[:,None];put('fx',n,t,-5,0,-18)     # the roar of the oil
        for i in range(26):put('fx',smp('water/bubble_0%d.ogg'%(1+i%3),rng.uniform(2,12),.16),t+.12+i*.078+rng.uniform(0,.03),-17,rng.uniform(-.8,.8),-16)
    elif ty=='crisp':
        for i,(n,p,k) in enumerate([('wood_breaking_02',8,-7),('rock_breaking_02',9,-9),('misc_03',7,-13),('wood_breaking_03',11,-10)]):put('fx',smp(B+n+'.ogg',p,.30,fade=.12),t+i*.05,g+k,(-.4,.4)[i%2],-16)
    elif ty=='cricket':
        for j in range(2):
            for i in range(3):x=tt(.045);put('fx',np.sin(2*np.pi*4550*x)*np.sin(np.pi*x/.045)**2*(1+.4*np.sin(2*np.pi*90*x)),t+j*.27+i*.062,-15,.45,-6)
    elif ty=='paper':put('fx',smp(S1+'paper_02.ogg'),t,-6,-.4,-14);put('fx',smp(S1+'paper_04.ogg',2),t+.15,-10,.1,-14)
    elif ty=='stroke':put('fx',sweep(.18,1800,4200,.5,.6),t,-7,0,-14);put('fx',smp(S1+'paper_03.ogg'),t,-8,-.2)
    elif ty=='rise':put('fx',smp(S1+'spring_03.ogg',-3),t+.02,g-10,0,-12);put('fx',sweep(.55,250,3200,.7),t-.05,g-9);[put('keys',bell(m,1.2,1.1),t+.05+i*.05,g-14,(i-2)*.3,-4) for i,m in enumerate((69,74,77,81,86))]
    elif ty=='stamp':put('fx',smp(WD+'wood_slam_02.ogg',-2),t+.05,-3,0,-12);put('fx',smp(S1+'slam_06.ogg',-3),t+.05,-4,0,-12);put('sub',boom(.6,150,46,16,6),t+.05,0);[put('keys',bell(m,1.3,1.2),t+.10+i*.07,-12,.3*(-1)**i,-4) for i,m in enumerate((81,86,93))]
    elif ty=='hum':[put('fx',bell(m,.35,.2),t+i*.10,-13,.2,-8) for i,m in enumerate((88,93))];put('fx',smp(S2+'air_01.ogg',-2,1.2),t+.1,-13,0,-12)
    elif ty=='stone':put('fx',smp(S2+'stones_0%d.ogg'%rng.integers(1,4),-5),t+.05,g-3,pn,-15);put('sub',boom(.5,110,42,14,7),t+.05,g-4)
    elif ty=='snap':put('fx',smp(B+'wood_breaking_01.ogg',5,.3),t,-6,0,-14);put('fx',smp(WD+'metal_spring_02.ogg',4),t,-10,-.3,-10);put('fx',glide(900,170,.5),t+.02,-19,0,-8)
    elif ty=='rubble':
        for i in range(6):put('fx',smp(B+rx(['wood_falling_01','wood_falling_02','metal_falling_01','metal_falling_03'])+'.ogg',rng.uniform(-5,0)),t+i*.07,-7-i*1.2,rng.uniform(-.7,.7),-14)
        put('sub',boom(.6,100,40,10,6),t+.02,-3)
    elif ty=='drip':x=tt(.13);f=620+1500*(x/.13)**2;put('fx',np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*26)*np.minimum(1,x*900),t,g-7,.5,-4);put('fx',smp('water/bubble_03.ogg',9,.2),t,g-12,.5,-8)
    elif ty=='gush':put('fx',smp('water/splash_11.ogg',1),t+.01,-3,0,-12);put('fx',smp('water/splash_05.ogg',-3),t+.03,-5,.4,-12);put('fx',smp(S1+'plop_01.ogg',-7),t-.01,-1,0,-10);put('fx',sweep(.8,900,3600,.12,1.4),t,-8,0,-12);put('sub',boom(.5,140,50,16,7),t,-3)
    elif ty=='ratchet':[put('fx',smp('ui/switch%d.wav'%(26+j%3),5+j),t+j*.028,g-9-j,-.4,-16) for j in range(5)]
    elif ty=='magic':[put('fx',bell(m,1.,.6),t+i*.055,-13-i*.4,(-1)**i*.5,-4) for i,m in enumerate((81,84,86,89,93,96,98))]
    elif ty=='key':put('fx',smp('ui/'+rx(['click1','click2','click3','mouseclick1'])+'.wav',rng.uniform(-2,3)),t,g-5,pn)
    elif ty=='suck':x=sweep(.62,400,7500,.97,1.3,2.6);put('fx',x,t-.10,-6);put('fx',glide(420,60,.7),t,-13,0,-8);put('sub',boom(.9,90,36,8,4),t+.42,-3)
    elif ty=='print':x=tt(.055);n=fft_bp(rng.normal(size=len(x)),1500,5600)*(np.sin(2*np.pi*95*x)>0);put('fx',n/np.abs(n).max()*np.minimum(1,x*900)*np.minimum(1,(.055-x)*300),t,g-11,0,-20)
    elif ty=='bell':put('fx',smp(S1+'bell_01.ogg',5),t,-9,0,-8);[put('fx',smp('rpg/RPG_Sound_Pack_inventory_coin%s.wav'%k,2),t+.05+i*.06,-12,.3*(-1)**i,-10) for i,k in enumerate(('','2','3'))]
    elif ty=='down':put('fx',glide(520,150,.62,.03),t,-10,0,-8);put('fx',smp(S1+'spring_06.ogg',-7),t,-15,-.3,-10)
    elif ty=='up':put('fx',glide(240,1350,.34),t,g-12,.2,-8);put('fx',sweep(.40,500,6500,.85),t-.05,g-9)
    elif ty=='boomlet':put('sub',boom(.9,140,42,12,4),t,-2);put('fx',smp('bang/fw_03.ogg',1),t,-10,.3,-8);[put('keys',bell(m,1.5,1.2),t+i*.03,-12,(i-2)*.3,-4) for i,m in enumerate((69,74,77,81,86))]
    elif ty=='boom':
        put('sub',boom(2.2,150,32,7,2.0),t,1);put('fx',smp('bang/cannon_02.ogg',-4),t,-4,0,-6);put('fx',smp('bang/fw_04.ogg',-1),t+.05,-12,.3,-6);put('fx',sweep(1.6,6500,1500,.03,1.4,1.5),t,-12,0,-6)
        for i,m in enumerate([62,69,74,77,81,86]):put('keys',bell(m,2.2,1.2),t+i*.012,-11,(i-2.5)*.25,-4)
    elif ty=='riser_end':
        for i in range(18):put('fx',bell(rx([86,89,91,93,96,98]),.5,.3),t+.1+rng.uniform(0,1.1),-26,rng.uniform(-.9,.9),-4)
    elif ty=='flip':put('fx',smp(WD+'metal_spring_01.ogg',-3),t+.02,-14,.2,-10);put('fx',sweep(.55,3400,260,.5),t-.05,-9,0,-10)
    elif ty=='gulp':put('fx',smp(S1+'plop_01.ogg',-6),t,-3,0,-8);put('fx',smp('water/bubble_02.ogg',2),t+.02,-8,0,-8);[put('fx',bell(m,.7,.7),t+.06+i*.05,-17,(i-1)*.4,-5) for i,m in enumerate((74,81,86))]
    elif ty=='lid':put('fx',smp(WD+'wood_slam_01.ogg',-4),t+.05,-2,0,-9);put('fx',smp(WD+'lock_open_01.ogg',4,.25),t+.14,-9,.1,-10);put('sub',boom(.9,120,38,12,4.5),t+.05,1)
    elif ty=='engine':                                                 # the scooter comes at the lens and passes: pitch and level rise, then drop
        d=1.05;x=tt(d);k=x/d;f=(62+88*k**1.4)*np.where(k>.62,1-.34*np.minimum(1,(k-.62)/.3),1);p=np.cumsum(f)/SR;y=np.tanh(2.4*(2*(p%1)-1)+.9*np.sin(2*np.pi*2*p))+.30*rng.normal(size=len(x))*(np.sin(2*np.pi*p)>0);y=fft_bp(y,90,3400)*(np.minimum(1,k*1.6)**2)*np.minimum(1,(1-k)*5);put('fx',pan_lr(st(y/np.abs(y).max()),-.6,.35),t-.05,-7,0,-14)
        x=tt(1.0);p=np.cumsum(np.full(len(x),52.))/SR;y=fft_bp(np.tanh(2*(2*(p%1)-1)),80,1500)*np.minimum(1,x*8)*np.minimum(1,(1-x)*3);put('fx',y/np.abs(y).max(),t+.95,-19,.2)
    elif ty=='horn':
        for i in (0,.15):x=tt(.10);put('fx',(np.sign(np.sin(2*np.pi*430*x))+np.sign(np.sin(2*np.pi*540*x)))*.4*np.minimum(1,x*300)*np.minimum(1,(.10-x)*120),t+i,-17,-.2,-8)
    elif ty=='skid':x=tt(.46);f=1500-900*(x/.46)+60*np.sin(2*np.pi*31*x);y=np.sin(2*np.pi*np.cumsum(f)/SR)*.5+fft_bp(rng.normal(size=len(x)),900,4200)*.35;put('fx',y*np.minimum(1,x*40)*(1-x/.46)**.7,t,-9,.2,-12);put('fx',smp(S2+'stones_02.ogg',2),t+.12,-13,.3,-14)
    elif ty=='rewind':
        for i in range(16):put('fx',smp('ui/switch%d.wav'%(26+i%3),9-i*.5),t+.02+1.5*(i/16)**1.9,-15,(-1)**i*.6,-12)
        put('fx',sweep(1.2,5200,500,.12,1.1,1.2),t-.05,-11,0,-10)
# wind-ups into every doorway
for t,d,g in [(13.45,.55,-10),(3.06,.8,-10),(7.55,.7,-10),(9.70,.6,-11),(15.70,.6,-11),(25.93,.8,-10),(34.58,.7,-11),(47.20,.6,-13),(47.98,.75,-6),(49.48,.7,-11),(55.98,.45,-13)]:put('fx',sweep(d,200,6200,.94,1.2,2.4),t-d*.94,g,0,-14)
bed(S2+'loop_highway.ogg',3.0,7.6,-25);bed(S2+'loop_highway.ogg',19.55,25.9,-24,0,.3,.2);bed(S2+'air_01.ogg',11.45,11.95,-12,-4,.1,.2);bed(S2+'air_01.ogg',12.45,12.85,-12,-3,.1,.2);bed('water/loop_bubbles_1.ogg',13.48,14.28,-5,-4,.03,.05);bed('water/loop_rain.ogg',13.48,14.28,-14,-6,.03,.05,200,1200);bed('water/loop_rain.ogg',14.27,15.75,-9,5,.04,.10,1800,15000);bed('water/loop_bubbles_1.ogg',14.27,15.75,-15,0,.05,.1)
bed('water/loop_rain.ogg',15.70,17.45,-19,5,.06,.35,900,4200);bed(S2+'loop_machine_01.ogg',26.4,30.3,-27,2,.4,.4);bed('water/loop_water_01.ogg',33.75,34.75,-14,0,.05,.3);bed(S2+'loop_highway.ogg',34.7,39.9,-27);bed('scifi/loop_ambient_01.ogg',40.0,46.9,-23,0,.6,.5);bed('scifi/loop_ambient_01.ogg',49.5,55.9,-28)
# ---------- music: 120 BPM, D harmonic minor, maqsum hand-drum over a modern low end; bar 24 lands exactly on "yalla" ----------
NB=int(round(END/BT/4));RB=24;bar=lambda n:n*4*BT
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
#       0           4           8           12          16          20          24
LV=dict(kick=[1,1,.0,1,1,1,1,1, 0,0,1,.6,1,1,0,.7,1,1,1,1, 0,0,0,.7,1,1,1,.6],
        drum=[.9,1,.5,1,1,1,1,1, .45,.3,1,.8,1,1,.5,.7,1,1,1,1, .4,.5,.5,.8,1,1,1,.7],
        bass=[1,1,.5,1,1,1,1,1, .55,.45,1,.8,1,1,.55,.7,1,1,1,1, .5,.6,.6,.9,1,1,1,.8],
        hat=[.8,1,.4,1,1,1,1,1, 0,0,1,.7,1,1,0,.6,1,1,1,1, 0,.3,.4,1,1,1,1,.4],
        ch=[.8,.8,.5,.7,.8,.9,.9,.9, .7,.6,.9,.7,.9,.9,.7,.7,.8,.9,.9,.9, .8,.8,.8,.8,1,1,.9,.8])
m_,M_='m','M';PR=[(50,m_),(45,M_),(46,M_),(45,M_)]*6+[(50,m_),(45,M_),(50,m_),(45,M_)]
mute=[(2.0,2.12),(7.0,7.5),(18.62,19.25),(28.25,28.5),(33.5,33.74),(39.9,40.5),(47.74,47.99),(55.5,55.99)]
on=lambda t:not any(a<=t<b for a,b in mute)
KD=[];kk,cl=kick(),clap()
for b in range(NB):
    r,q=PR[b];third=3 if q=='m' else 4;c=[r,r+third,r+7,r+12];L={k:v[b] for k,v in LV.items()};T=bar(b)
    for i in range(16):
        t=T+i*BT/4+(.012 if i%2 else 0)
        if not on(t):continue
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
        if on(T+.01):
            for m in c[:3]:put('keys',saw(hz(m+12),d,.22,5)*e[:,None],T,-27+20*np.log10(L['ch']))
# lead hook (hijaz colour on A): under the title, while the chicken cooks, at the reveal and on the way back to the box
HK=[(0,81),(.5,82),(1,81),(1.5,79),(2,77),(3,76),(3.5,77),(4,76),(4.5,73),(5,76),(5.75,74),(6.5,73),(7,69)]
for b0,g in ((0,-2),(4,-1),(12,-2),(16,-3),(18,-3),(24,2),(26,-1)):
    for d,m in HK:
        t=bar(b0)+d*BT
        if on(t):put('keys',bell(m,.7,1.8),t,-15+g,.1,-6);put('keys',saw(hz(m),.22,.15,3)*np.exp(-tt(.22)*9)[:,None],t,-20+g,-.1,-6)

# ---------- mix ----------
wrap=lambda x:np.concatenate([x[:PADN-N]+x[N:],x[PADN-N:N]])           # tails run on into the start, so the loop is seamless
pb=lambda x,*p:Pedalboard(list(p))(x.T.astype(np.float32),SR).T.astype(float)
bus['rev']=pb(bus['rev'],HighpassFilter(220),Reverb(room_size=.72,damping=.45,wet_level=1,dry_level=0,width=1),HighShelfFilter(6000,-4))
bus['sub']=pb(bus['sub'],LowpassFilter(170),LowpassFilter(260));bus={k:wrap(v) for k,v in bus.items()};t=np.arange(N)/SR
sc=np.ones(N)
for k in KD:
    i=int(k*SR)%N;n=min(N-i,int(.24*SR));sc[i:i+n]=np.minimum(sc[i:i+n],.28+.72*np.linspace(0,1,n)**1.5)
music=bus['drum']+pb(bus['bass'],LadderFilter(LadderFilter.Mode.LPF24,cutoff_hz=620,resonance=.25,drive=1.6))*sc[:,None]*1.1+pb(bus['keys'],HighpassFilter(170),Chorus(rate_hz=.6,depth=.12,mix=.25))*(.35+.65*sc[:,None])
KF=[(0,9000),(.5,16000),(3.0,16000),(3.3,6000),(5.2,5000),(5.3,16000),(13.46,16000),(13.52,750),(14.20,700),(14.29,16000),(15.6,16000),(15.8,1500),(18.4,1300),(19.28,1400),(19.72,16000),(28.2,16000),(28.5,1700),(30.1,1700),(30.3,6000),(32.6,16000),(39.8,16000),(40.2,1600),(42.9,2300),(44.8,3200),(46.2,6000),(47.6,12000),(47.99,16000),(53.5,16000),(54.9,5000),(56,3000)]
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
ml=follow(np.abs(music).max(1),.5,.9);music*=np.clip((np.percentile(ml,75)/np.maximum(ml,1e-4))**.64,.8,3.6)[:,None];music=pb(music,Compressor(-20,2.2,12,220));music/=np.sqrt((music**2).mean())/.115;music*=db(np.interp(t,[28.2,28.5,30.0,30.4,39.9,40.3,42.6,43.2],[0,-1,-1,0,0,-1.5,-1.5,0]))[:,None]     # quiet scenes stay audible; the confession gets some air
fx=bus['fx']+bus['rev']*.5;el=follow(np.abs(fx).max(1),.004,.18);fx=fx/np.maximum(1,(el/.40)**.65)[:,None]
MU=under(music,MCUT,.55,2100,MDIP)*db(MLEV);FX=under(fx,-8,.5,1900,-4)*db(-5.5);M=MU+FX+bus['sub']*db(-7)*(1-.2*dk[:,None])+bus['amb']*db(-3)*(1-.3*dk[:,None])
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
