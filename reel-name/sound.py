"""Synthesised sound effects on the same cues as the picture, mixed under the voice. Usage: python sound.py <out.wav>"""
import json,sys,os,subprocess,wave,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); c=json.load(open(H+'/cues.json',encoding='utf8')); W=[w[1] for w in c['words']]; END=c['end']; SR=44100; rng=np.random.default_rng(3)
fx=np.zeros((int(END*SR),2))
def put(s,t,g=1,pan=0):
    i=int(t*SR); 
    if i<0: s=s[-i:]; i=0
    n=min(len(s),len(fx)-i)
    if n>0: fx[i:i+n,0]+=s[:n]*g*(1-max(pan,0)); fx[i:i+n,1]+=s[:n]*g*(1+min(pan,0))
tt=lambda d:np.arange(int(d*SR))/SR
def lp(x,f): # one-pole low-pass, f scalar or array
    a=1-np.exp(-2*np.pi*np.broadcast_to(f,x.shape)/SR); y=np.empty_like(x); v=0.
    for i in range(len(x)): v+=a[i]*(x[i]-v); y[i]=v
    return y
def impact(d=1.3): t=tt(d); return np.sin(2*np.pi*(38*t+30*(1-np.exp(-9*t))/9*2))*np.exp(-3.6*t)+.55*lp(rng.normal(size=len(t)),900*np.exp(-7*t)+90)*np.exp(-6*t)*2
def whoosh(d=.5): t=tt(d); k=t/d; return lp(rng.normal(size=len(t)),300+3800*np.sin(np.pi*k)**2)*np.sin(np.pi*k)**2*.9
def popf(f=520): t=tt(.13); return np.sin(2*np.pi*(f*t+f*1.6*t*t*3))*np.exp(-26*t)*np.minimum(1,t*600)
def tick(f=1500): t=tt(.09); return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.7*t))*np.exp(-55*t)
def thud(): t=tt(.5); return np.sin(2*np.pi*(60*t+4*(1-np.exp(-20*t))))*np.exp(-9*t)+.5*lp(rng.normal(size=len(t)),500.)*np.exp(-18*t)
def riser(d): t=tt(d); k=t/d; return (lp(rng.normal(size=len(t)),200+5000*k**3)*.7+.25*np.sin(2*np.pi*(90*t+140*t*k*k)))*k**2.2
def bell(fs,d=2.6): t=tt(d); return sum(np.sin(2*np.pi*f*t)*np.exp(-(1.6+i*.35)*t)+.3*np.sin(2*np.pi*2.01*f*t)*np.exp(-4*t) for i,f in enumerate(fs))/len(fs)*np.minimum(1,t*300)
def scrub(): t=tt(.10); return lp(rng.normal(size=len(t)),2600.)*np.sin(np.pi*t/.10)
cuts=[W[8]-.1,W[20]-.1,W[36]-.02,W[47]-.1,W[59]-.05]
for x in cuts: put(whoosh(.62),x-.33,.5)
for i in (0,2): put(popf(420+60*i),W[i]-.04,.22)
hit=W[7]+.06; put(whoosh(.36),hit-.36,.5); put(impact(),hit,1.0)
for i in range(9): put(popf(500+rng.integers(0,500)),W[9]+i*.09,.10,rng.uniform(-.7,.7))
n0=W[14]-.12
for i in range(3): put(tick(1300-140*i),n0+.58*i,.45); put(thud(),n0+.58*i,.45); put(whoosh(.5),n0+.58*i+.18,.20,(-.6,.6,0)[i])
for i in (26,28,30): put(thud(),W[i]-.02,.42)
put(whoosh(.4),W[35],.35); put(impact(.9),W[35]+.41,.62)
put(whoosh(.9),W[39]+.1,.25); put(thud(),W[42]+.12,.9); put(tick(900),W[42]+.13,.2); put(whoosh(.35),W[44]-.05,.5)
for i in range(6): put(popf(360+70*i),W[49]-.1+i*.21,.2,(-.4,.4,-.6,.5,-.2,.6)[i])
put(whoosh(.45),W[53]-.18,.5); put(impact(1.),W[58]+.02,.6); put(bell([523,659,784],1.4),W[58]+.02,.16)
for i in (60,63,65): put(tick(700),W[i],.14)
put(whoosh(.4),W[66]+.12,.35); put(impact(.8),W[67],.45); put(popf(300),W[68]-.06,.4)
for i in range(11): put(scrub(),W[68]+.35+i*.1745,.16,.2)
put(thud(),W[71],.5); put(popf(620),W[73],.25); put(bell([1046,1318],1.2),W[73],.10)
for x in np.arange(W[74],W[78]-.1,.5): put(tick(1900),x,.10)
put(riser(W[83]-.22-W[80]),W[80],.40); op=W[83]-.22; put(impact(1.6),op,.75); put(bell([392,494,587,784],2.4),op+.05,.42); put(thud(),W[84],.45); put(whoosh(.45),END-.45,.5)
# soft pulse bed so silence never feels dead; sidechained by the voice below
t=np.arange(len(fx))/SR; bed=np.zeros(len(fx)); beat=60/104
for i,x in enumerate(np.arange(0,END,beat/2)):
    s=tt(.32); n=[55,55,65.4,49][int(x//(beat*8))%4]; q=np.sin(2*np.pi*n*s)*np.exp(-9*s)*np.minimum(1,s*200); j=int(x*SR); m=min(len(q),len(bed)-j); bed[j:j+m]+=q[:m]*(1 if i%2==0 else .45)
gate=np.ones(len(bed)); a,b=int((hit-.5)*SR),int(hit*SR); gate[a:b]=0; a,b=int(W[78]*SR),int(op*SR); gate[a:b]*=.15; bed*=gate
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',H+'/'+c['voice'],'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
vo=np.zeros(len(fx)); n=min(len(v),len(vo)); vo[:n]=v[:n]; env=np.convolve(np.abs(vo)[::64],np.ones(110)/110,'same'); env=np.interp(np.arange(len(vo)),np.arange(len(env))*64,env); duck=1/(1+7*env/max(env.max(),1e-6))
fx=np.tanh(fx*.62)*.62*(.45+.55*duck[:,None])+bed[:,None]*.20*duck[:,None]; mix=vo[:,None]*1.0+fx; mix/=max(1,np.abs(mix).max()/.97)
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype('<i2').tobytes()); w.close()
