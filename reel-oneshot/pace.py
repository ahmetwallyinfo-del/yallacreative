"""Pacing. The voice is one uncut take: pauses are only made longer inside real silence between sentences.
The film clock (choreography in sets.js) follows it on the smoothest possible curve, so the camera glides instead of braking.
Writes audio/voice_final.wav and data/pace.json."""
import json,os,sys,numpy as np,soundfile as sf,clarabel,scipy.sparse as sp
from scipy.interpolate import BSpline
from pedalboard.io import AudioFile
H=os.path.dirname(os.path.abspath(__file__));cue=json.load(open(H+'/data/cues.json'));w=np.array([x[1] for x in cue['words']]);FE=cue['end'];n=len(w)
T3=json.load(open(H+'/data/words_take3.json'));BT=.5;END=float(os.environ.get('END','53'));LING=float(os.environ.get('LING','1.5'))
PAUSE={7:.20,19:.25,35:.12,42:.25,46:.06,52:.06,58:.20,66:.14,67:.22,71:.20,81:.10,82:.05,84:.33,86:.42,87:.0,88:.0,89:.0,90:.0,94:.08,98:.05,100:.08,101:.0,102:.06,106:.12,109:.08}
a=AudioFile(H+'/audio/voice_take3.mp3');x=a.read(a.frames).mean(0);sr=int(a.samplerate)
m=int(.012*sr);e=np.sqrt(np.convolve(x**2,np.ones(m)/m,'same'));db=20*np.log10(e/e.max()+1e-6);quiet=db<-50
ed=np.flatnonzero(np.diff(np.concatenate([[0],(db<-50).astype(int),[0]])));RUN=[(p/sr,q/sr) for p,q in zip(ed[::2],ed[1::2]) if q-p>.05*sr and db[p:q].min()<-65]
on=np.array([s for _,s,_ in T3]);cuts={}                              # true onsets: where the silence before a word ends
for k in range(n):
    c=[r for r in RUN if -.34<r[1]-on[k]<.12 and (k==0 or (r[0]+r[1])/2>T3[k-1][1]+.08)]
    if c:
        r=max(c,key=lambda r:r[1]-r[0]);on[k]=r[1]
        if k-1 in PAUSE:cuts[k-1]=int((r[0]+r[1])/2*sr)
if os.environ.get('DBG'):print('moved onsets:',' '.join('%d %s %.2f>%.2f'%(k,T3[k][0],T3[k][1],on[k]) for k in range(n) if abs(on[k]-T3[k][1])>.05))
for k in PAUSE:
    if k not in cuts:sys.exit('no real silence after word %d %s'%(k,T3[k][0]))
def onsets(P):return on+np.array([sum(d for q,d in P.items() if q<k) for k in range(n)])
# sentences start on the half beat (nudge each pause by at most an eighth), the odd half bar at the end is a breath before the loop
P=dict(PAUSE);LEAD=.10
raw_end=lambda P:LEAD+len(x)/sr+sum(P.values())
for k in sorted(P):
    t=LEAD+onsets(P)[k+1];G_=BT/4 if 84<=k<=102 else BT/2;g=round(t/G_)*G_;P[k]=max(-.07 if k>=84 else .02,P[k]+g-t)      # (a hair of pure silence may go, never sound)
t=LEAD+onsets(P);print('voice ends %.2f, film %.2f, reveal %.3f, pauses added %.1f s'%(raw_end(P),END,t[83],sum(P.values())))
o=np.zeros(int(END*sr));prev=0;at=LEAD
for k in sorted(cuts)+[None]:
    q=cuts[k] if k is not None else len(x);seg=x[prev:q];i=int(round((at+prev/sr)*sr));o[i:i+len(seg)]+=seg[:max(0,len(o)-i)];prev=q
    if k is not None:at+=P[k]
sf.write(H+'/audio/voice_final.wav',o,sr)
# ---------- smoothest film clock through the word times (quintic spline, interior point) ----------
fps=60;N=int(END*fps)+1;ts=np.arange(N)/fps;KN=.125;deg=5;kn=np.concatenate([[0]*deg,np.arange(0,END+KN/2,KN),[END]*deg]);M=len(kn)-deg-1
B=lambda q,d=0:sp.csc_matrix(np.nan_to_num(np.array([BSpline(kn,np.eye(M)[i],deg).derivative(d)(q) if d else BSpline(kn,np.eye(M)[i],deg)(q) for i in range(M)]).T))
mid=np.arange(0,END,.05)+.025;D2,D3,D1=B(mid,2),B(mid,3),B(mid,1)
KEY={7,42,58,71,83,84,86,87,88,89,90,95,100,101,103}                 # these words must land exactly
SLOW=[(22.78,.14,.30),(34.62,.16,.35),(29.48,.10,.26),(30.10,.09,.38),(30.60,.09,.40),(31.05,.09,.36),(31.52,.09,.42),(28.7,.22,.38)]   # linger here (film time, half width, wanted speed)
Bw=B(t);kk=np.array([k in KEY for k in range(n)]);vt=np.full(n,.6)
LK=json.load(open(H+'/data/clock_lock.json'));lt=np.arange(0,LK['until']*fps+1,3)/fps;lf=np.array(LK['f60'])[::3][:len(lt)];Bk=B(lt)          # this part is approved: its clock no longer moves
keep=t<LK['until'];f=np.interp(ts,np.r_[0,t[1:],END],np.r_[0,w[1:],FE])
for it in range(7):
    lo=w-np.where(kk,.03,.06)*vt;hi=w+np.where(kk,.05,.15)*vt;lo=np.where(keep,w-.3,lo);hi=np.where(keep,w+.3,hi)          # seconds on screen, whatever the film speed
    tg=np.zeros(len(mid));wt=np.zeros(len(mid));fm=np.interp(mid,ts,f)
    for c,h,v0 in SLOW:
        q=np.exp(-.5*((fm-c)/h)**2);wt=np.maximum(wt,q);tg=np.where(q>=wt-1e-12,v0,tg)
    P2=2*(D2.T@D2+.02*D3.T@D3+D1.T@sp.diags(LING*wt)@D1);q_=-2*D1.T@(LING*wt*tg)
    G=sp.vstack([B([0.]),B([END]),D1,-D1,Bw,-Bw],format='csc');h=np.concatenate([[0],[FE],np.full(len(mid),1.2),np.full(len(mid),-.22),hi,-lo])
    P2=P2+2*4e3*sp.csc_matrix(Bk.T@Bk);q_=q_-2*4e3*Bk.T@lf;st=clarabel.DefaultSettings();st.verbose=False;r=clarabel.DefaultSolver(sp.triu(P2,format='csc'),q_,G,h,[clarabel.ZeroConeT(2),clarabel.NonnegativeConeT(len(h)-2)],st).solve();cf=np.array(r.x);f=B(ts)@cf;vt=.5*vt+.5*np.clip(B(t,1)@cf,.2,1)
v=B(ts,1)@cf;print('solver',r.status,'speed %.2f..%.2f, hardest ramp %.2f /s'%(v.min(),v.max(),np.abs(B(ts,2)@cf).max()));print('approved part moved by at most %.4f s'%np.abs(B(lt)@cf-lf).max());nl=len(LK['f60']);bl=np.clip((np.arange(nl)-(nl-31))/30,0,1);f[:nl]=np.array(LK['f60'])*(1-bl)+f[:nl]*bl;f[0]=0;f[-1]=FE
S=lambda q:np.interp(q,f,np.arange(N)/fps);late=S(w)-t;print('text vs voice: %.3f early .. %.3f late'%(-late.min(),late.max()))
fg=np.arange(0,int(FE*240)+1)/240;json.dump({'end':END,'fps':240,'beat':BT,'film_end':FE,'s':[round(float(q),5) for q in S(fg)]+[END],'f60':[round(float(q),5) for q in f],'words':[[c[0],round(float(q),3),round(float(z+at_),3)] for c,q,z,at_ in zip(T3,t,[y[2]-y[1] for y in T3],t)],'pauses':sorted([round(float(t[k+1]),3),round(P[k],3)] for k in P)},open(H+'/data/pace.json','w'),ensure_ascii=False)
if len(sys.argv)>1:print(' '.join('%s@%.2f/%.2f'%(c[0],q,np.interp(q,ts,v)) for c,q in zip(T3,t)))
