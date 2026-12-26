"""Style frames for the "don't start with your name" reel. Usage: python frames.py <1..5> <out.png> [width] [samples]"""
import sys, os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','kit'))
from kit import *
which=int(sys.argv[1]); R=random.Random(5)
def ball(loc,r,k=.75):       # the anonymous guide: becomes the logo only in the last line
    o=lathe('ball',[(r*math.sin(math.pi*i/48),-r*math.cos(math.pi*i/48)) for i in range(49)],lime(k,.12)); o.location=loc; return o
def person(loc,yaw,body,skin,tie=False,s=1):
    e=bpy.data.objects.new('p',None); C.objects.link(e); m=mat('body',body,.4,coat=.2); h=mat('head',skin,.4,coat=.2); d=mat('d',INK,.25,coat=.6)
    P=[lathe('torso',[(0,0),(.30,0),(.36,.03),(.38,.10),(.36,.5),(.30,.85),(.20,1.02),(.08,1.08),(0,1.08)],m),lathe('head',[(.27*math.sin(math.pi*i/32),1.33-.27*math.cos(math.pi*i/32)) for i in range(33)],h)]
    for sx in (-1,1):
        o=lathe('eye',[(.034*math.sin(math.pi*i/12),-.05*math.cos(math.pi*i/12)) for i in range(13)],d); o.location=(sx*.095,-.25,1.37); P.append(o)
        cu=bpy.data.curves.new('arm','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.075; cu.bevel_resolution=6; cu.use_fill_caps=True; sp=cu.splines.new('BEZIER'); sp.bezier_points.add(1)
        pts=[(sx*.27,0,.86),(sx*.47,-.10,.42)] if not (tie and sx==1) else [(sx*.27,0,.86),(sx*.62,-.34,.98)]
        for q,c in zip(sp.bezier_points,pts): q.co=c; q.handle_left_type=q.handle_right_type='AUTO'
        cu.materials.append(m); P.append(link('arm',cu)); o=lathe('hand',[(.095*math.sin(math.pi*i/16),-.095*math.cos(math.pi*i/16)) for i in range(17)],h); o.location=pts[1]; P.append(o)
    if tie:
        p=pathops.Path(); n=p.getPen(); n.moveTo((-6,0)); n.lineTo((6,0)); n.lineTo((4,-8)); n.lineTo((10,-48)); n.lineTo((0,-60)); n.lineTo((-10,-48)); n.lineTo((-4,-8)); n.closePath()
        o=solid('tie',p,height=.5,depth=.03,bevel=.008,m=d); o.location=(0,-.35,.74); o.rotation_euler=(math.pi/2-.12,0,0); P.append(o)
    for o in P: o.parent=e
    e.location=loc; e.rotation_euler=(0,0,yaw); e.scale=(s,)*3; return e
def bubble(lines,loc,w,face,ink,tail=-.25,rot=0):
    T=[(text_path(t,wt),k) for t,k,wt in lines]; H=0; items=[]
    for p,k in T:
        x0,y0,x1,y1=p.bounds; hh=w*k*(y1-y0)/(x1-x0); items.append((p,w*k,hh)); H+=hh
    gap=.075*w; H+=gap*(len(T)+1)+.03*w
    b=rrect_path(w*1000,H*1000,150*w); q=pathops.Path(); n=q.getPen(); tx=tail*w*1000; n.moveTo((tx-130,-H*500+40)); n.lineTo((tx+170,-H*500+40)); n.lineTo((tx-60,-H*500-330)); n.closePath()
    b=pathops.op(b,q,pathops.PathOp.UNION); x0,y0,x1,y1=b.bounds
    o=solid('bub',b,width=w,depth=.24,bevel=.035,m=face); o.location=loc-V(0,0,.0); o.rotation_euler=(math.pi/2,rot,0); z=(y1-y0)/2000-gap-.015*w
    for p,ww,hh in items:
        t=solid('bt',p,width=ww,depth=.05,bevel=.006,m=ink); t.location=loc+V(0,-.17,z-hh/2); t.rotation_euler=(math.pi/2,rot,0); z-=hh+gap
def lamp(x,y,h,on):
    g=mat('pole','#1A1A1A',.35,metal=.4); lathe('pole',[(.12,0),(.12,.12),(.045,.2),(.035,h),(0,h)],g).location=(x,y,0); s=-1 if x>0 else 1
    box('arm',(x+s*.28,y,h),(.62,.05,.05),g); box('hd',(x+s*.55,y,h-.05),(.34,.18,.08),g,bev=.03); box('bulb',(x+s*.55,y,h-.10),(.28,.14,.03),mat('lb','#FFD9A0',.3,emit=on))
def street(night):
    wall=['#1B1B1A','#222220','#181817'] if night else ['#E9E2D0','#DDD5C1','#F0EADB']; F=mat('road','#101010' if night else '#CFC8B6',.22 if night else .6); floor(F)
    for sd in (-1,1): box('walk',(sd*4.2,14,.07),(3.4,60,.14),mat('wk','#1d1d1c' if night else '#E6DFCE',.6),bev=.02)
    for i in range(-4,5): box('zebra',(i*.62,1.1,.006),(.36,3.2,.012),mat('z','#8d8a80' if night else '#F8F5EC',.5))
    win=mat('wn','#FFC871' if night else '#8FA0A0',.2,emit=.9 if night else 0); off=mat('wo','#0c0c0c' if night else '#A9AFA6',.15); aw=[mat('a1',LIME if night else '#77736A',.5),mat('a2',CREAM,.5)]
    y=3.5
    for k in range(7):
        d=4.2
        for sd in (-1,1):
            h=5.5+R.random()*5; w=3; X=sd*(4.6+R.random()*.3); box('bl',(X,y+d/2,h/2),(w,d-.12,h),mat('wl',wall[R.randrange(3)],.75),bev=.04); fx=X-sd*(w/2+.015)
            for iz in range(int((h-2.4)/1.05)):
                for iy in range(3): box('w',(fx,y+.8+iy*1.3,2.6+iz*1.05),(.05,.62,.66),win if R.random()<.42 else off)
            box('shop',(fx,y+d/2,.95),(.05,d-1.0,1.35),win if R.random()<.6 else off)
            for j in range(8): o=box('aw',(fx-sd*.32,y+.75+j*(d-1.4)/7,1.86),(.75,(d-1.4)/7,.05),aw[j%2] if night else [mat('a3','#8B8779',.5),aw[1]][j%2]); o.rotation_euler=(0,sd*.42,0)
        y+=d
    for y in (2.6,9.5,17): lamp(-2.75,y,3.7,6 if night else 0); lamp(2.75,y+3,3.7,6 if night else 0)

if which==1:      # "أسوأ حاجة تبدأ بيها الفيديو... هي اسمك"
    world('#0A0A0A',.35); backdrop('#2c2b28','#0A0A0A',34,h=40,k=.8,mid='#191917'); g=mat('slab','#45433c',.42); box('under',(0,0,-.75),(60,60,.1),mat('u','#050505',.9))
    ns=22; rings=[0,.55,1.2,2.1,3.4,5.6,9,16,30]; ang=[[2*math.pi*(j+R.uniform(-.3,.3))/ns for j in range(ns)] for _ in rings]; rad=[[r*R.uniform(.88,1.12) if r<16 else r for _ in range(ns)] for r in rings]
    for i in range(len(rings)-1):
        for j in range(ns):
            q=[(rad[a][b%ns]*math.cos(ang[a][b%ns]),rad[a][b%ns]*math.sin(ang[a][b%ns])) for a,b in((i,j),(i,j+1),(i+1,j+1),(i+1,j))]
            if i==0: q=q[1:]
            cx=sum(p[0] for p in q)/len(q); cy=sum(p[1] for p in q)/len(q); n=len(q); k=max(0,1-math.hypot(cx,cy)/5.2); sh=.985-.02*k
            vs=[((p[0]-cx)*sh,(p[1]-cy)*sh,0) for p in q]+[((p[0]-cx)*sh,(p[1]-cy)*sh,-.4) for p in q]
            me=bpy.data.meshes.new('sh'); me.from_pydata(vs,[],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(a,a+n,(a+1)%n+n,(a+1)%n) for a in range(n)]); me.materials.append(g); o=link('sh',me)
            o.location=(cx,cy,-.32*k*k+R.uniform(0,.22)*k); t=.5*k*R.uniform(.3,1); o.rotation_euler=(cy/max(.2,math.hypot(cx,cy))*-t*.8,cx/max(.2,math.hypot(cx,cy))*t*.8,0)
    for _ in range(60):
        a=R.random()*6.28; r=.8+R.random()*2.4; s=.03+.10*R.random()**2; o=box('deb',(r*math.cos(a),r*math.sin(a)*.7,.15+R.random()*2.1),(s,s*R.uniform(.5,1.3),s),g); o.rotation_euler=(R.random()*6,R.random()*6,R.random()*6)
    text('اسمك',V(0,0,.98),mat('nm',CREAM,.28,coat=.4),rot=(0,.075,0),width=2.6,depth=.46,bevel=.028)
    text('أسوأ حاجة',V(0,1.6,3.85),mat('t1',CREAM,.4),width=2.7,depth=.14,bevel=.012); text('تبدأ بيها الفيديو',V(0,1.6,3.05),mat('t2','#A6A39A',.4),width=2.7,depth=.12,bevel=.01)
    ball(V(1.12,-.6,2.2),.17); light('AREA',V(-4,-4,6),800,'#FFF1D6',1.2,(0,0,.6)); light('AREA',V(4,4,3),330,LIME,2.5,(0,0,.8)).visible_glossy=False; light('AREA',V(2,-6,4),130,'#FFFFFF',3,(0,1,3))
    camera((-.35,-7.8,2.9),(0,0,1.95),48,(0,-.2,1),3.2)
elif which==2:    # "مساء الخير، أنا أحمد، وعندي خبرة 10 سنين" -> you walk away
    world('#F5F1E6',.6); backdrop('#F5F1E6','#DCD6C5',60,h=60,k=.95); street(False); person(V(-.85,.2,.02),.55,'#3a3936','#CDBFA3',True,1.05); person(V(1.18,-.7,.02),2.25,CREAM,'#D9B48C',s=1.05)
    bubble([('مساء الخير',.62,700),('أنا أحمد',.55,850),('وعندي خبرة ١٠ سنين',.86,700)],V(-.02,.1,3.32),3.0,mat('bf','#8B8779',.5),mat('bi',CREAM,.5),-.24,-.03)
    ball(V(.42,-.9,1.62),.13); light('AREA',V(-5,-5,9),950,'#FFF1D6',1.2,(0,0,1)); light('AREA',V(5,-6,5),160,'#FFFFFF',4,(0,0,1)); camera((.2,-8.3,1.75),(.1,0,2.12),46,(0,0,1.8),2.6)
elif which==3:    # "يا أستاذ... محفظتك وقعت"
    world('#0A0A0A',.4); backdrop('#46570c','#0A0A0A',60,h=60,k=.7,mid='#1a2107'); street(True); person(V(.55,1.6,.02),-.42,CREAM,'#D9B48C',s=1.12)
    L=mat('lth','#7A3F1C',.38,coat=.25); L2=mat('lth2','#54290F',.45); w=bpy.data.objects.new('wal',None); C.objects.link(w)
    for o in (box('a',(0,0,.03),(1.0,.72,.05),L,bev=.024),box('b',(0,.02,.15),(1.0,.70,.05),L,bev=.024),box('sp',(-.0,.35,.09),(1.0,.07,.17),L,bev=.03),box('in',(0,-.02,.09),(.95,.62,.06),L2),
              box('c1',(.12,-.12,.10),(.62,.62,.012),mat('cd',CREAM,.3),.06),box('c2',(-.14,-.17,.085),(.56,.62,.012),mat('cd2','#1c1c1c',.3),-.09),box('n',(.02,-.24,.115),(.8,.5,.008),mat('nt','#8FB08A',.6),.13)): o.parent=w
    w.location=(-.28,-3.6,.02); w.rotation_euler=(.10,-.05,.42); w.scale=(.98,)*3
    text('محفظتك',V(0,1.9,4.05),lime(.7),width=2.5,depth=.24,bevel=.018); text('وقعت',V(0,1.9,3.12),mat('c',CREAM,.3,coat=.4,emit=.1),width=1.55,depth=.24,bevel=.018)
    light('SPOT',V(-1.2,-5.2,5.5),3600,'#F6FFD8',.15,(-.25,-3.6,0),math.radians(24)); light('SPOT',V(-3,-4,6),2600,'#FFF1D6',.5,(.5,1.6,1),math.radians(40)); light('AREA',V(3,4,4),260,LIME,2,(.5,1.6,1)).visible_glossy=False; light('AREA',V(-2,-3,6),160,'#FFFFFF',3,(0,2,3.7))
    ball(V(-1.12,-2.0,1.05),.14); camera((-.1,-8.3,1.25),(0,0,1.95),43,(-.2,-3.2,.2),3.4)
elif which==4:    # "إنت بتغسل سنانك غلط" - full lime world
    world('#FFFFFF',.42); F=mat('fl','#A9DB00',.5); floor(F); backdrop('#C6FF00','#B4EA00',30,h=50,k=.92)
    mb=bpy.data.metaballs.new('tooth'); mb.resolution=.06; mb.render_resolution=.035; mb.threshold=.35; o=link('tooth',mb); mb.materials.append(mat('en','#FFFFFF',.12,coat=.8,emit=.05))
    def el(x,y,z,r): e=mb.elements.new(); e.co=(x,y,z); e.radius=r
    for x in (-.42,.42):
        for y in (-.32,.32): el(x,y,1.62,.62); el(x*1.02,y,1.25,.66)
        for i in range(9): t=i/8; el(x*(1.05+.12*t),0,.95-.85*t,.50-.26*t)
    el(0,0,1.3,.75); o.location=(-.12,0,.1); o.rotation_euler=(0,-.06,.25)
    e=bpy.data.objects.new('brush',None); C.objects.link(e); hm=mat('hm',INK,.2,coat=.7); bw=mat('bw','#FFFFFF',.6); bl=mat('bl','#9FD400',.5)
    P=[box('h',(1.75,0,0),(3.1,.17,.13),hm,bev=.06),box('hd',(-.12,0,0),(.86,.27,.11),hm,bev=.05)]
    for i in range(13):
        for j in range(4): c=lathe('br',[(0,-.30),(.024,-.29),(.026,0)],bl if i in(4,5,6,7,8) else bw,10); c.location=(-.48+i*.06,-.09+j*.06,-.05); c.rotation_euler=(R.uniform(-.1,.1),R.uniform(-.1,.1),0); P.append(c)
    for p in P: p.parent=e
    e.location=(-.05,-.35,2.42); e.rotation_euler=(.25,-.42,-.12)
    for _ in range(26): r=.04+.10*R.random(); a=R.uniform(-1.3,1.1); q=lathe('bb',[(r*math.sin(math.pi*i/20),-r*math.cos(math.pi*i/20)) for i in range(21)],mat('bub','#FFFFFF',.08,coat=1),32); q.location=(a,R.uniform(-.9,-.1),2.02+R.uniform(-.25,.55)*(1-abs(a)*.5))
    ink=inkmat(); text('إنت بتغسل',V(0,1.2,4.62),ink,width=2.6,depth=.2,bevel=.014); text('سنانك غلط',V(0,1.2,3.72),ink,width=2.8,depth=.2,bevel=.014)
    light('AREA',V(-5,-3.5,6),430,'#FFFAFF',1.6,(0,0,1.3)); light('AREA',V(4,-4,3),110,'#FFFFFF',3,(0,0,1.4)); camera((0,-8.6,2.1),(0,0,2.55),50,(0,-.4,1.8),4)
elif which==5:    # "إحنا يلا فكرة" - the ball opens and turns out to be the logo
    world('#0A0A0A',.3); floor(mat('fl','#0B0B0B',.13,coat=.5)); backdrop('#4c600e','#0A0A0A',40,h=46,k=.75,mid='#1a2107')
    for sd in (-1,1):
        r=.88; prof=[(r*math.sin(math.pi/2*i/40),-r*math.cos(math.pi/2*i/40)) for i in range(41)]+[(r-.05,0.0)]+[((r-.09)*math.sin(math.pi/2*(1-i/40)),-(r-.09)*math.cos(math.pi/2*(1-i/40))) for i in range(41)]
        h=lathe('half',prof,lime(.42,.16)); h.location=(sd*.96,.6,3.0); h.rotation_euler=(0,sd*-(math.pi/2-.28) ,sd*.35)
    bulb(V(0,0,3.08),1.55,rot=(0,0,-.22)); light('POINT',V(0,1.1,3.05),160,LIME,.4).visible_glossy=False; Z=1.3
    t=text('يلا',V(.78,0,Z),mat('yl',CREAM,.35,emit=.45),width=.98,depth=.2,bevel=.014); tag('فكرة',V(-.62,-.02,Z),1.62,-.045)
    light('AREA',V(-4,-5,6),190,'#FFFFFF',1.2,(0,0,2.2)); light('AREA',V(3,-6,3),90,'#FFF1D6',3,(0,0,1.6)); camera((0,-8.2,1.75),(0,0,2.2),50,(0,-.1,2.4),4)
render(sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 720,int(sys.argv[4]) if len(sys.argv)>4 else 32)
