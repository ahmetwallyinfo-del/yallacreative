// Cover images for the reel, built from the same world, letters and bulb.   NODE_MODULES_DIR=… node thumb.cjs <out> <width> <samples> [a,b]
import {T,C,V,RAD,World,G,textGeo,rbox,clamp,rnd} from '../reel-oneshot/engine.js';import {build} from './film.js';
export async function thumbs(R){
const F=await build(R);Object.assign(G,await (await fetch('data/glyphs_thumb.json')).json());const {LIME,INK,CREAM,DAY,DARK,person,floorOf,pillars,dust,markG,HOLE,HR,w}=F.ctx,{drum,boxModel}=F.S.lib,env=F.W[0].scene.environment;
const BLK='#040503',txt=(W,s,o)=>{const g=G[s],k=o.w/g.w,m=new T.Mesh(textGeo(s,{depth:o.d??.3,bevel:o.b??.05}),W.mat({color:o.c||CREAM,rough:o.c===BLK?.55:.32,coat:o.c===BLK?.12:.45,vc:1,emit:o.e??.12}));m.castShadow=m.receiveShadow=true;m.scale.setScalar(k);m.position.set(...o.p);m.rotation.set((o.rx||0)*RAD,(o.yaw||0)*RAD,(o.rz||0)*RAD);(o.parent||W.scene).add(m);return m};
const plate=(W,s,o)=>{const g=G[s],k=o.w*(o.f||.8)/g.w,h=o.h||Math.max(g.h*k*1.45,o.w*.3),q=new T.Group(),b=new T.Mesh(rbox(o.w,h,o.t||.3,h*.22),W.mat({color:o.bg||LIME,rough:o.ro??.35,emit:o.be??.3,coat:o.co??.4}));b.castShadow=b.receiveShadow=true;q.add(b);txt(W,s,{w:o.w*(o.f||.8),d:.12,b:.02,c:o.c||INK,e:0,p:[0,0,(o.t||.3)/2+.03],parent:q});q.position.set(...o.p);q.rotation.set((o.rx||0)*RAD,(o.yaw||0)*RAD,(o.rz||0)*RAD);W.add(q);return q};
const bulb=(W,p,s,{yaw=0,rz=0,ink=0,glow=1}={})=>{const g=new T.Group(),m=new T.Mesh(markG,W.mat(ink?{color:'#12150b',rough:.2,coat:1}:{color:'#9fd000',rough:.18,coat:1,emit:.5,ec:LIME}));m.castShadow=true;g.add(m);const b=new T.Mesh(new T.SphereGeometry(HR*.98,40,28),new T.MeshPhysicalMaterial({color:'#f4ffd0',emissive:'#e9ff9a',emissiveIntensity:2.4*glow,roughness:.08,transparent:true,opacity:.75}));W.patch(b.material,{});b.position.y=HOLE;b.scale.z=.55;g.add(b);g.position.set(...p);g.scale.setScalar(s);g.rotation.set(0,yaw*RAD,rz*RAD);W.add(g);W.on(()=>{W.pt.position.set(p[0],p[1]+HOLE*s,p[2]+s*.5);W.pt.intensity=5*glow*Math.min(3,s*s)});return g};
const still=(W,p,look,fov,o={})=>{const c=new T.PerspectiveCamera();c.position.set(...p);c.up.set(Math.sin((o.roll||0)*RAD),Math.cos((o.roll||0)*RAD),0);c.lookAt(...look);const s={p:V(...p),q:c.quaternion.clone(),fov,focus:o.focus||V(...p).distanceTo(V(...look)),ap:o.ap??.03};return {t:o.t,cam:()=>s,stage:()=>({cur:{W,map:{o:o.O||V(),s:1}}}),post:()=>({bloom:o.bloom??.04,ca:.012,vg:o.vg??.25,fl:0})}};
const mk=(n,e)=>{const W=new World(n,e);W.scene.environment=env;return W};

// A · dark: the open box, the secret inside it, and the question
const A=mk('thumbA',{...DARK,gk:.40,hor:'#18230a'});{const f=A.mesh(new T.PlaneGeometry(160,160),{color:'#050607',rough:.34,mir:1,spec:.10},[0,0,0],[-Math.PI/2,0,0]);f.castShadow=false;f.material.envMapIntensity=.12;A.u.uMir.value=.62;A.mirror=new T.Group();A.scene.add(A.mirror);A.mirror.add(f);
  pillars(A,'#0d1008',30,-22,-80,9,3);dust(A,'#c6ff00',80,[11,12,14],[0,5,-3],.03,1.6);
  txt(A,'قول سِرّ',{p:[0,7.42,-.4],w:4.6,c:CREAM,e:.22,rz:2});txt(A,'شغلتك',{p:[0,5.68,0],w:5.0,c:LIME,e:.55,d:.45,b:.07,rz:-2});
  const b=boxModel(A,1.22);b.open(.93,1);A.add(b);const d=drum(A,1);d.stage(3);d.position.set(.2,3.0,1.0);d.scale.setScalar(1.34);d.rotation.set(.12,.5,-.42);A.add(d);A.spot=new T.PointLight('#ffd9a0',38,9,2);A.spot.position.set(-2.2,4.6,4.2);A.scene.add(A.spot);
  plate(A,'وببلاش!',{p:[-.8,1.14,2.2],w:3.1,h:1.35,f:.78,rz:-6,t:.3});bulb(A,[2.0,3.5,1.1],1.3,{yaw:-22,rz:-12});
  for(let i=0;i<40;i++){const a=rnd(i)*6.283,r=1.3+rnd(i*3)*2.0,s=.05+rnd(i*7)*.12,m=A.mesh(rbox(1,.7,.4,.08,2),{color:[LIME,CREAM,'#ffb02e'][i%3],rough:.4,emit:i%3?.15:.5},[Math.cos(a)*r,1.9+rnd(i*5)*3.2,Math.sin(a)*r*.6],[rnd(i+1)*6,rnd(i+2)*6,rnd(i+3)*6]);m.scale.setScalar(s)}}
// B · lime: show them the secret, they will still order
const B=mk('thumbB',{...DAY,top:'#9be000',hor:'#cfff2e',glow:'#f4ffb0',gk:.35,gdir:[0,.3,-1],dens:.003,dome:'#e6ff9a',hemi:'#f0ffc4',gnd:'#9ad800'});{floorOf(B,{color:'#b9f200',rough:.7});
  txt(B,'ورّيهم السِّر',{p:[0,7.5,-.1],w:5.3,c:BLK,e:0,d:.34,b:.05,rz:2});
  const d=drum(B,1);d.stage(3);d.position.set(-.1,4.35,0);d.scale.setScalar(2.3);d.rotation.set(.12,.9,-.42);B.add(d);
  plate(B,'وهيطلبوا',{p:[.5,2.3,2.0],w:3.6,h:1.3,f:.76,bg:BLK,ro:.55,co:.15,be:0,c:LIME,rz:3,t:.36});plate(B,'برضه!',{p:[-.9,1.36,2.5],w:2.6,h:1.2,f:.72,bg:CREAM,be:.05,c:INK,rz:-4,t:.3});
  bulb(B,[2.1,5.45,.6],1.25,{yaw:-24,rz:-14,ink:1,glow:.8});
  for(let i=0;i<46;i++){const a=rnd(i)*6.283,r=1.9+rnd(i*3)*1.7;if(Math.sin(a)*r>2.3)continue;const s=.05+rnd(i*7)*.13,m=B.mesh(new T.IcosahedronGeometry(1,1),{color:['#d9812a','#f0a93c','#8a3f0c'][i%3],rough:.6},[Math.cos(a)*r,4.2+Math.sin(a)*r*.95,(rnd(i*11)-.4)*2.2],[rnd(i+1)*6,rnd(i+2)*6,0]);m.scale.set(s,s*.7,s*.85)}}
return {a:still(A,[0,3.6,15.0],[0,4.12,0],41,{ap:.05,bloom:.045,vg:.3}),b:still(B,[0,4.2,14.5],[0,4.3,0],40,{ap:.05,bloom:.03,vg:.15})}}
