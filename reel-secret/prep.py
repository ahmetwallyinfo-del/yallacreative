"""3D outlines for every word on screen (shared code: ../reel-oneshot/prep.py)."""
import json,os,re,sys;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H+'/../reel-oneshot')
from prep import shape,path,parse_path,pathops,KIT
TEXT="""قول|سِرّ|شغلتك|كلّه|في الفيديو|وببلاش!|طب والناس|هتجيلي|ليه؟|بعد كده|هتجيلك!|عشان|عرفت|السِّر|أكيد|عدّى عليك|ريلز|لمطعم|بيوريك|بيعملوا|الفرايد|تشيكن|إزاي؟|التتبيلة|والدقيق|والزيت|كل حاجة|قدّامك|وبعد الريل|بتعمل إيه؟|بتقوم تعملها|في المطبخ؟|لأ…|بتطلب|أوردر!|إنت|مكنتش محتاج|الطريقة|كنت محتاج|تشوف|إنه بيعملها|صح!|فلو بتركّب|تكييفات|بلاش|عندنا|أفضل خدمة|قول:|لو التكييف|بينقّط|جوّه الأوضة|بُصّ على|خرطوم الصرف|الأول|هيصلّحه|لوحده|ويدعيلك|هيقول:|ده فاهم!|هات رقمه|وخد بالك|أنا لسّه|قايلك سِرّ|من شغلنا إحنا|ومن غير|ما تدفع حاجة|المطلوب|صفر جنيه|ثقتك فينا|قلّت…|ولّا زادت؟|إحنا|يلا|فكرة|اكتبلنا|سِرّ واحد|من شغلتك|سِرّ شغلتي…|ونقولّك|يتقال إزاي|في فيديو|ولو عايز|الناس|تثق فيك|إنت كمان…|؟|٠|١|٢|٣|٤|٥|٦|٧|٨|٩""".split('|')
def ptext(s):                                                    # the Arabic subset has no ! : … — draw them to match the black weight
    m=re.match(r'(.*?)([!:…]?)$',s); b=path(m[1],900)
    if not m[2]: return b
    W={'!':330,':':310,'…':760}[m[2]]; b=b.transform(1,0,0,1,W,0); q=b.getPen()
    def poly(P):
        q.moveTo(P[0]); [q.lineTo(c) for c in P[1:]]; q.closePath()
    dot=lambda x,y,r=98:poly([(x-r,y-r),(x-r,y+r),(x+r,y+r),(x+r,y-r)])
    if m[2]=='!': dot(150,98); poly([(78,270),(46,720),(254,720),(222,270)])
    elif m[2]==':': dot(140,98); dot(140,430)
    else: [dot(110+i*240,98,92) for i in range(3)]
    return b
G={s:shape(ptext(s)) for s in TEXT};pp=pathops.Path();parse_path(re.findall(r'd="([^"]+)"',open(KIT+'yf-icon.svg').read())[1],pp.getPen());G['@bulb']=shape(pp,'evenodd',24,1/1598,-1,.6,52)
json.dump(G,open(H+'/data/glyphs.json','w'),ensure_ascii=False,separators=(',',':'));print(len(G),[k for k in G if not G[k]['p']],{k:(round(v['w'],1),round(v['h'],1)) for k,v in G.items()})
json.dump({s:shape(ptext(s)) for s in ['قول سِرّ','شغلتك','وببلاش!','ورّيهم السِّر','وهيطلبوا','برضه!']},open(H+'/data/glyphs_thumb.json','w'),ensure_ascii=False,separators=(',',':'))   # the covers (thumb.js)
