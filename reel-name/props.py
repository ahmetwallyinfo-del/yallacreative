"""Characters, street, wallet, tooth and brush for the "your name" reel."""
import sys, os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','kit'))
from kit import *
R=random.Random(5)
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
def group(objs,pivot):
    e=bpy.data.objects.new('g',None); C.objects.link(e); e.location=pivot; bpy.context.view_layer.update()
    for o in objs: m=o.matrix_world.copy(); o.parent=e; o.matrix_parent_inverse=e.matrix_world.inverted(); o.matrix_world=m
    return e
def bubble(lines,loc,w,face,ink,tail=-.25,rot=0):
    T=[(text_path(t,wt),k) for t,k,wt in lines]; H=0; items=[]
    for p,k in T:
        x0,y0,x1,y1=p.bounds; hh=w*k*(y1-y0)/(x1-x0); items.append((p,w*k,hh)); H+=hh
    gap=.075*w; H+=gap*(len(T)+1)+.03*w
    b=rrect_path(w*1000,H*1000,150*w); q=pathops.Path(); n=q.getPen(); tx=tail*w*1000; n.moveTo((tx-130,-H*500+40)); n.lineTo((tx+170,-H*500+40)); n.lineTo((tx-60,-H*500-330)); n.closePath()
    b=pathops.op(b,q,pathops.PathOp.UNION); x0,y0,x1,y1=b.bounds
    o=solid('bub',b,width=w,depth=.24,bevel=.035,m=face); o.location=loc; o.rotation_euler=(math.pi/2,rot,0); objs=[o]; z=(y1-y0)/2000-gap-.015*w
    for p,ww,hh in items:
        t=solid('bt',p,width=ww,depth=.05,bevel=.006,m=ink); t.location=loc+V(0,-.17,z-hh/2); t.rotation_euler=(math.pi/2,rot,0); objs.append(t); z-=hh+gap
    return group(objs,loc+V(tail*w-.06*w,0,-(y1-y0)/2000)),objs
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

def wallet():
    L=mat('lth','#7A3F1C',.38,coat=.25); L2=mat('lth2','#54290F',.45); w=bpy.data.objects.new('wal',None); C.objects.link(w)
    for o in (box('a',(0,0,.03),(1.0,.72,.05),L,bev=.024),box('b',(0,.02,.15),(1.0,.70,.05),L,bev=.024),box('sp',(-.0,.35,.09),(1.0,.07,.17),L,bev=.03),box('in',(0,-.02,.09),(.95,.62,.06),L2),
              box('c1',(.12,-.12,.10),(.62,.62,.012),mat('cd',CREAM,.3),.06),box('c2',(-.14,-.17,.085),(.56,.62,.012),mat('cd2','#1c1c1c',.3),-.09),box('n',(.02,-.24,.115),(.8,.5,.008),mat('nt','#8FB08A',.6),.13)): o.parent=w
    return w
def tooth():
    mb=bpy.data.metaballs.new('tooth'); mb.resolution=.06; mb.render_resolution=.035; mb.threshold=.35; o=link('tooth',mb); mb.materials.append(mat('en','#FFFFFF',.12,coat=.8,emit=.05))
    def el(x,y,z,r): e=mb.elements.new(); e.co=(x,y,z); e.radius=r
    for x in (-.42,.42):
        for y in (-.32,.32): el(x,y,1.62,.62); el(x*1.02,y,1.25,.66)
        for i in range(9): t=i/8; el(x*(1.05+.12*t),0,.95-.85*t,.50-.26*t)
    el(0,0,1.3,.75);
    return o
def brush():
    e=bpy.data.objects.new('brush',None); C.objects.link(e); hm=mat('hm',INK,.2,coat=.7); bw=mat('bw','#FFFFFF',.6); bl=mat('bl','#9FD400',.5)
    P=[box('h',(1.75,0,0),(3.1,.17,.13),hm,bev=.06),box('hd',(-.12,0,0),(.86,.27,.11),hm,bev=.05)]
    for i in range(13):
        for j in range(4): c=lathe('br',[(0,-.30),(.024,-.29),(.026,0)],bl if i in(4,5,6,7,8) else bw,10); c.location=(-.48+i*.06,-.09+j*.06,-.05); c.rotation_euler=(R.uniform(-.1,.1),R.uniform(-.1,.1),0); P.append(c)
    for p in P: p.parent=e
    return e
