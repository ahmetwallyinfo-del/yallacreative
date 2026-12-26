"""Yalla Fekra 3D kit: brand materials, Arabic 3D text, logo, props, lights and render setup."""
import bpy, math, random, re, sys, time, os
import uharfbuzz as hb, pathops, shapely
from shapely.geometry import LineString, Point
from shapely.ops import unary_union, polygonize
from fontTools.svgLib.path import parse_path
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__))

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
        buf=hb.Buffer(); buf.add_str(word); buf.guess_segment_properties()
        if word.isdigit(): buf.direction='ltr'       # numbers read left-to-right inside Arabic
        hb.shape(font,buf)
        for i,q in zip(buf.glyph_infos,buf.glyph_positions):
            g=pathops.Path(); font.draw_glyph_with_pen(i.codepoint,g.getPen())
            p.addPath(g.transform(1,0,0,1,x+q.x_offset,q.y_offset)) if hasattr(p,'addPath') else g.transform(1,0,0,1,x+q.x_offset,q.y_offset).draw(p.getPen())
            x+=q.x_advance
        x+=260
    return p
def icon_path():
    d=re.findall(r'd="([^"]+)"',open(HERE+'/yf-icon.svg').read())[1]
    p=pathops.Path(); parse_path(d,p.getPen()); return p
def rrect_path(w,h,r):
    k=.5523*r; a,b=w/2,h/2; p=pathops.Path(); n=p.getPen(); n.moveTo((-a+r,-b)); n.lineTo((a-r,-b))
    n.curveTo((a-r+k,-b),(a,-b+r-k),(a,-b+r)); n.lineTo((a,b-r)); n.curveTo((a,b-r+k),(a-r+k,b),(a-r,b)); n.lineTo((-a+r,b))
    n.curveTo((-a+r-k,b),(-a,b-r+k),(-a,b-r)); n.lineTo((-a,-b+r)); n.curveTo((-a,-b+r-k),(-a+r-k,-b),(-a+r,-b)); n.closePath(); return p
def fill(rings,rule):
    "Exact region of possibly self-overlapping outlines: split into faces, keep the ones inside by winding rule."
    def wind(x,y):
        n=0
        for q in rings:
            for (ax,ay),(bx,by) in zip(q,q[1:]+q[:1]):
                if (ay>y)!=(by>y) and x<ax+(y-ay)*(bx-ax)/(by-ay): n+=1 if by>ay else -1
        return n
    keep=[]
    for f in polygonize(unary_union([LineString(q+q[:1]) for q in rings])):
        c=f.representative_point(); w=wind(c.x,c.y)
        if (w%2 if rule=='evenodd' else w): keep.append(f)
    return unary_union(keep)
def solid(name,path,height=None,width=None,depth=.12,bevel=.02,m=None,flip=False,rule='nonzero'):
    x0,y0,x1,y1=path.bounds; s=height/(y1-y0) if height else width/(x1-x0); cx,cy=(x0+x1)/2,(y0+y1)/2; fy=-1 if flip else 1
    T=lambda p:Vector(((p[0]-cx)*s,(p[1]-cy)*s*fy,0))
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=depth/2; cu.bevel_depth=bevel; cu.bevel_resolution=4; cu.offset=0
    rings=[]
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
        if len(P)>2: rings.append([tuple(p) for p in P])
    # close hairline slits, then inset by the bevel so the final silhouette keeps the font's true weight
    g=fill(rings,rule)
    u=(max(x1-x0,y1-y0))*.0011; g=g.buffer(u).buffer(-2*u).buffer(u).buffer(-min(bevel/s,12*u) if bevel else 0,join_style='mitre').simplify(u*.25)
    for poly in getattr(g,'geoms',[g]):
        for ring in (poly.exterior,*poly.interiors):
            Q=list(ring.coords)[:-1]
            if len(Q)<3: continue
            sp=cu.splines.new('POLY'); sp.points.add(len(Q)-1); sp.use_cyclic_u=True
            for d,p in zip(sp.points,Q): d.co=(*T(p),1)
    o=link(name,cu); 
    if m: cu.materials.append(m)
    o.rotation_euler=(math.pi/2,0,0); return o
def text(s,loc,m,rot=(0,0,0),**k):
    o=solid(s,text_path(s),m=m,**k); o.location=loc; o.rotation_euler=(math.pi/2+rot[0],rot[1],rot[2]); return o
def bulb(loc,h,glow=0,rot=(0,0,0)):
    m=lime(.78); o=solid('bulb',icon_path(),height=h,depth=h*.13,bevel=h*.009,m=m,flip=True,rule='evenodd')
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

def render(out,w=720,spp=32):
    S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=spp; S.cycles.use_denoising=True; S.cycles.denoiser='OPENIMAGEDENOISE'
    S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.03; S.cycles.max_bounces=6; S.cycles.sample_clamp_indirect=6; S.cycles.caustics_reflective=S.cycles.caustics_refractive=False
    S.render.resolution_x=w; S.render.resolution_y=w*16//9; S.view_settings.view_transform='Standard'; S.render.filepath=out; S.render.image_settings.file_format='PNG'
    t=time.time(); bpy.ops.render.render(write_still=True); print(f'FRAME {out} {w}px {spp}spp {time.time()-t:.1f}s')
