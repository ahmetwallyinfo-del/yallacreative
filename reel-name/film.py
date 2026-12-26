"""The whole reel as 8 shots. Every move is keyed to a spoken word in cues.json, so a new recording only needs new cues.
Usage: python film.py <A..H> <outdir> [width] [samples] [fps] [t1,t2,... only these times]"""
from props import *
import json
HERE=os.path.dirname(os.path.abspath(__file__)); cue=json.load(open(HERE+'/cues.json',encoding='utf8')); W=[w[1] for w in cue['words']]; END=cue['end']
shot,outdir=sys.argv[1],sys.argv[2]; arg=lambda i,d:type(d)(sys.argv[i]) if len(sys.argv)>i else d
width,spp,fps=arg(3,288),arg(4,6),arg(5,12); only=[float(x) for x in sys.argv[6].split(',')] if len(sys.argv)>6 else None
CUT=dict(A=0,B=W[8]-.1,C=W[20]-.1,D=W[36]-.02,E=W[47]-.1,F=W[59]-.05,G=W[67],H=W[72]-.06,I=END); T0,T1=CUT[shot],CUT[chr(ord(shot)+1)]
# ---- motion helpers
cl=lambda x:max(0.,min(1.,x))
def ez(t,a,b): k=cl((t-a)/max(1e-6,b-a)); return k*k*(3-2*k)
def ein(t,a,b): return cl((t-a)/(b-a))**2.4
def eout(t,a,b): return 1-(1-cl((t-a)/(b-a)))**3
def pop(t,a,d=.34): k=cl((t-a)/d); return 0 if k<=0 else 1+2.3*(k-1)**3+1.3*(k-1)**2
def bump(t,a,d=.3): k=(t-a)/d; return math.sin(math.pi*k) if 0<k<1 else 0
def shake(t,a,amp): d=t-a; return V(math.sin(d*61),0,math.cos(d*47))*amp*math.exp(-5.5*d) if d>=0 else V(0,0,0)
def sc(o,k): o.scale=(max(k,1e-4),)*3
mix=lambda a,b,k:Vector(a).lerp(Vector(b),k)
def look(loc,target,roll=0): c=S.camera; c.location=loc; q=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y'); c.rotation_euler=q.to_euler(); c.rotation_euler.rotate_axis('Z',roll)
def lens(k=.25): return S.camera.location+S.camera.rotation_euler.to_quaternion()@Vector((0,0,-k))   # a point just in front of the camera
def wipe(t,o,home,first=True,last=True):
    "The ball flies out of the lens at the start of a shot and back into it at the end: hides every cut."
    a=1-eout(t,T0+.045,T0+.45) if first else 0; b=ein(t,T1-.34,T1-.06) if last else 0; o.location=mix(home,lens(),max(a,b))
def clone(e):
    n=bpy.data.objects.new('c',None); C.objects.link(n)
    for ch in ([e] if e.type!='EMPTY' else e.children): c=ch.copy(); C.objects.link(c); c.parent=n; 
    return n
def off(o): o.location=(0,0,-900)

def A():
    world('#0A0A0A',.35); backdrop('#2c2b28','#0A0A0A',34,h=40,k=.8,mid='#191917'); g=mat('slab','#45433c',.42); box('under',(0,0,-.75),(60,60,.1),mat('u','#050505',.9))
    ns=18; rg=[0,.55,1.2,2.1,3.4,5.6,9,16,30]; ang=[[2*math.pi*(j+R.uniform(-.3,.3))/ns for j in range(ns)] for _ in rg]; rad=[[r*R.uniform(.88,1.12) if r<16 else r for _ in range(ns)] for r in rg]; sl=[]
    for i in range(len(rg)-1):
        for j in range(ns):
            q=[(rad[a][b%ns]*math.cos(ang[a][b%ns]),rad[a][b%ns]*math.sin(ang[a][b%ns])) for a,b in((i,j),(i,j+1),(i+1,j+1),(i+1,j))]
            if i==0: q=q[1:]
            cx=sum(p[0] for p in q)/len(q); cy=sum(p[1] for p in q)/len(q); n=len(q); k=max(0,1-math.hypot(cx,cy)/5.2)
            vs=[((p[0]-cx)*1.001,(p[1]-cy)*1.001,z) for z in (0,-.4) for p in q]
            me=bpy.data.meshes.new('sh'); me.from_pydata(vs,[],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(a,a+n,(a+1)%n+n,(a+1)%n) for a in range(n)]); me.materials.append(g); o=link('sh',me); o.location=(cx,cy,0)
            h=max(.2,math.hypot(cx,cy)); r=.5*k*R.uniform(.3,1); sl.append((o,cx,cy,-.32*k*k+R.uniform(0,.22)*k,-cy/h*r*.8,cx/h*r*.8,k))
    deb=[]
    for _ in range(46):
        a=R.random()*6.28; s=.03+.10*R.random()**2; o=box('deb',(0,0,-9),(s,s*R.uniform(.5,1.3),s),g); deb.append((o,V(math.cos(a),math.sin(a)*.7,0)*R.uniform(.7,2.9),R.uniform(.8,3.0),V(R.random()*6,R.random()*6,R.random()*6)))
    nm=text('اسمك',V(0,0,.98),mat('nm',CREAM,.28,coat=.4),width=2.6,depth=.46,bevel=.028); t1=text('أسوأ حاجة',V(0,1.6,3.85),mat('t1',CREAM,.4),width=2.7,depth=.14,bevel=.012); t2=text('تبدأ بيها الفيديو',V(0,1.6,3.05),mat('t2','#A6A39A',.4),width=2.7,depth=.12,bevel=.01)
    b=ball(V(0,0,0),.17); light('AREA',V(-4,-4,6),800,'#FFF1D6',1.2,(0,0,.6)); light('AREA',V(4,4,3),330,LIME,2.5,(0,0,.8)).visible_glossy=False; light('AREA',V(2,-6,4),130,'#FFFFFF',3,(0,1,3)); hit=W[7]+.06
    def up(t):
        h=t>=hit; d=t-hit; e=eout(t,hit,hit+.22)
        for o,cx,cy,dz,rx,ry,k in sl: w=eout(t,hit+.05*(1-k),hit+.25+.05*(1-k)); o.location=(cx,cy,dz*w); o.rotation_euler=(rx*w,ry*w,0)
        for o,v,vz,r in deb:
            if h: s=1-math.exp(-3.2*d); o.location=(v.x*s*1.1,v.y*s*1.1,.1+vz*s*1.15-.35*d*d); o.rotation_euler=r*(s+.15*d)
            else: o.location=(0,0,-9)
        nm.location=(0,0,.98+9*(1-ein(t,hit-.34,hit)) if t<hit else .98+.10*math.exp(-7*d)*abs(math.sin(16*d))); nm.rotation_euler=(math.pi/2,.075+.10*math.exp(-6*max(d,0))*math.cos(22*max(d,0))-(.35*(1-ein(t,hit-.34,hit)) if not h else 0),0)
        sc(t1,pop(t,-.2)*(1+.06*bump(t,W[1],.2))); sc(t2,pop(t,W[2])); k=cl((t-W[0])/(W[5]+.3-W[0])); x=mix((1.15,1.3,0),(-1.2,1.3,0),k).x
        home=V(x,1.2,4.35+.42*abs(math.sin(k*math.pi*4))) if t<W[5]+.3 else mix((-1.2,1.2,4.35),(1.12,-.6,2.2),ez(t,W[5]+.3,W[6]-.1))+V(0,0,.55*bump(t,hit,.7))
        z=ez(t,W[5]+.35,hit); look(mix((0,-7.6,3.2),(-.35,-7.4+.25*max(d,0),2.9),z)+shake(t,hit,.16),mix((0,0,3.35),(0,0,1.95),z)); wipe(t,b,home,first=False)
    return up,48
def B():
    world(CREAM,.6); floor(mat('fl','#EFE9DA',.55)); backdrop('#F5F1E6','#DCD6C5',40,h=60,k=.95); cols=[('#3a3936','#CDBFA3'),('#8B8779','#D9B48C'),(CREAM,'#B98F66'),('#5e5b54','#E2C7A2')]
    P=[person(V(0,0,-50),0,*c) for c in cols]; q0=text('؟',V(0,0,-50),lime(.75),width=.30,depth=.09,bevel=.01); crowd=[]
    for r in range(3):
        for c in range(5):
            x=(c-2)*1.22+(.61 if r%2 else 0)+R.uniform(-.06,.06); y=.2+r*2.3; crowd.append((clone(P[R.randrange(4)]),clone(q0),V(x,y,0),R.uniform(-.25,.25),R.random(),len(crowd)))
    order=sorted(crowd,key=lambda c:-abs(c[2].x)); grp={id(c[0]):i*3//len(order) for i,c in enumerate(order)}
    for _,q,*_x in crowd:
        for c in q.children: c.location=(0,0,0)
    ink=inkmat(); a1=text('هتعرفني',V(0,3,4.55),ink,width=2.5,depth=.18,bevel=.014); a2=text('إزاي؟',V(0,3,3.55),ink,width=1.5,depth=.18,bevel=.014); N=[text(d,V(0,-.6,3.7),ink,height=1.5,depth=.4,bevel=.03) for d in '٣٢١']; se=text('ثواني',V(0,-.6,2.5),mat('mut','#77736A',.4),width=1.2,depth=.14,bevel=.01)
    b=ball(V(0,0,0),.17); light('AREA',V(-5,-5,9),900,'#FFF1D6',1.4,(0,2,1)); light('AREA',V(5,-6,5),150,'#FFFFFF',4,(0,0,1)); n0=W[14]-.12; st=.58
    def up(t):
        for e,q,p,yaw,rn,i in crowd:
            go=n0+st*(grp[id(e)]+.35)+rn*.12; k=ein(t,go,go+.75) if i!=2 else 0; s=1 if p.x>=0 else -1; hop=.10*abs(math.sin(9*(t+rn)))*(1 if 0<k<1 else .25*bump(t,W[9]+rn*.7,.3)*4)
            e.location=p+V(s*k*7,0,hop); e.rotation_euler=(0,0,yaw+s*1.4*ez(t,go-.15,go+.1)*(i!=2)); q.location=p+V(s*k*7,0,2.0+.05*math.sin(6*t+rn*6))+hop*V(0,0,1); sc(q,pop(t,W[9]+rn*.8)*(1-ez(t,go-.1,go+.15)*(i!=2))); 
        o=1-ez(t,W[13]-.05,W[13]+.2); sc(a1,pop(t,W[11])*o); sc(a2,pop(t,W[12])*o)
        for i,n in enumerate(N): sc(n,pop(t,n0+st*i,.28)*(1-ez(t,n0+st*(i+1)-.1,n0+st*(i+1)) if i<2 else 1))
        sc(se,pop(t,n0+.1)); z=ez(t,W[13],n0+.1); a=t-T0; look(mix((.4-.10*a,-8.0,3.5),(0,-8.8,3.0),z)+sum((shake(t,n0+st*i,.05) for i in range(3)),V(0,0,0)),mix((0,1.2,2.45),(0,0,2.2),z)); 
        wipe(t,b,mix((1.35,-.4,2.55),(1.25,-.9,3.6+.5*max(bump(t,n0+st*i,.4) for i in range(3))),z))
    return up,46
def Cc():
    world(CREAM,.6); backdrop('#F5F1E6','#DCD6C5',60,h=60,k=.95); street(False); ah=person(V(0,0,0),.95,'#3a3936','#CDBFA3',True,1.05); yo=person(V(0,0,0),0,CREAM,'#D9B48C',s=1.05)
    g,L=bubble([('مساء الخير',.62,700),('أنا أحمد',.55,850),('وعندي خبرة ١٠ سنين',.86,700)],V(-.02,.1,3.32),3.0,mat('bf','#8B8779',.5),mat('bi',CREAM,.5),-.24,-.03); g0=g.location.copy(); im=text('تخيّل',V(0,-.4,3.5),inkmat(),width=2.5,depth=.24,bevel=.016)
    b=ball(V(0,0,0),.13); light('AREA',V(-5,-5,9),950,'#FFF1D6',1.2,(0,0,1)); light('AREA',V(5,-6,5),160,'#FFFFFF',4,(0,0,1)); fall=W[35]+.05; land=fall+.36
    def up(t):
        k=eout(t,W[21]-.1,W[22]+.05); ah.location=mix((-4.2,.2,.02),(-.85,.2,.02),k)+V(0,0,.16*abs(math.sin(k*9.4))*(1-k)+.05*max(bump(t,W[i],.22) for i in (26,28,29,30,31,33))); ah.rotation_euler=(0,.10*math.sin(7*t)*(W[26]<t<W[34]),.95)
        a=ez(t,T0+.1,W[22]); m=ein(t,W[34]+.05,W[35]+.75); w=(a<1)*(a>0)+(m>0); yo.location=mix(mix((3.6,-.9,.02),(1.1,-.7,.02),a),(4.6,-1.7,.02),m)+V(0,0,.09*abs(math.sin(11*t))*(1 if w else 0)); yo.rotation_euler=(0,0,-1.985+3.35*ez(t,W[34]-.1,W[34]+.28))
        sc(im,pop(t,W[20])*(1-ez(t,W[24]+.05,W[24]+.25))); s=.62*pop(t,W[26]-.1)+.17*pop(t,W[28])+.19*pop(t,W[30])+.10*ez(t,W[31],W[33]+.2); sc(g,s); sc(L[1],pop(t,W[26])); sc(L[2],pop(t,W[28])); sc(L[3],pop(t,W[30]))
        f=ein(t,fall,land); g.location=mix(g0,(-.05,-1.7,.06),f)+V(0,0,.12*bump(t,land,.25)); g.rotation_euler=(-.35*f,.20*f+.03*math.sin(9*t)*(1-f)*(t>W[30]),0)
        look(V(.2+.1*(t-T0)*.4,-8.3,1.75)+shake(t,land,.14)+sum((shake(t,W[i],.03) for i in (26,28,30)),V(0,0,0)),V(.1,0,2.12-.45*ez(t,fall,land+.1))); wipe(t,b,mix((.35,-.9,1.75+.08*math.sin(5*t)),(-1.15,-.9,3.6),ez(t,fall,land+.05)))
    return up,46
def D():
    world('#0A0A0A',.4); backdrop('#46570c','#0A0A0A',60,h=60,k=.7,mid='#1a2107'); street(True); yo=person(V(0,0,0),0,CREAM,'#D9B48C',s=1.12); w=wallet(); a1=text('محفظتك',V(0,1.9,4.05),lime(.7),width=2.5,depth=.24,bevel=.018); a2=text('وقعت',V(0,1.9,3.12),mat('c',CREAM,.3,coat=.4,emit=.1),width=1.55,depth=.24,bevel=.018)
    sp=light('SPOT',V(-1.2,-5.2,5.5),3600,'#F6FFD8',.15,(-.25,-3.6,0),math.radians(24)); light('SPOT',V(-3,-4,6),2600,'#FFF1D6',.5,(.5,1.2,1),math.radians(44)); light('AREA',V(3,4,4),260,LIME,2,(.5,1.6,1)).visible_glossy=False; light('AREA',V(-2,-3,6),160,'#FFFFFF',3,(0,2,3.7)); b=ball(V(0,0,0),.14); land=W[42]+.12
    def up(t):
        k=ez(t,T0-.3,W[43]); yo.location=mix((-.1,-2.2,.02),(.55,1.6,.02),k)+V(0,0,.10*abs(math.sin(9*t))*(t<W[43])+.28*bump(t,W[44]-.02,.3)); yo.rotation_euler=(0,0,math.pi-(math.pi+.42)*eout(t,W[44],W[44]+.30))
        f=cl((t-W[39])/(land-W[39])); z=2.75*(1-f**1.7); d=t-land; w.location=(-.28,-3.6,.02+z+(.16*abs(math.sin(9*d))*math.exp(-6*d) if d>0 else 0)); q=1-f; w.rotation_euler=(.10+3.6*q,-.05+1.1*q,.42+2.6*q); sc(w,.98*pop(t,W[39]-.05,.2)); sp.data.energy=500+3400*ez(t,W[39],land)
        sc(a1,pop(t,W[41])); sc(a2,pop(t,W[42])); o=ez(t,W[44],T1); r=8.3; an=-.20*o; look(V(math.sin(an)*r-.1,-1.6-math.cos(an)*(r-1.6),1.25-.15*o)+shake(t,land,.10),mix((0,0,1.95),(-.12,0,1.8),o)); wipe(t,b,V(-1.12,-2.0,1.05+.10*math.sin(4*t)))
    return up,43
def E():
    world('#0A0A0A',.35); floor(mat('fl','#101010',.25,coat=.4)); backdrop('#3E4D0B','#0A0A0A',40,h=60,k=.6,mid='#161C07')
    mr=solid('mir',rrect_path(2.5,3.6,.35),width=2.5,depth=.02,bevel=0,m=mat('mirror','#E8E8E8',.015,metal=1)); mr.location=(.35,1.7,2.05); fr=solid('fr',rrect_path(2.8,3.9,.5),width=2.8,depth=.16,bevel=.04,m=mat('frm',CREAM,.35)); fr.location=(.35,1.82,2.05); backdrop('#5a584f','#a39f92',-13,h=30,k=.55); ah=person(V(1.05,-.2,.02),math.pi+.18,'#3a3936','#CDBFA3',True,1.12)
    bs=[]
    for i,(x,z,s) in enumerate([(-.05,3.35,1.),(1.15,3.6,.8),(-.75,2.5,.7),(-.75,4.25,.8),(.45,4.45,.7),(1.45,2.75,.6)]): g,_=bubble([('أنا',.5,900)],V(x,-.9,z),.85*s,mat('bf','#8B8779',.5),mat('bi',CREAM,.5),-.2,0); bs.append(g)
    for q in (light('AREA',V(-3,-3,5),420,'#FFF1D6',1.2,(.8,0,1)),light('AREA',V(-.5,1.0,3.5),190,'#FFFFFF',1.0,(1,-.2,1.2)),light('AREA',V(-1,-5,4),90,'#FFFFFF',3,(0,0,3))): q.visible_glossy=False
    X=16
    w=wallet(); a1=text('حاجة تهمّك',V(X,.6,4.1),mat('c',CREAM,.3,coat=.4,emit=.1),width=2.7,depth=.2,bevel=.014); a2=text('إنت',V(X,-.4,2.05),lime(.7,.16),width=2.35,depth=.5,bevel=.035); light('SPOT',V(X-1,-4,7),3800,'#F6FFD8',.3,(X,0,1.8),math.radians(38)); light('AREA',V(X+3,2,3),260,LIME,2,(X,0,2)).visible_glossy=False; light('AREA',V(X-3,-5,3),160,'#FFFFFF',2.5,(X,0,2)); b=ball(V(0,0,0),.15); wp=W[53]-.12
    def up(t):
        ah.location=(1.05,-.2,.02+.07*abs(math.sin(8*t))*(t<wp)); ah.rotation_euler=(0,.05*math.sin(7*t),math.pi+.12)
        for i,g in enumerate(bs): sc(g,pop(t,W[49]-.1+i*.21,.26))
        k=ez(t,wp,wp+.32); x=X*k; hit=W[58]+.02; w.location=(X,-.2,1.9+.10*math.sin(3*t)+2.6*ein(t,hit-.25,hit+.1)); w.rotation_euler=(1.0,.15*math.sin(2*t),1.6*t); sc(w,1.5*(1-ez(t,hit-.1,hit+.1))); sc(a1,pop(t,W[56])); s=pop(t,hit-.05,.30); sc(a2,s)
        dol=eout(t,hit-.1,T1); look(V(x-1.25*(1-k)-.35*k,-7.9+.45*dol+.4*ez(t,T0,wp),2.0)+shake(t,hit,.12),V(x+.25*(1-k),0,2.3+.2*k)); wipe(t,b,mix((-.75,-.9,1.35),(X-1.15,-1,3.35),k))
    return up,46
def F():
    world('#B5B2A8',.65); floor(mat('fl','#9a978e',.5)); backdrop('#A6A39A','#77746c',26,h=50,k=.75); body=solid('ph',rrect_path(2.35,4.5,.38),width=2.35,depth=.22,bevel=.05,m=mat('ph','#2B2B2A',.25,coat=.5)); scr=solid('sc',rrect_path(2.15,4.3,.30),width=2.15,depth=.02,bevel=0,m=mat('scr','#C9C5B9',.4)); scr.location=(0,-.17,0)
    dk=mat('tx','#2B2B2A',.6); L=[text(s,V(0,-.19,z),dk,width=w,depth=.016,bevel=0) for s,w,z in (('أنا دكتور أسنان',1.75,1.15),('وهكلّمكم عن',1.4,.45),('غسيل السنان',1.5,-.25))]; bars=[box('br',(0,-.19,-1.0-i*.28),(1.6-.3*(i%2),.03,.10),mat('br','#A8A498',.6),bev=.01) for i in range(4)]
    ph=group([body,scr]+L+bars,V(0,0,0)); th=bpy.data.objects.new('th',None); C.objects.link(th); sk=mat('sk','#D9B48C',.45); r=.27; o=lathe('fg',[(r*math.sin(math.pi/2*i/12),-r*math.cos(math.pi/2*i/12)) for i in range(13)]+[(r*1.08,1.2),(r*1.15,3.4)],sk); o.parent=th; o.rotation_euler=Vector((.45,-.62,-.80)).to_track_quat('Z','Y').to_euler()
    light('AREA',V(-4,-4,7),700,'#FFFFFF',2,(0,0,2)); light('AREA',V(4,-5,3),120,'#FFFFFF',3,(0,0,2)); b=ball(V(0,0,0),.15,.75); base=[l.location.copy() for l in L]; bb=[x.location.copy() for x in bars]; sw=W[66]+.12
    def up(t):
        ph.location=(0,0,2.5+.04*math.sin(3*t)-3*(1-eout(t,T0,T0+.4))); ph.rotation_euler=(-.05,.02*math.sin(2*t),.10*math.sin(1.3*t)); k=ein(t,sw,sw+.42)
        for l,p,c in zip(L,base,(60,63,65)): z=p.z+3.4*k; l.location=(p.x,p.y,z); sc(l,pop(t,W[c],.25)*cl((2.05-z)/.25))
        for x,p in zip(bars,bb): z=p.z+3.4*k; x.location=(p.x,p.y,z); x.hide_render=z>1.95
        a=ez(t,W[65],sw); th.location=mix(mix((1.6,-1.4,-.8),(.35,-.52,1.35),a),(.30,-.50,3.5),ez(t,sw,sw+.40)); look(V(0,-8.2+.5*ez(t,T0,T1),2.3),V(0,0,2.45),.02*math.sin(t)); wipe(t,b,V(1.45,-.7,3.9),last=False)
    return up,46
def G():
    world('#FFFFFF',.42); floor(mat('fl','#A9DB00',.5)); backdrop('#C6FF00','#B4EA00',30,h=50,k=.92); to=tooth(); br=brush(); fo=[]
    for _ in range(26): r=.04+.10*R.random(); a=R.uniform(-1.3,1.1); q=lathe('bb',[(r*math.sin(math.pi*i/20),-r*math.cos(math.pi*i/20)) for i in range(21)],mat('bub','#FFFFFF',.08,coat=1),24); fo.append((q,V(a,R.uniform(-.9,-.1),2.02+R.uniform(-.25,.55)*(1-abs(a)*.5)),R.random()))
    ink=inkmat(); say=text('قول',V(0,0,3.0),ink,width=2.1,depth=.3,bevel=.02); a1=text('إنت بتغسل',V(0,1.2,4.62),ink,width=2.6,depth=.2,bevel=.014); a2=text('سنانك غلط',V(0,1.2,3.72),ink,width=2.8,depth=.2,bevel=.014)
    light('AREA',V(-5,-3.5,6),430,'#FFFAFF',1.6,(0,0,1.3)); light('AREA',V(4,-4,3),110,'#FFFFFF',3,(0,0,1.4)); h=W[68]-.06
    def up(t):
        sc(say,(.7+.3*pop(t,T0-.12,.3))*(1-ez(t,h-.1,h+.02))); s=pop(t,h,.36); to.scale=(max(s,.001)*(1+.05*math.sin(24*t)*(t>h+.3)*.4),)*3; to.location=(-.12,0,.1); to.rotation_euler=(0,-.06+.05*math.sin(18*t)*(t>h+.35),.25)
        k=eout(t,h+.12,h+.45); br.location=mix((3.6,-.35,4.4),(-.05,-.35,2.42),k)+V(.22*math.sin(18*t)*k,0,.09*math.sin(18*t)*k); br.rotation_euler=(.25,-.42,-.12)
        for q,p,r in fo: a=h+.5+r*.9; sc(q,pop(t,a,.3)); q.location=p+V(0,0,.35*max(0,t-a))
        sc(a1,pop(t,W[68]+.02)); sc(a2,pop(t,W[70])*(1+.10*bump(t,W[71],.25))); look(V(.25*(t-T0)*.3,-8.6+.35*(t-T0),2.1)+shake(t,h+.1,.10)+shake(t,W[71],.07),V(0,0,2.55))
    return up,50
def H():
    world('#0A0A0A',.3); floor(mat('fl','#0B0B0B',.13,coat=.5)); backdrop('#4c600e','#0A0A0A',40,h=46,k=.75,mid='#1a2107'); cm=mat('c',CREAM,.35,emit=.4); a1=text('وعلى',V(.0,0,3.75),cm,width=1.5,depth=.2,bevel=.014); a2=text('فكرة',V(0,0,2.75),lime(.72),width=2.2,depth=.28,bevel=.02); who=text('أنا مين؟',V(0,0,1.15),cm,width=1.9,depth=.18,bevel=.012)
    ar=str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩'); n0=int(T0); num=[text(str(n0+i).translate(ar),V(.50,-.2,1.42),cm,height=.44,depth=.08,bevel=.008) for i in range(5)]; sec=text('ثانية',V(-.50,-.2,1.38),mat('mu','#A6A39A',.4,emit=.2),width=.72,depth=.06,bevel=.006); trk=box('trk',(0,-.2,.86),(2.9,.06,.10),mat('tk','#2D2D2D',.5),bev=.02); fil=bpy.data.objects.new('f',None); C.objects.link(fil); fb=box('fil',(0,0,0),(1,.09,.12),lime(.75)); fb.parent=fil; fb.location=(-.5,0,0)
    hv=[]
    for sd in (-1,1): r=.88; prof=[(r*math.sin(math.pi/2*i/40),-r*math.cos(math.pi/2*i/40)) for i in range(41)]+[(r-.05,0.0)]+[((r-.09)*math.sin(math.pi/2*(1-i/40)),-(r-.09)*math.cos(math.pi/2*(1-i/40))) for i in range(41)]; o=lathe('half',prof,lime(.55,.14)); hv.append((o,sd))
    bu=bulb(V(0,0,3.08),1.55); yl=text('يلا',V(.78,0,1.3),mat('yl',CREAM,.35,emit=.45),width=.98,depth=.2,bevel=.014); tg=group(list(tag('فكرة',V(-.62,-.02,1.3),1.62,-.045)),V(-.62,-.02,1.3)); bk=light('POINT',V(0,1.1,3.05),0,LIME,.4); bk.visible_glossy=False
    light('AREA',V(-4,-5,6),190,'#FFFFFF',1.2,(0,0,2.2)); light('AREA',V(3,-6,3),90,'#FFF1D6',3,(0,0,1.6)); op=W[83]-.22; out=END-.42
    def up(t):
        o=1-ez(t,W[78]-.05,W[78]+.22); sc(a1,pop(t,W[72]-.04)*o); sc(a2,pop(t,W[73])*(1+.08*bump(t,W[73]+.1,.3))*o)
        for i,n in enumerate(num): sc(n,o*pop(t,W[74]-.1)*(int(t)==n0+i))
        sc(sec,o*pop(t,W[74]-.05)); sc(trk,o*pop(t,W[74]-.15)) ; f=t/END; fil.location=(1.45,-.23,.86); fil.scale=(max(2.9*f*o*cl(pop(t,W[74]-.15)),1e-4),max(o*cl(pop(t,W[74]-.15)),1e-4),max(o*cl(pop(t,W[74]-.15)),1e-4))
        sc(who,pop(t,W[80]-.03)*(1-ez(t,W[82]-.15,W[82]+.05))); g=ez(t,W[82]-.05,op); q=eout(t,op,op+.42); drop=7*ein(t,out,END); tr=.035*math.sin(70*t)*ez(t,W[82],op)*(t<op); s=.19+.81*g; a=ez(t,W[78],W[80]); c=mix(mix((1.25,-.3,3.95+.06*math.sin(5*t)),(0,0,2.45),a),(0,.6*q,3.0),g)
        for h,sd in hv: h.location=c+V(sd*.96*q+tr,0,-drop*1.15); h.rotation_euler=(0,-sd*(math.pi/2-.28*q),sd*.35*q); sc(h,s)
        sc(bu,pop(t,op+.10,.40)); bu.location=(0,0,3.08-drop); bu.rotation_euler=(math.pi/2,0,-.22+1.6*(1-eout(t,op+.1,op+.6))); sc(yl,pop(t,W[83])); yl.location=(.78,0,1.3-drop*.8); sc(tg,pop(t,W[84],.36)); tg.location=(-.62,-.02,1.3-drop*.9); bk.data.energy=160*q*(1-ein(t,out,END))
        z=ez(t,W[78],W[80]+.2)-ez(t,W[82],op); look(V(0,-8.2+2.4*z-.25*ez(t,op,END),1.9)+shake(t,op,.10)+shake(t,W[84],.05),V(0,0,2.35-.25*z))
    return up,50

up,mm=dict(A=A,B=B,C=Cc,D=D,E=E,F=F,G=G,H=H)[shot]()
camera((0,-8,2),(0,0,2),mm); S.camera.data.clip_start=.02; os.makedirs(outdir,exist_ok=True)
import contextlib,io
frames=[round(t*fps) for t in only] if only else [f for f in range(math.ceil(T0*fps-1e-6),math.ceil(T1*fps-1e-6))]
S.render.use_persistent_data=True; t0=time.time()
for f in frames:
    p=f'{outdir}/{f:05d}.png'
    if os.path.exists(p) and not only: continue
    up(f/fps); render(p,width,spp)
print(f'SHOT {shot} {len(frames)} frames {time.time()-t0:.0f}s')
