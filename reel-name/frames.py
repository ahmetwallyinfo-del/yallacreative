"""Style frames for the "don't start with your name" reel. Usage: python frames.py <1..5> <out.png> [width] [samples]"""
from props import *
which=int(sys.argv[1])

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
    w=wallet()
    w.location=(-.28,-3.6,.02); w.rotation_euler=(.10,-.05,.42); w.scale=(.98,)*3
    text('محفظتك',V(0,1.9,4.05),lime(.7),width=2.5,depth=.24,bevel=.018); text('وقعت',V(0,1.9,3.12),mat('c',CREAM,.3,coat=.4,emit=.1),width=1.55,depth=.24,bevel=.018)
    light('SPOT',V(-1.2,-5.2,5.5),3600,'#F6FFD8',.15,(-.25,-3.6,0),math.radians(24)); light('SPOT',V(-3,-4,6),2600,'#FFF1D6',.5,(.5,1.6,1),math.radians(40)); light('AREA',V(3,4,4),260,LIME,2,(.5,1.6,1)).visible_glossy=False; light('AREA',V(-2,-3,6),160,'#FFFFFF',3,(0,2,3.7))
    ball(V(-1.12,-2.0,1.05),.14); camera((-.1,-8.3,1.25),(0,0,1.95),43,(-.2,-3.2,.2),3.4)
elif which==4:    # "إنت بتغسل سنانك غلط" - full lime world
    world('#FFFFFF',.42); F=mat('fl','#A9DB00',.5); floor(F); backdrop('#C6FF00','#B4EA00',30,h=50,k=.92)
    o=tooth(); o.location=(-.12,0,.1); o.rotation_euler=(0,-.06,.25)
    e=brush()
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
print('FRAME',which,round(render(sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 720,int(sys.argv[4]) if len(sys.argv)>4 else 32),1),'s')
