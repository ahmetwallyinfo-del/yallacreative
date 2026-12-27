// Cover images for the reel, built from the same world, letters and bulb.   NODE_MODULES_DIR=… node thumb.cjs <out> <width> <samples> [a,b]
import {T,C,V,RAD,World,G,textGeo,rbox,clamp,rnd} from './engine.js';import {build} from './film.js';
export async function thumbs(R){
const F=await build(R);Object.assign(G,await (await fetch('data/glyphs_thumb.json')).json());const {LIME,INK,CREAM,DAY,DARK,person,floorOf,pillars,dust,markG,HOLE,HR,w}=F.ctx,env=F.W[0].scene.environment;
const BLK='#040503',txt=(W,s,o)=>{const g=G[s],k=o.w/g.w,m=new T.Mesh(textGeo(s,{depth:o.d??.3,bevel:o.b??.05}),W.mat({color:o.c||CREAM,rough:o.c===BLK?.55:.32,coat:o.c===BLK?.12:.45,vc:1,emit:o.e??.12}));m.castShadow=m.receiveShadow=true;m.scale.setScalar(k);m.position.set(...o.p);m.rotation.set((o.rx||0)*RAD,(o.yaw||0)*RAD,(o.rz||0)*RAD);(o.parent||W.scene).add(m);return m};
const plate=(W,s,o)=>{const g=G[s],k=o.w*(o.f||.8)/g.w,h=o.h||Math.max(g.h*k*1.45,o.w*.3),q=new T.Group(),b=new T.Mesh(rbox(o.w,h,o.t||.3,h*.22),W.mat({color:o.bg||LIME,rough:o.ro??.35,emit:o.be??.3,coat:o.co??.4}));b.castShadow=b.receiveShadow=true;q.add(b);txt(W,s,{w:o.w*(o.f||.8),d:.12,b:.02,c:o.c||INK,e:0,p:[0,0,(o.t||.3)/2+.03],parent:q});q.position.set(...o.p);q.rotation.set((o.rx||0)*RAD,(o.yaw||0)*RAD,(o.rz||0)*RAD);W.add(q);return q};
const bulb=(W,p,s,{yaw=0,rz=0,ink=0,glow=1}={})=>{const g=new T.Group(),m=new T.Mesh(markG,W.mat(ink?{color:'#12150b',rough:.2,coat:1}:{color:'#9fd000',rough:.18,coat:1,emit:.5,ec:LIME}));m.castShadow=true;g.add(m);const b=new T.Mesh(new T.SphereGeometry(HR*.98,40,28),new T.MeshPhysicalMaterial({color:'#f4ffd0',emissive:'#e9ff9a',emissiveIntensity:2.4*glow,roughness:.08,transparent:true,opacity:.75}));W.patch(b.material,{});b.position.y=HOLE;b.scale.z=.55;g.add(b);g.position.set(...p);g.scale.setScalar(s);g.rotation.set(0,yaw*RAD,rz*RAD);W.add(g);W.on(()=>{W.pt.position.set(p[0],p[1]+HOLE*s,p[2]+s*.5);W.pt.intensity=5*glow*Math.min(3,s*s)});return g};
const still=(W,p,look,fov,o={})=>{const c=new T.PerspectiveCamera();c.position.set(...p);c.up.set(Math.sin((o.roll||0)*RAD),Math.cos((o.roll||0)*RAD),0);c.lookAt(...look);const s={p:V(...p),q:c.quaternion.clone(),fov,focus:o.focus||V(...p).distanceTo(V(...look)),ap:o.ap??.03};return {t:o.t,cam:()=>s,stage:()=>({cur:{W,map:{o:o.O||V(),s:1}}}),post:()=>({bloom:o.bloom??.04,ca:.012,vg:o.vg??.25,fl:0})}};
const mk=(n,e)=>{const W=new World(n,e);W.scene.environment=env;return W};

// A · dark: the name has just hit the floor and cracked it
const A=mk('thumbA',{...DARK,gk:.34,hor:'#141c09'});{const f=A.mesh(new T.PlaneGeometry(160,160),{color:'#050607',rough:.34,mir:1,spec:.10},[0,0,0],[-Math.PI/2,0,0]);f.castShadow=false;f.material.envMapIntensity=.12;A.u.uMir.value=.62;A.mirror=new T.Group();A.scene.add(A.mirror);A.mirror.add(f);
  pillars(A,'#0d1008',30,-22,-80,9,3);dust(A,'#c6ff00',70,[11,13,16],[0,6,-3],.03,1.6);
  txt(A,'ماتبدأش',{p:[0,5.05,-.3],w:5.2,c:CREAM,e:.22,rz:2});
  txt(A,'باسمك!',{p:[-.05,2.75,.3],w:5.15,c:LIME,e:.55,d:.5,b:.07,rz:-3});
  bulb(A,[.95,7.75,-.6],2.3,{yaw:-16,rz:-10});for(const [q,o] of [[2.6,.9],[4.1,.35]]){const g=A.mesh(new T.TorusGeometry(q,.035,12,120),{color:LIME,emit:1.5,add:1,op:o},[0,.04,.6],[-Math.PI/2,0,0]);g.castShadow=false};
  for(let i=0;i<46;i++){const a=rnd(i)*6.283,r=1.6+rnd(i*3)*3.4,h=rnd(i*5)**2*1.35,s=.08+rnd(i*7)*.26;const m=A.mesh(rbox(1,.7,.5,.08,2),{color:['#1a1d12',LIME,CREAM][i%3],rough:.4,emit:i%3===1?.4:.05},[Math.cos(a)*r,h+s*.4,Math.sin(a)*r*.7+.6],[rnd(i+1)*6,rnd(i+2)*6,rnd(i+3)*6]);m.scale.setScalar(s)}}

// B · lime: the man nobody asked about
const B=mk('thumbB',{...DAY,top:'#9be000',hor:'#cfff2e',glow:'#f4ffb0',gk:.35,gdir:[0,.3,-1],dens:.012,dome:'#e6ff9a',hemi:'#f0ffc4',gnd:'#9ad800'});{floorOf(B,{color:'#b9f200',rough:.7});
  txt(B,'أسوأ بداية',{p:[0,7.02,-.1],w:5.05,c:BLK,e:0,d:.34,b:.05,rz:2});
  plate(B,'لأي فيديو',{p:[0,5.47,.1],w:3.95,h:1.35,f:.78,bg:BLK,ro:.55,co:.15,be:0,c:LIME,rz:-3,t:.36});
  const m=person(B,{body:'#6f6d63',tie:1,s:2.62,arm:[[.735,.27,.62],[-.735,.27,.62]]});m.position.set(0,0,-.3);B.add(m);const pr=new T.SplineCurve([[.001,0],[.33,0],[.39,.04],[.41,.12],[.385,.5],[.32,.86],[.21,1.03],[.09,1.1],[.001,1.11]].map(q=>new T.Vector2(...q))).getPoints(90);m.children[0].geometry=new T.LatheGeometry(pr,120);const hd=new T.SphereGeometry(.29,96,64);hd.translate(0,1.36,0);m.children[1].geometry=hd;m.hands.forEach(h=>{h.geometry=new T.SphereGeometry(.105,48,32)});
  plate(B,'أنا أحمد',{p:[0,1.52,1.25],w:3.75,h:1.45,f:.74,bg:CREAM,be:.05,c:INK,rz:3,rx:-6,t:.3});
  bulb(B,[1.95,3.85,.4],1.35,{yaw:-24,rz:-14,ink:1,glow:.8})}
return {a:still(A,[0,3.2,15.0],[0,4.7,0],41,{ap:.05,bloom:.05,vg:.3}),b:still(B,[0,3.7,14.5],[0,4.22,0],39.3,{ap:.05,bloom:.03,vg:.15})}}
