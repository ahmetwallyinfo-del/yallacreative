"""Prepares data for the one-shot reel: tighter voice + word cues, and Arabic word outlines for 3D text."""
import json, re, os, sys, math
import numpy as np, uharfbuzz as hb, pathops, soundfile as sf
from fontTools.svgLib.path import parse_path
from shapely.geometry import LineString
from shapely.ops import unary_union, polygonize
H=os.path.dirname(os.path.abspath(__file__)); KIT=H+'/../kit/'; SPEED=1.10
RAW="""أسوأ .149 حاجة .4 تبدأ .64 بيها .92 الفيديو 1.08 بتاعك 1.36 هي 1.92 اسمك 2.24 هتقولي 2.93 أومال 3.52 الناس 3.84 هتعرفني 4.04 إزاي 4.56 هتعرفك 5.107 بس 5.84 مش 6.08 في 6.24 أول 6.32 تلات 6.56 ثواني 6.88
تخيل 7.44 واحد 7.76 وقفك 8 في 8.32 الشارع 8.43 وقالك 8.72 مساء 9.5 الخير 9.68 أنا 10.24 أحمد 10.4 وعندي 10.96 خبرة 11.36 عشر 11.76 سنين 12.08 هتسيبه 12.64 وتمشي 13.04 طب 13.6 لو 13.76 قالك 13.92 يا 14.387 أستاذ 14.48 محفظتك 15.04 وقعت 15.6 هتقف 16.305 وتلف 16.64 في 17.08 ساعتها 17.2
الفرق 17.68 إن 18.12 الأول 18.24 اتكلم 18.56 عن 18.92 نفسه 19.04 والتاني 19.44 اتكلم 19.84 عن 20.267 حاجة 20.36 تهمك 20.68 إنت 21.013 فبدل 21.44 أنا 22.08 دكتور 22.24 أسنان 22.56 وهكلمكم 23.04 عن 23.76 غسيل 23.92 السنان 24.24 قول 25.133 إنت 25.253 بتغسل 25.44 سنانك 25.84 غلط 26.24
وعلى 26.94 فكرة 27.12 إنت 27.573 بتسمعني 27.76 بقالك 28.2 شوية 28.48 ولسه 29.04 متعرفش 29.44 أنا 29.84 مين 30 إحنا 30.4 يلا 30.96 فكرة 31.28 وبنعملها 31.76 بالعكس 32.24 نفكر 32.72 نكتب 33.36 نصور 33.973 نمنتج 34.373 وإنت 34.96 مركز 35.28 في 35.64 شغلك 35.76
اكتب 36.307 مجالك 36.56 في 36.88 كومنت 36.96 والفكرة 37.44 علينا 37.92 يلا 38.4 فكرة 38.96 وافتكر 39.52 إن 40 ده 40.16 كله 40.32 كان 40.907 مجرد 41.04 فكرة 41.52 بس 42.08""".split()
W=[[RAW[i],round(float(RAW[i+1])/SPEED,3)] for i in range(0,len(RAW),2)]
def voice():
    from pedalboard import time_stretch
    from pedalboard.io import AudioFile
    f=AudioFile(H+'/audio/voice_take2.mp3'); a=f.read(f.frames); b=time_stretch(a,f.samplerate,SPEED,high_quality=True)
    sf.write(H+'/audio/voice.wav',b.T,int(f.samplerate)); return b.shape[1]/f.samplerate
TEXT="""أسوأ|حاجة|تبدأ بيها|الفيديو|بتاعك|هي|اسمك|هتقولّي:|أومّال|الناس|هتعرفني|إزاي؟|هتعرفك|بس مش|في أول|٣|٢|١|٠|٤|٥|٦|٧|٨|٩|ثواني|؟|تخيّل|واحد|وقّفك|في الشارع|مساء الخير|أنا أحمد|وعندي خبرة|١٠ سنين|هتسيبه|وتمشي|طب لو|قالّك|يا أستاذ!|محفظتك|وقعت!|هتقف|وتلِفّ|في ساعتها|الفرق|الأوّل|اتكلّم عن|نفسه|أنا|والتاني|عن حاجة|تهمّك|إنت|فبدل|أنا دكتور أسنان|وهكلّمكم عن|غسيل السنان|قول:|إنت بتغسل|سنانك|غلط!|وعلى فكرة|إنت بتسمعني|بتسمعني|بقالك|شوية|ثانية|ولسّه|متعرفش|أنا مين|إحنا|يلا|فكرة|وبنعملها|بالعكس|نفكّر|نكتب|نصوّر|نمنتج|وإنت|مركّز|في شغلك|اكتب|مجالك|في كومنت|عيادة أسنان|مطعم|محامي|والفكرة|علينا|وافتكر|إن ده كله|كان مجرد|بس…""".split('|')
face=hb.Face(hb.Blob.from_file_path(KIT+'Cairo-Arabic.ttf'))
def path(s,w):
    font=hb.Font(face); font.set_variations({'wght':w}); p=pathops.Path(); x=0
    for word in reversed(s.split(' ')):
        b=hb.Buffer(); b.add_str(word); b.guess_segment_properties()
        if word.isdigit(): b.direction='ltr'
        hb.shape(font,b)
        for i,q in zip(b.glyph_infos,b.glyph_positions):
            g=pathops.Path(); font.draw_glyph_with_pen(i.codepoint,g.getPen()); g.transform(1,0,0,1,x+q.x_offset,q.y_offset).draw(p.getPen()); x+=q.x_advance
        x+=230
    return p
def rings(p,n):
    out=[]
    for con in p.contours:
        P=[]; cur=None
        def bez(*c):
            for k in range(1,n+1):
                t=k/n; q=[np.array(a,float) for a in c]
                while len(q)>1: q=[u*(1-t)+v*t for u,v in zip(q,q[1:])]
                P.append(tuple(q[0]))
        for op,pts in con.segments:
            if op in('moveTo','lineTo'): P.append(tuple(pts[0])); cur=pts[0]
            elif op=='curveTo': bez(cur,*pts); cur=pts[-1]
            elif op=='qCurveTo':
                q=list(pts)
                while len(q)>=2:
                    c0=q.pop(0); e=q[0] if len(q)==1 else ((c0[0]+q[0][0])/2,(c0[1]+q[0][1])/2); bez(cur,c0,e); cur=e
        if len(P)>2: out.append(P)
    return out
def fill(R,rule):
    def wind(x,y):
        n=0
        for q in R:
            for (ax,ay),(bx,by) in zip(q,q[1:]+q[:1]):
                if (ay>y)!=(by>y) and x<ax+(y-ay)*(bx-ax)/(by-ay): n+=1 if by>ay else -1
        return n
    keep=[]
    for f in polygonize(unary_union([LineString(q+q[:1]) for q in R])):
        c=f.representative_point(); w=wind(c.x,c.y)
        if (w%2 if rule=='evenodd' else w): keep.append(f)
    return unary_union(keep)
def shape(p,rule='nonzero',n=9,k=1/1000,flip=1,eps=1.2,inset=25):   # inset: room for the rounded bevel, so the final weight stays the font's
    g=fill(rings(p,n),rule).buffer(2).buffer(-4).buffer(2).simplify(eps); x0,y0,x1,y1=g.bounds; cx,cy=(x0+x1)/2,(y0+y1)/2
    g=g.buffer(-inset,join_style='mitre').simplify(eps)
    f=lambda r:[[round((x-cx)*k,4),round((y-cy)*k*flip,4)] for x,y in list(r.coords)[:-1]]
    return {'i':inset*k,'w':(x1-x0)*k,'h':(y1-y0)*k,'p':[[f(a.exterior)]+[f(i) for i in a.interiors] for a in getattr(g,'geoms',[g])]}
if __name__=='__main__':
    d=voice(); G={s:shape(path(s,900)) for s in TEXT}
    pp=pathops.Path(); parse_path(re.findall(r'd="([^"]+)"',open(KIT+'yf-icon.svg').read())[1],pp.getPen()); G['@bulb']=shape(pp,'evenodd',24,1/1598,-1,.6,52)
    json.dump(G,open(H+'/data/glyphs.json','w'),ensure_ascii=False,separators=(',',':')); end=round(d*30)/30
    json.dump({'voice':'audio/voice.wav','speed':SPEED,'end':round(end,4),'words':W},open(H+'/data/cues.json','w',encoding='utf8'),ensure_ascii=False)
    print('voice',round(d,2),'words',len(W),'glyphs',len(G),'points',sum(len(r) for g in G.values() for a in g['p'] for r in a)); print([k for k in G if not G[k]['p']])
