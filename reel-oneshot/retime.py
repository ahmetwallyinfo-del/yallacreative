"""Pacing pass. Film time f (the choreography in sets.js) -> screen time s: transitions stay fast, every scene gets a slow hold.
Each hold = (word after which the voice pauses, film time of the best frame, extra seconds, half width in film seconds).
Writes audio/voice_paced.wav and data/pace.json (map samples, new word times, new end)."""
import json,os,re,sys,numpy as np,soundfile as sf
from pedalboard import time_stretch
from pedalboard.io import AudioFile
H=os.path.dirname(os.path.abspath(__file__));VS=1.08;BEAT=float(os.environ.get('BEAT','.5'))
RAW=re.search(r'RAW="""(.*?)"""',open(H+'/prep.py',encoding='utf8').read(),re.S).group(1).split()
raw=np.array([float(x) for x in RAW[1::2]]);cue=json.load(open(H+'/data/cues.json'));w=np.array([x[1] for x in cue['words']]);FE=cue['end'];n=len(w)
HOLDS=json.load(open(H+'/data/holds.json'))
f=np.arange(0,FE+1e-9,1/960);base=np.full(len(f),1.1/VS);extra=np.zeros(len(f))
def bump(c,d,hw):
    x=np.abs(f-c)/hw;b=np.where(x<.45,1,np.where(x<1,.5+.5*np.cos(np.pi*(x-.45)/.55),0));return b*d/(b.sum()/960)
nx=np.append(w[1:],FE)
for j,c,d,hw in HOLDS:
    if c-hw<w[j]-.02 or c+hw>nx[j]+.02:sys.exit(f'hold after word {j} ({cue["words"][j][0]}) leaves its gap {w[j]:.3f}..{nx[j]:.3f}')
# land the big moments on the beat: fit the pauses to the two anchors (reveal, end), then nudge the key words onto the grid
ANCHOR={71:60,83:72,n:116};GRID={7:1,20:1,42:1,47:1,58:1,87:1,88:1,89:1,90:1,95:1,100:1,101:1,103:1,109:1}
at=lambda g:(w[g] if g<n else FE)*1.1/VS+sum(h[2] for h in HOLDS if h[0]<g)
def fit(a,b,delta,floor=.35):
    H_=[h for h in HOLDS if a<=h[0]<b];cap=sum(h[2] for h in H_);k=1+delta/cap if cap else 1
    if cap and k<floor:print('pauses too short before',b,round(k,2))
    for h in H_:h[2]*=k
prev=0
for g in sorted(ANCHOR):fit(prev,g,ANCHOR[g]*BEAT-at(g));prev=g
prev=0
for g in sorted({**GRID,**ANCHOR}):
    q=GRID.get(g,1)*BEAT;t=ANCHOR[g]*BEAT if g in ANCHOR else round(at(g)/q)*q;fit(prev,g,t-at(g));prev=g
for j,c,d,hw in HOLDS:extra+=bump(c,d,hw)
dens=base+extra;s=np.concatenate([[0],np.cumsum((dens[1:]+dens[:-1])/2)/960]);S=lambda x:np.interp(x,f,s)
END=s[-1]
# ---------- voice: cut in the natural gaps, spread by the pauses ----------
a=AudioFile(H+'/audio/voice_take2.mp3');x=a.read(a.frames);sr=int(a.samplerate);x=time_stretch(x,sr,VS,high_quality=True).mean(0);cutraw=raw/VS
env=np.sqrt(np.convolve(x**2,np.ones(int(.010*sr))/int(.010*sr),'same'))
pj=sorted({h[0] for h in HOLDS if h[0]<n-1});cuts=[0]
for j in pj:
    lo=int((cutraw[j]+.10)*sr);hi=int((cutraw[j+1]+.045)*sr);cuts.append(lo+int(np.argmin(env[lo:hi])))
cuts.append(len(x));N=int(round(END*sr));o=np.zeros(N+sr)
for i,(p,q) in enumerate(zip(cuts,cuts[1:])):
    k=0 if i==0 else pj[i-1]+1;at=int((S(w[k])-(cutraw[k]-p/sr))*sr);y=x[p:q].copy();m=int(.008*sr);y[:m]*=np.linspace(0,1,m)
    weak=env[q-1]>env.max()*.03;m=int((.045 if weak else .022)*sr);y[-m:]*=np.linspace(1,0,m)**(1.5 if weak else 1)
    if at<0:y=y[-at:];at=0
    o[at:at+len(y)]+=y
sf.write(H+'/audio/voice_paced.wav',o[:N],sr)
g=np.arange(0,len(f),8);json.dump({'end':round(END,4),'beat':BEAT,'fps':120,'s':[round(float(v),5) for v in np.append(s[g],END)] if g[-1]!=len(f)-1 else [round(float(v),5) for v in s[g]],'film_end':FE,'words':[[c[0],round(float(S(c[1])),3)] for c in cue['words']],'holds':[[h[1],round(float(S(h[1])),3),h[2]] for h in HOLDS]},open(H+'/data/pace.json','w'),ensure_ascii=False)
print('end %.3f  beats@%.3fs %.2f | reveal %.3f (%.2f beats) | name %.2f beats | pauses %.1fs | cut levels dB '%(END,BEAT,END/BEAT,S(w[83]),S(w[83])/BEAT,S(w[7])/BEAT,sum(h[2] for h in HOLDS)),[round(20*np.log10(env[c]/env.max()+1e-6)) for c in cuts[1:-1]])
