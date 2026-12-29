"""Voice + word times. One uncut take; the first line is the one spoken right AFTER the last line, so the loop keeps the speaker's own intonation.
Pauses are only made longer (or a hair shorter) inside real silence between sentences. Writes audio/voice_final.wav and data/words.json."""
import json,os,sys,numpy as np,soundfile as sf
from pedalboard.io import AudioFile
H=os.path.dirname(os.path.abspath(__file__));BT=.5;END=56.;LEAD=.10
RAW="""قول 51.73 سر 51.90 شغلتك 52.14 كله 52.64 في 53.02 الفيديو 53.10 وببلاش 53.76/54.50
طب 3.10 والناس 3.34 هتجيلي 3.72 ليه 4.10 بعد 4.24 كده 4.42/4.73 | هتجيلك 4.96/5.77 | عشان 5.89 عرفت 6.14 السر 6.46/6.96 | أكيد 7.22 عدى 7.50 عليك 7.72 ريلز 8.04 لمطعم 8.34 بيوريك 8.90 بيعملوا 9.44 الفرايد 9.74 تشيكن 10.10 إزاي 10.36/10.82 | التتبيلة 11.04 والدقيق 11.90 والزيت 12.72/13.41 | كل 13.58 حاجة 13.80 قدامك 14.16/14.76 | وبعد 15.06 الريل 15.50 بتعمل 15.76 إيه 16.10/16.33 | بتقوم 16.53 تعملها 16.80 في 17.14 المطبخ 17.22/17.67 | لأ 17.90 بتطلب 18.32 أوردر 18.98/19.45 | إنت 19.62 مكنتش 19.92 محتاج 20.36 الطريقة 20.68/21.21 | إنت 21.48 كنت 21.66 محتاج 21.86 تشوف 22.24 إنه 22.70 بيعملها 22.96 صح 23.42/23.85 | فلو 24.08 بتركب 24.52 تكييفات 24.92/25.54 | بلاش 25.73/26.26 | عندنا 26.47 أفضل 26.98 خدمة 27.50/27.93 | قول 28.20/28.62 | لو 28.73 التكييف 28.90 بينقط 29.32 جوه 29.74 الأوضة 30.02 بص 30.50 على 30.84 خرطوم 31.00 الصرف 31.38 الأول 31.70/32.17 | فيه 32.40 اللي 32.56 هيصلحه 32.66 لوحده 33.18 ويدعيلك 33.62/34.42 | وفيه 34.61 اللي 34.88 هيقول 34.98 ده 35.40 فاهم 35.84/36.31 | هات 36.50 رقمه 36.75/37.12 | وخد 37.38 بالك 37.64 أنا 38.15 لسه 38.40 قايلك 38.70 سر 39.04 من 39.30 شغلنا 39.42 إحنا 39.86/40.32 | ومن 40.45 غير 40.68 ما 40.98 تدفع 41.08 حاجة 41.44/41.77 | ثقتك 42.13 فينا 42.50 قلت 42.75/43.21 | ولا 43.42 زادت 43.62/44.14 | إحنا 44.39/44.91 | يلا 45.03 فكرة 45.42/45.86 | اكتبلنا 46.11 سر 46.54 واحد 46.80 من 47.08 شغلتك 47.20/47.79 | ونقولك 47.89 يتقال 48.36 إزاي 48.66 في 48.92 فيديو 49.04/49.41 | ولو 49.62 عايز 49.82 الناس 50.08 تثق 50.32 فيك 50.62 إنت 50.84 كمان 51.06/51.54"""
# extra silence wanted after a phrase (its last word); everything is then snapped so sentences start on the half beat
WANT={'وببلاش':.30,'السر':.22,'قدامك':.12,'المطبخ':.26,'أوردر':.34,'صح':.42,'خدمة':.14,'الأول':.22,'رقمه':.34,'حاجة':.12,'زادت':.40,'فكرة':.40,'فيديو':.14,'كده':.05,'إزاي':.06,'الطريقة':.0,'ويدعيلك':.0}
a=AudioFile(H+'/audio/voice_raw.mp3');x=a.read(a.frames).mean(0);sr=int(a.samplerate)
seg=[]                                                            # phrases: [[word,raw]…], raw end
for ph in RAW.replace('\n',' | ').split('|'):
    q=ph.split();W=[];e=None
    for w,t in zip(q[::2],q[1::2]):
        if '/' in t:t,e=t.split('/')
        W.append([w,float(t)])
    seg.append([W,float(e)])
out=np.zeros(int(END*sr));words=[];P=[];t=LEAD;prev=None
def lay(s0,s1,at):                                                # copy raw [s0,s1] so that raw s0 lands at `at`, 6 ms fades in the silence
    y=x[int(s0*sr):int(s1*sr)].copy();f=int(.006*sr);y[:f]*=np.linspace(0,1,f);y[-f:]*=np.linspace(1,0,f);i=int(round(at*sr));y=y[:max(0,len(out)-i)] if i>=0 else y[-i:];i=max(0,i);out[i:i+len(y)]+=y
for k,(W,e) in enumerate(seg):
    if k:
        gap=W[0][1]-prev_raw if k>1 else .20;w=t+gap+WANT.get(words[-1][0],0.);strong=words[-1][0] in WANT;g=BT/2 if strong else BT/8 if W[0][0]!='يلا' else .001;s=np.round(w/g)*g
        if s-t<.07 and g>.01:s+=g
        if W[0][0]=='إحنا' and len(W)==1:s=48.0-(seg[k+1][0][0][1]-W[0][1])
        P.append([round(float(s),3),round(float(s-t),3)]);t=float(s)
    a0=min(.10,(W[0][1]-prev_raw)/2 if k>1 else .10);b0=min(.12,(seg[k+1][0][0][1]-e)/2 if 0<k<len(seg)-1 else .12);lay(W[0][1]-a0,e+b0,t-a0)
    for i,(w,r) in enumerate(W):words.append([w,round(t+r-W[0][1],3),round(t+(W[i+1][1] if i+1<len(W) else e)-W[0][1],3)])
    t+=e-W[0][1];prev_raw=e
print('voice ends %.2f of %.0f s'%(t,END));sf.write(H+'/audio/voice_final.wav',out,sr);json.dump({'end':END,'beat':BT,'words':words},open(H+'/data/words.json','w'),ensure_ascii=False)
print(' '.join('%d:%s@%.2f'%(i,w[0],w[1]) for i,w in enumerate(words)))
