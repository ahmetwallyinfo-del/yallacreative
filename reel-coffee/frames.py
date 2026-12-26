"""Style frames for the "coffee cup" reel. Usage: python frames.py <1|2|3|4> <out.png> [width] [samples]"""
import bpy, math, random, re, sys, time, os
import uharfbuzz as hb, pathops
from fontTools.svgLib.path import parse_path
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__))
which=int(sys.argv[1]); out=sys.argv[2]
W=int(sys.argv[3]) if len(sys.argv)>3 else 720
SPP=int(sys.argv[4]) if len(sys.argv)>4 else 48

def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
LIME,INK,CREAM='#C6FF00','#0A0A0A','#F5F1E6'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module='cycles')
S=bpy.context.scene; C=bpy.context.collection
def link(name,data):
    o=bpy.data.objects.new(name,data); C.objects.link(o); return o
def mat(name,color,rough=.4,metal=0,emit=0,trans=0,coat=0,ior=1.45):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF'].inputs
    b['Base Color'].default_value=lin(color); b['Roughness'].default_value=rough; b['Metallic'].default_value=metal
    b['IOR'].default_value=ior; b['Transmission Weight'].default_value=trans; b['Coat Weight'].default_value=coat
    if emit: b['Emission Color'].default_value=lin(color); b['Emission Strength'].default_value=emit
    return m

def lime(k=.72,rough=.2):
    "Brand lime that survives strong lights: mostly emission over a dark base, so highlights don't clip to yellow."
    m=mat('lime','#5F7A00',rough,coat=.5); b=m.node_tree.nodes['Principled BSDF'].inputs
    b['Emission Color'].default_value=lin(LIME); b['Emission Strength'].default_value=k; return m
def inkmat():
    m=mat('ink','#050505',.5); m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.18; return m

# ---------- vector outlines -> bevelled 3D ----------
face=hb.Face(hb.Blob.from_file_path(HERE+'/Cairo-Arabic.ttf'))
def text_path(s,wght=820):
    font=hb.Font(face); font.set_variations({'wght':wght}); p=pathops.Path(); x=0
    for word in reversed(s.split(' ')):          # visual order, right-to-left words
        buf=hb.Buffer(); buf.add_str(word); buf.guess_segment_properties(); hb.shape(font,buf)
        for i,q in zip(buf.glyph_infos,buf.glyph_positions):
            g=pathops.Path(); font.draw_glyph_with_pen(i.codepoint,g.getPen())
            p.addPath(g.transform(1,0,0,1,x+q.x_offset,q.y_offset)) if hasattr(p,'addPath') else g.transform(1,0,0,1,x+q.x_offset,q.y_offset).draw(p.getPen())
            x+=q.x_advance
        x+=260
    p.simplify(fix_winding=True); return p
def icon_path():
    d=re.findall(r'd="([^"]+)"',open(HERE+'/yf-icon.svg').read())[1]
    p=pathops.Path(); parse_path(d,p.getPen()); return p
def rrect_path(w,h,r):
    k=.5523*r; a,b=w/2,h/2; p=pathops.Path(); n=p.getPen(); n.moveTo((-a+r,-b)); n.lineTo((a-r,-b))
    n.curveTo((a-r+k,-b),(a,-b+r-k),(a,-b+r)); n.lineTo((a,b-r)); n.curveTo((a,b-r+k),(a-r+k,b),(a-r,b)); n.lineTo((-a+r,b))
    n.curveTo((-a+r-k,b),(-a,b-r+k),(-a,b-r)); n.lineTo((-a,-b+r)); n.curveTo((-a,-b+r-k),(-a+r-k,-b),(-a+r,-b)); n.closePath(); return p
def solid(name,path,height=None,width=None,depth=.12,bevel=.02,m=None,flip=False):
    x0,y0,x1,y1=path.bounds; s=height/(y1-y0) if height else width/(x1-x0); cx,cy=(x0+x1)/2,(y0+y1)/2; fy=-1 if flip else 1
    T=lambda p:Vector(((p[0]-cx)*s,(p[1]-cy)*s*fy,0))
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=depth/2; cu.bevel_depth=bevel; cu.bevel_resolution=4; cu.offset=0
    lo=(max(x1-x0,y1-y0))*.0012
    for con in path.contours:                       # flatten, then drop near-duplicate points (they spike the bevel)
        P=[]; cur=None
        def bez(*c):
            for k in range(1,17):
                t=k/16; q=[Vector(p) for p in c]
                while len(q)>1: q=[u.lerp(v,t) for u,v in zip(q,q[1:])]
                P.append(tuple(q[0]))
        for op,pts in con.segments:
            if op in('moveTo','lineTo'): P.append(pts[0]); cur=pts[0]
            elif op=='curveTo': bez(cur,*pts); cur=pts[-1]
            elif op=='qCurveTo':
                q=list(pts)
                while len(q)>=2:
                    c0=q.pop(0); e=q[0] if len(q)==1 else ((c0[0]+q[0][0])/2,(c0[1]+q[0][1])/2); bez(cur,c0,e); cur=e
        Q=[]
        for p in P:
            if not Q or math.dist(p,Q[-1])>lo: Q.append(p)
        while len(Q)>2 and math.dist(Q[0],Q[-1])<=lo: Q.pop()
        if len(Q)<3: continue
        sp=cu.splines.new('POLY'); sp.points.add(len(Q)-1); sp.use_cyclic_u=True
        for d,p in zip(sp.points,Q): d.co=(*T(p),1)
    o=link(name,cu); 
    if m: cu.materials.append(m)
    o.rotation_euler=(math.pi/2,0,0); return o
def text(s,loc,m,rot=(0,0,0),**k):
    o=solid(s,text_path(s),m=m,**k); o.location=loc; o.rotation_euler=(math.pi/2+rot[0],rot[1],rot[2]); return o
def bulb(loc,h,glow=0,rot=(0,0,0)):
    m=lime(.78); o=solid('bulb',icon_path(),height=h,depth=h*.13,bevel=h*.009,m=m,flip=True)
    o.location=loc; o.rotation_euler=(math.pi/2+rot[0],rot[1],rot[2])
    if glow: light('POINT',loc+Vector((0,-h*.3,0)),40*h*h,LIME,.3*h).visible_glossy=False
    return o
def tag(s,loc,w,rot=-.045):
    "Brand signature: tilted lime tag with ink text (same as the site's headline)."
    t=text_path(s,800); x0,y0,x1,y1=t.bounds; r=(y1-y0)/(x1-x0); tw=w*.84; th=tw*r; h=max(th*1.5,w*.17)
    b=solid('tag',rrect_path(w,h,h*.22),width=w,depth=.04*w,bevel=.012*w,m=lime(.8,.4)); b.location=loc; b.rotation_euler=(math.pi/2,rot,0)
    i=solid('tagtxt',t,width=tw,depth=.012*w,bevel=.001*w,m=mat('tagink',INK,.5)); i.location=loc+Vector((0,-.038*w,0)); i.rotation_euler=(math.pi/2,rot,0)

# ---------- props ----------
def lathe(name,prof,m,seg=128):
    vs=[(r*math.cos(2*math.pi*j/seg),r*math.sin(2*math.pi*j/seg),z) for r,z in prof for j in range(seg)]
    fs=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(len(prof)-1) for j in range(seg)]
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); me.materials.append(m); me.shade_smooth(); return link(name,me)
def cup(loc,s=1,body=CREAM,coffee=True,gray=False):
    e=bpy.data.objects.new('cup',None); C.objects.link(e); m=mat('ceramic',body,.16,coat=.5)
    outer=[(0,.02),(.30,.02),(.32,.0),(.35,.0),(.36,.05)]+[(.36+.30*math.sin(t*math.pi/2),.05+.85*(1-math.cos(t*math.pi/2))**.8) for t in [i/24 for i in range(1,25)]]
    inner=[(.665,.915),(.65,.925),(.635,.915)]+[(.30*math.sin(t*math.pi/2)+.325,.09+.81*(1-math.cos(t*math.pi/2))**.8) for t in [1-i/24 for i in range(1,24)]]+[(.3,.08),(0,.08)]
    parts=[lathe('body',outer+inner,m)]
    parts.append(lathe('saucer',[(0,-.02),(.4,-.02),(.55,.0),(1.02,.13),(1.05,.15),(1.02,.165),(.55,.035),(.42,.02),(0,.02)],m))
    if coffee:
        cm=mat('coffee','#2A1206' if not gray else '#3a3a3a',.08,coat=1); parts.append(lathe('coffee',[(0,.78),(.59,.78),(.625,.785)],cm))
        parts.append(lathe('crema',[(.53,.782),(.6,.786),(.625,.79)],mat('crema','#9A5B26' if not gray else '#777777',.35)))
    cu=bpy.data.curves.new('handle','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.055; cu.bevel_resolution=8; sp=cu.splines.new('BEZIER'); sp.bezier_points.add(2)
    for p,(x,z,hx,hz) in zip(sp.bezier_points,[(.60,.76,.18,.06),(.98,.58,0,-.16),(.50,.27,-.2,-.03)]):
        p.co=(x,0,z); p.handle_right=(x+hx,0,z+hz); p.handle_left=(x-hx,0,z-hz)
    cu.materials.append(m); parts.append(link('handle',cu))
    for p in parts: p.parent=e
    e.location=loc; e.scale=(s,s,s); return e
def box(name,loc,dim,m,rot=0,bev=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=(0,0,rot)); o=bpy.context.object; o.name=name; o.scale=dim; o.data.materials.append(m)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=4; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); bpy.ops.object.shade_smooth()
    return o
def light(kind,loc,power,color='#FFFFFF',size=1,target=None,spot=None):
    l=bpy.data.lights.new('l',kind); l.energy=power; l.color=lin(color)[:3]
    if kind=='AREA': l.size=size
    else: l.shadow_soft_size=size
    if spot: l.spot_size=spot; l.spot_blend=.6
    o=link('l',l); o.location=loc
    if target is not None: o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def world(color,k=1):
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=lin(color); b.inputs[1].default_value=k
def backdrop(bottom,top,y,h=60,k=1,mid=None):
    "Emissive vertical gradient far behind the scene."
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,y,h/2-2),rotation=(math.pi/2,0,0)); o=bpy.context.object; o.scale=(h*3,h,1)
    m=bpy.data.materials.new('bd'); m.use_nodes=True; n=m.node_tree; n.nodes.clear()
    tc=n.nodes.new('ShaderNodeTexCoord'); sx=n.nodes.new('ShaderNodeSeparateXYZ'); r=n.nodes.new('ShaderNodeValToRGB'); e=n.nodes.new('ShaderNodeEmission'); u=n.nodes.new('ShaderNodeOutputMaterial')
    n.links.new(tc.outputs['UV'],sx.inputs[0]); n.links.new(sx.outputs['Y'],r.inputs[0]); n.links.new(r.outputs[0],e.inputs[0]); n.links.new(e.outputs[0],u.inputs[0]); e.inputs[1].default_value=k
    r.color_ramp.elements[0].color=lin(bottom); r.color_ramp.elements[1].color=lin(top); r.color_ramp.elements[1].position=.75
    if mid: x=r.color_ramp.elements.new(.3); x.color=lin(mid)
    o.data.materials.append(m)
def floor(m,z=0):
    bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,z)); bpy.context.object.data.materials.append(m)
def camera(loc,target,lens=35,focus=None,f=2.8):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=36; o=link('c',c); o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.camera=o
    if focus is not None: c.dof.use_dof=True; c.dof.focus_distance=(Vector(focus)-Vector(loc)).length; c.dof.aperture_fstop=f
V=lambda *a:Vector(a); random.seed(7)

def tower(x,y,w,d,h,rnd,wall='#121212'):
    box('b',(x,y,h/2),(w,d,h),TW)
    vs=[];fs=[];mi=[]; nx=max(2,int(w/.42)); nz=int(h/.55)
    def quad(a,b,c,dd,k): i=len(vs); vs.extend([a,b,c,dd]); fs.append((i,i+1,i+2,i+3)); mi.append(k)
    pick=lambda: 0 if (r:=rnd.random())<.62 else (1 if r<.95 else 2)
    for iz in range(nz):
        z=.35+iz*.55
        for ix in range(nx):
            a=x-w/2+(ix+.2)*w/nx; b=a+.6*w/nx; quad((a,y-d/2-.01,z),(b,y-d/2-.01,z),(b,y-d/2-.01,z+.32),(a,y-d/2-.01,z+.32),pick())
        sx=x-w/2-.01 if x>0 else x+w/2+.01; ny=max(2,int(d/.42))
        for iy in range(ny):
            a=y-d/2+(iy+.2)*d/ny; b=a+.6*d/ny; quad((sx,a,z),(sx,b,z),(sx,b,z+.32),(sx,a,z+.32),pick())
    me=bpy.data.meshes.new('win'); me.from_pydata(vs,[],fs); [me.materials.append(q) for q in WIN]; me.polygons.foreach_set('material_index',mi); link('win',me)

if which==1:      # "كوباية قهوة عادية" - calm cream world
    world(CREAM,.55); floor(mat('fl','#EFE9DA',.55)); backdrop('#F5F1E6','#DCD6C5',26,k=.95)
    for i,(x,y,h) in enumerate([(-4.6,9,5),(-3.1,12,7.5),(3.4,11,6.2),(4.9,9,4.2),(1.7,15,8.4),(-1.2,16,5.4)]):
        box('p',(x,y,h/2),(1.05,1.05,h),mat('p','#E7E0CE',.6),bev=.5)
    cup(V(0,0,.03),1.0); light('AREA',V(-5,-3,7),430,'#FFF4DC',1.2,(0,0,.4)); light('AREA',V(4,-5,4),90,'#FFFFFF',4,(0,0,.5))
    ink=inkmat()
    text('كوباية قهوة',V(0,.9,2.72),ink,width=2.75,depth=.16,bevel=.018); text('عادية',V(0,.9,1.88),mat('mut','#77736A',.4),width=1.15,depth=.12,bevel=.012)
    bulb(V(-1.02,-.3,1.42),.6,rot=(0,-.16,.25)); camera((0,-7.2,1.95),(0,0,1.42),50,(0,0,.6),2.4)
elif which==2:    # "يلا نكبّرها" - the cup becomes a landmark
    world('#0A0A0A',.25); floor(mat('fl','#0A0A0A',.16,coat=.4)); backdrop('#54680F','#0A0A0A',75,h=80,k=.8,mid='#1C2408')
    TW=mat('tw','#141414',.5); WIN=[mat('w0','#1C1C1C',.3),mat('w1','#FFC871',.5,emit=.95),mat('w2',LIME,.5,emit=1.1)]; R=random.Random(4)
    for y in range(1,60,4):
        for sd in (-1,1): tower(sd*(5.3+R.random()*1.2),y,2.6+R.random(),2.8,(9+R.random()*5) if y<9 else (3.2+R.random()*3.2 if y<34 else 6+R.random()*9),R)
    cup(V(-.3,23,.2),8.2); light('SPOT',V(-9,3,20),30000,'#FFF1D6',1,(0,23,5),math.radians(60)); light('AREA',V(9,30,13),9000,LIME,6,(0,23,5)).visible_glossy=False; light('AREA',V(0,2,3),500,'#FFF1D6',4,(0,23,5))
    text('يلا',V(0,5,7.55),lime(.72),width=1.6,depth=.26,bevel=.02); text('نكبّرها',V(0,5,5.6),mat('c',CREAM,.25,coat=.5,emit=.1),width=3.5,depth=.26,bevel=.018)
    tag('كمان كمان',V(0,-1,.72),1.45); bulb(V(1.3,1,3.3),.62,glow=.8,rot=(0,.16,-.25)); light('AREA',V(-3,-1,10),300,'#FFFFFF',3,(0,9,7.5))
    camera((0,-8,1.1),(0,10,4.55),30,(0,16,4),2.8)
elif which==3:    # "اسمك" slams down, time frozen
    world('#0A0A0A',.3); floor(mat('fl','#0C0C0C',.12,coat=.5)); backdrop('#3E4D0B','#0A0A0A',40,h=46,k=.7,mid='#161C07')
    cup(V(0,.6,.05),1.25); cof=mat('cf','#3B1A08',.05,coat=1); R=random.Random(11)
    mb=bpy.data.metaballs.new('splash'); mb.resolution=.05; mb.render_resolution=.028; o=link('splash',mb); mb.materials.append(cof)
    for k in range(26):       # crown splash
        a=2*math.pi*k/26; h=.55+.55*R.random(); n=9
        for j in range(n):
            t=j/(n-1); el=mb.elements.new(); r=.50+.42*t*t; el.co=(r*math.cos(a+.1*t),.6+r*math.sin(a+.1*t),1.0+h*t*(1.25-.3*t)); el.radius=.15*(1-t)+.05
        el=mb.elements.new(); r=1.0+.25*R.random(); el.co=(r*math.cos(a),.6+r*math.sin(a),1.15+h*1.05); el.radius=.07+.07*R.random()
    for k in range(70):
        a=R.random()*6.283; r=.9+1.5*R.random(); el=mb.elements.new(); el.co=(r*math.cos(a),1.0+r*abs(math.sin(a))*.9,1.1+2.6*R.random()); el.radius=.03+.06*R.random()
    lm=lime(.6,.16); text('اسمك',V(0,.25,2.75),lm,rot=(0,-.045,0),width=2.9,depth=.4,bevel=.03)
    light('AREA',V(-4,-4,6),520,'#FFF1D6',1.6,(0,0,1.6)); light('AREA',V(4,3,4),520,LIME,2.4,(0,.4,1.4)); light('AREA',V(3,-5,2),90,'#FFFFFF',3,(0,0,1.6))
    bulb(V(-.75,-.3,3.95),.62,glow=.8,rot=(0,-.16,.2)); camera((1.0,-7.4,1.25),(0,.2,2.0),47,(0,.25,2.6),3.2)
elif which==4:    # "تصوّر الأول وتفكّر بعدين" - grey world, dead bulb
    world('#B5B2A8',.7); floor(mat('fl','#8A8882',.5)); backdrop('#A6A39A','#6E6C66',26,k=.6)
    g=mat('g','#4A4946',.45); g2=mat('g2','#2B2B2A',.3,coat=.4)
    for (x,y,h,r) in [(-3.4,7,5,.12),(3.3,8,6.5,-.1),(-1.7,12,7,.05),(2.0,13,5,-.2)]: box('p',(x,y,h/2),(1.1,1.1,h),mat('p','#97958E',.7),rot=r,bev=.06).rotation_euler[1]=r
    box('cam',(0,0,1.25),(1.35,.62,.86),g2,rot=.35,bev=.09); box('top',(-.02,0,1.76),(.5,.42,.24),g2,rot=.35,bev=.05)
    e=lathe('lens',[(0,0),(.36,0),(.38,.03),(.38,.32),(.35,.36),(.31,.36),(.28,.2),(0,.17)],g); e.location=(.1,-.28,1.25); e.rotation_euler=(math.pi/2,0,.35)
    gl=lathe('glass',[(0,.24),(.15,.22),(.29,.17)],mat('gl','#111417',.03,coat=1)); gl.location=(.1,-.28,1.25); gl.rotation_euler=(math.pi/2,0,.35)
    for a in (0,2.09,4.19):
        cu=bpy.data.curves.new('leg','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.035; sp=cu.splines.new('POLY'); sp.points.add(1); sp.points[0].co=(0,0,.86,1); sp.points[1].co=(.75*math.cos(a+.5),.75*math.sin(a+.5),0,1); cu.materials.append(g); link('leg',cu)
    ink=inkmat(); text('تصوّر الأول',V(0,.6,3.75),ink,width=2.6,depth=.16,bevel=.016); text('وتفكّر بعدين',V(0,.6,2.92),ink,width=2.85,depth=.16,bevel=.016)
    b=solid('dead',icon_path(),height=.75,depth=.12,bevel=.02,m=mat('d','#5E5C57',.6),flip=True); b.location=(-.95,-1.0,.42); b.rotation_euler=(1.2,.5,.3)
    ym,km=lime(.6,.5),mat('k',INK,.4)
    for z,y,rr in ((4.72,-.6,.09),(.02,-2.2,-.07)):
        for i in range(-11,12):
            o=box('t',(i*.3*math.cos(rr),y,z+i*.3*math.sin(-rr)),(.3,.015,.3),ym if i%2 else km); o.rotation_euler=(0,rr,0); 
            for v in o.data.vertices: v.co.x+=.45*v.co.z
    light('AREA',V(-4,-4,7),700,'#FFFFFF',2,(0,0,1.3)); camera((0,-8.4,2.0),(0,0,2.28),50,(0,0,1.3),3.5)

S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=SPP; S.cycles.use_denoising=True; S.cycles.denoiser='OPENIMAGEDENOISE'
S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.03; S.cycles.max_bounces=6; S.cycles.sample_clamp_indirect=6; S.cycles.caustics_reflective=S.cycles.caustics_refractive=False
S.render.resolution_x=W; S.render.resolution_y=W*16//9; S.view_settings.view_transform='Standard'; S.render.filepath=out; S.render.image_settings.file_format='PNG'
t=time.time(); bpy.ops.render.render(write_still=True); print(f'FRAME {which} {W}px {SPP}spp {time.time()-t:.1f}s')
