// "Tell your secret" reel — one continuous camera move through nine worlds, led by the Yalla Fekra bulb, looping box to box.
import {T,C,V,RAD,World,G,loadGlyphs,textGeo,rbox,lathe,tube,hdr,pchip,clamp,mix,lin,smooth,outExpo,outCub,inCub,back,spring,rnd} from '../reel-oneshot/engine.js';
const LIME='#C6FF00',INK='#0B0C08',CREAM='#F5F1E6',GREY='#A6A39A',GOLD='#ffb02e';
export const EV=[],TX=[];                                             // sound + shake events, exported for sound.py
export async function build(R){
await loadGlyphs('data/glyphs.json?'+Date.now());const cues=await (await fetch('data/words.json?'+Date.now())).json(),w=i=>cues.words[i][1],END=cues.end;
const RT=t=>t,FT=s=>s,IDL=t=>1-smooth(t,END-.6,END-.04);
const envTex=await R.envMap(await hdr('../reel-oneshot/models/studio.hdr'));
const fx=(t,type,g=1,shake=0)=>EV.push({t:+t.toFixed(3),type,g,shake});
const mk=(n,e)=>{const W=new World(n,e);W.scene.environment=envTex;return W};
const DARK={top:'#04060a',hor:'#12180a',glow:'#7ea300',gk:.42,gdir:[0,-.02,-1],gp:16,spread:.45,dens:.022,key:'#fff3dc',ki:2.6,dome:'#c9d8a0',di:.9,hi:.35,hemi:'#5b6b2a',gnd:'#0a0c04',ei:.55,kdir:[.55,1,.75]};
const DAY={top:'#aebfc6',hor:'#fbeed6',glow:'#fff2c8',gk:.25,gdir:[.5,.35,-1],gp:5,spread:.75,dens:.016,key:'#ffe9c6',ki:2.65,dome:'#cfdfe8',di:1.15,hi:.34,hemi:'#ffffff',gnd:'#d9d0ba',ei:.42,kdir:[.75,1,.55]};
const HEAT={top:'#120803',hor:'#4a2206',glow:'#ff9a2a',gk:.55,gdir:[0,.04,-1],gp:7,spread:.55,dens:.017,key:'#ffe2b0',ki:3.1,dome:'#ffc98a',di:.9,hi:.4,hemi:'#7a4a1c',gnd:'#1c0d04',ei:.6,kdir:[.6,1,.8]};
const COLD={top:'#7f8688',hor:'#bdbdb6',glow:'#d9dcda',gk:.12,gdir:[.4,.3,-1],gp:5,spread:.75,dens:.018,key:'#eef2f2',ki:1.7,dome:'#b4bfc4',di:1.0,hi:.34,hemi:'#dfe4e4',gnd:'#8f8d86',ei:.32,kdir:[.75,1,.55]};
const COOL={...DAY,top:'#9fc6d4',hor:'#eaf5ee',glow:'#ffffff',gk:.2,dome:'#cfeaf2',dens:.013,gnd:'#cfd8c8'};
const LIMEW={...DAY,top:'#8fd000',hor:'#d3ff3a',glow:'#f4ffb0',gk:.4,gdir:[0,.3,-1],dens:.014,dome:'#e6ff9a',hemi:'#f0ffc4',gnd:'#9ad800'};
const NW=9,worlds=[mk('box',DARK),mk('crowd',DAY),mk('phone',{...DAY,top:'#a9bcae',hor:'#f3f3d6'}),mk('cook',HEAT),mk('kitchen',COLD),mk('ac',COOL),mk('people',{...DAY,dens:.012}),mk('lime',LIMEW),mk('boxend',DARK)],O=worlds.map(W=>W.O=V());

// ---------- text ----------
function anim(W,o,t0,t1,st='pop',par={}){const g=new T.Group(),b=o.scale.clone(),p=o.position.clone(),r=o.rotation.clone();g.position.copy(p);g.rotation.copy(r);o.position.set(0,0,0);o.rotation.set(0,0,0);g.add(o);(par.parent||W.scene).add(g);const sd=rnd(t0*9.1);
  const a0=RT(t0),a1=RT(t1);W.on(tf=>{const t=RT(tf)-a0+t0,t1=a1-a0+t0;const v=t>=t0&&t<t1+.02;g.visible=v;if(!v)return;const q=t-t0;let x=lin(t,t1-.15,t1+.02);if(par.big){const c=cam(tf,1),e=g.getWorldPosition(new T.Vector3()).add(W.O).sub(c.p).applyQuaternion(c.q.clone().invert()),h=Math.tan(c.fov*RAD/2)*Math.max(.05,-e.z)*.5625;x=Math.max(x,smooth(par.big/2/h,1.06,1.45));if(x>=1){g.visible=false;return}}let s=1,sy=1,y=0,z=0,rx=0,rz=0;
    if(st==='pop'){s=back(t,t0,t0+.24,2.4);rx=-(1-outExpo(t,t0,t0+.34))*1.25;y=-(1-s)*.5}
    else if(st==='slam'){const k=1-inCub(t,t0-.0,t0+.11);s=1+k*.8;z=k*.7;const w=t-t0-.11;if(w>0){const q=Math.exp(-w*13)*Math.cos(w*46);s*=1-.10*q;sy=1-.12*q}}
    else if(st==='drop'){const k=lin(t,t0,t0+.15);y=(1-k*k)*7;const w=t-t0-.15;if(w>0){const e=Math.exp(-w*11)*Math.cos(w*38);sy=1-.28*e;y=-.0}rz=(1-k)*.35*(sd>.5?1:-1)}
    else if(st==='flip'){s=outExpo(t,t0,t0+.2);rx=(1-spring(t,t0,2.6,8))*1.9}
    s*=1+q*.035;g.position.set(p.x,p.y+y*b.y*(st==='drop'?1/b.y:1),p.z+z);g.rotation.set(r.x+rx+Math.sin(t*1.9+sd*6)*.03,r.y+Math.sin(t*1.5+sd*9)*.07,r.z+rz+Math.sin(t*1.3+sd*4)*.018);
    o.scale.set(b.x*s*(1+x*.35),b.y*s*sy*Math.max(.001,1-x),b.z*s)});return g}
function say(W,s,t0,t1,o){const g=G[s];if(!g)throw Error('text '+s);const k=o.w?o.w/g.w:o.h/g.h,m=new T.Mesh(textGeo(s,{depth:o.d??.26,bevel:o.b??.05}),W.mat({color:o.c||CREAM,rough:.34,coat:.35,vc:1,emit:o.c===LIME?.34:(o.c||CREAM)===CREAM?.14:0,...(o.m||{})}));m.castShadow=m.receiveShadow=true;m.scale.setScalar(k);m.position.set(...o.p);m.rotation.set(o.rx||0,(o.yaw||0)*RAD,(o.rz||0)*RAD);TX.push({W,m,t0,t1,w:g.w*k,h:g.h*k,s});if(!o.thru)o={...o,big:g.w*k};fx(t0,o.st==='slam'?'slam':o.st==='drop'?'thud':'pop',o.g??.6,o.sh??(o.st==='slam'?1:o.st==='drop'?.6:0));return anim(W,m,t0-.05,t1,o.st,o)}
function tag(W,s,t0,t1,o){const g=G[s],k=o.w*.80/g.w,h=Math.max(g.h*k*1.45,o.w*.3),q=new T.Group(),b=new T.Mesh(rbox(o.w,h,.16*o.w/3,h*.24),W.mat({color:LIME,rough:.35,emit:.45,coat:.3})),x=new T.Mesh(textGeo(s,{depth:.09,bevel:.02}),W.mat({color:INK,rough:.5}));x.scale.setScalar(k);x.position.z=.1*o.w/3;b.castShadow=b.receiveShadow=true;q.add(b,x);q.position.set(...o.p);q.rotation.set(0,(o.yaw||0)*RAD,(o.rz??3)*RAD);TX.push({W,m:q,t0,t1,w:o.w,h,s});if(!o.thru)o={...o,big:o.w};fx(t0,o.st==='slam'?'slam':'pop',.8,o.sh??(o.st==='slam'?1.2:0));return anim(W,q,t0-.05,t1,o.st,o)}

// ---------- shared pieces ----------
const lp=(r,a,b,n=18)=>[...Array(n+1)].map((_,i)=>[r*Math.sin(Math.PI*i/n),-r*Math.cos(Math.PI*i/n)*(b||1)+a]);
const bodyG=lathe([[0,0],[.33,0],[.39,.04],[.41,.12],[.385,.5],[.32,.86],[.21,1.03],[.09,1.1],[0,1.1]],40),headG=lathe(lp(.29,1.36),36),eyeG=lathe(lp(.036,0,1.5,10),12);
function person(W,{body='#8d8a80',skin='#e2b48f',arm=[[.60,-.05,.42],[-.60,-.05,.42]],tie=0,s=1}={}){const g=new T.Group(),bm={color:body,rough:.45,coat:.25},hm={color:skin,rough:.45,coat:.25};const a=(q,m,p)=>{const o=new T.Mesh(q,W.mat(m));o.castShadow=o.receiveShadow=true;if(p)o.position.set(...p);g.add(o);return o};
  a(bodyG,bm);a(headG,hm);for(const x of [-.105,.105])a(eyeG,{color:INK,rough:.2,coat:.6},[x,1.40,.272]);g.hands=arm.map((q,i)=>{const sx=i?-1:1;a(tube([[sx*.27,.88,0],[sx*.46,(.88+q[1])/2+.32*(q[1]>.5?.2:1),(q[2]||0)*.4],[q[0],q[1]+.45,q[2]]],.082,16,10),bm);return a(lathe(lp(.105,0),18),hm,[q[0],q[1]+.45,q[2]])});
  if(tie){const sh=new T.Shape([[-.05,0],[.05,0],[.035,-.07],[.09,-.4],[0,-.5],[-.09,-.4],[-.035,-.07]].map(p=>new T.Vector2(...p)));a(new T.ExtrudeGeometry(sh,{depth:.03,bevelEnabled:false}),{color:'#1a1a1a',rough:.4},[0,1.0,.33]).rotation.x=-.13}g.scale.setScalar(s);return g}
function floorOf(W,p={},size=320){const m=W.mesh(new T.PlaneGeometry(size,size),{color:'#efe9da',rough:.62,...p},[0,0,0],[-Math.PI/2,0,0]);m.castShadow=false;return m}
function pillars(W,c,n=34,z0=-20,z1=-90,x0=9,sd=1){const m=new T.InstancedMesh(rbox(1,1,1,.42,4),W.mat({color:c,rough:.8}),n),q=new T.Matrix4();for(let i=0;i<n;i++){const s=i%2?1:-1,h=5+rnd(i+sd)*15,wd=1.6+rnd(i*3+sd)*2.2;q.compose(V(s*(x0+rnd(i*7+sd)*16),h/2-.5,mix(z0,z1,rnd(i*5+sd))),new T.Quaternion(),V(wd,h,wd));m.setMatrixAt(i,q)}m.castShadow=m.receiveShadow=true;m.frustumCulled=false;W.add(m);return m}
function dust(W,c,n,box,ctr,sz=.035,k=1){const m=new T.InstancedMesh(new T.IcosahedronGeometry(1,2),W.mat({color:c,emit:k,rough:.6}),n),q=new T.Matrix4(),e=new T.Quaternion();m.frustumCulled=false;W.add(m);W.on(t=>{for(let i=0;i<n;i++){const p=V(ctr[0]+(rnd(i)-.5)*box[0]+Math.sin(t/END*6.28318*6+i)*.4,ctr[1]+((rnd(i*2.3)+t/END*(1+Math.floor(rnd(i*4)*3)))%1-.5)*box[1],ctr[2]+(rnd(i*3.7)-.5)*box[2]);const s=sz*(.4+rnd(i*5.1)*1.3);q.compose(p,e,V(s,s,s));m.setMatrixAt(i,q)}m.instanceMatrix.needsUpdate=true})}
function burst(W,t0,ctr,{n=60,c=[LIME],sp=9,g=9,sz=.12,life=1.1,geo,up=.5,rough=.4,emit=.2,metal=0,floor=.05}={}){const M=c.map(k=>{const m=new T.InstancedMesh(geo||rbox(1,.62,.16,.12,2),W.mat({color:k,rough,emit,metal}),Math.ceil(n/c.length));m.castShadow=true;m.frustumCulled=false;W.add(m);return m}),q=new T.Matrix4(),e=new T.Euler(),r=new T.Quaternion();
  const r0=RT(t0);W.on(tf=>{const t=RT(tf)-r0+t0,on=t>t0&&t<t0+life+.4;M.forEach((m,a)=>{m.visible=on;if(!on)return;const d=t-t0;for(let i=0;i<m.count;i++){const j=i*7.7+a*31+t0*3,th=rnd(j)*6.283,ph=(rnd(j+1)*1.4-.35+up),v=sp*(.35+.75*rnd(j+2)),dr=(1-Math.exp(-2.6*d))/2.6;const p=V(ctr[0]+Math.cos(th)*Math.cos(ph)*v*dr,ctr[1]+Math.sin(ph)*v*dr-.5*g*d*d,ctr[2]+Math.sin(th)*Math.cos(ph)*v*dr);if(p.y<floor&&ctr[1]>=floor)p.y=floor;e.set(d*9*rnd(j+3)+j,d*7*rnd(j+4),d*8*rnd(j+5));const s=sz*(.5+rnd(j+6))*clamp(d*14)*(1-smooth(t,t0+life,t0+life+.4));q.compose(p,r.setFromEuler(e),V(s,s,s));m.setMatrixAt(i,q)}m.instanceMatrix.needsUpdate=true})})}
function shock(W,t0,p,r1,c=LIME,rot=[-Math.PI/2,0,0],dur=.45,th=.05){const m=W.mesh(new T.TorusGeometry(1,th,10,80),{color:c,emit:1.4,add:1,op:.9},p,rot);m.castShadow=false;const r0=RT(t0);W.on(tf=>{const t=RT(tf)-r0+t0,k=lin(t,t0,t0+dur);m.visible=k>0&&k<1;const s=.05+outCub(t,t0,t0+dur)*r1;m.scale.set(s,s,1+s*(1-k)*.6);m.material.opacity=1-k})}
const bmat=(W)=>W.mat({color:'#9fd000',rough:.18,coat:1,emit:.62,ec:LIME,mark:1});

// ---------- the bulb: brand mark as a living guide, with a light trail ----------
const markG=textGeo('@bulb',{depth:.20,bevel:.065,seg:6}),HOLE=.0864,HR=.212;
class Bulb{constructor(W,keys,{map,portal}={}){this.W=W;this.keys=keys;W.bulbs=[...(W.bulbs||[]),this];this.f=pchip(keys.map(k=>[k[0],k.slice(1)]));this.t0=keys[0][0];this.t1=keys.at(-1)[0];const g=this.g=new T.Group();this.map=map;W.add(g);
    this.m=new T.Mesh(markG,bmat(W).clone());W.patch(this.m.material,{mark:1});this.m.castShadow=true;g.add(this.m);
    this.gl=new T.Mesh(new T.SphereGeometry(HR*.98,28,20),W.patch(new T.MeshPhysicalMaterial({color:'#f4ffd0',emissive:'#e9ff9a',emissiveIntensity:1,roughness:.08,transparent:true,opacity:.5}),{mark:1}));this.gl.position.y=HOLE;this.gl.scale.z=.55;g.add(this.gl);
    const n=this.n=16,b=new T.BufferGeometry();b.setAttribute('position',new T.BufferAttribute(new Float32Array(n*6),3));const col=new Float32Array(n*6),ix=[];for(let i=0;i<n;i++){const k=(1-i/(n-1))**1.6;for(let j=0;j<2;j++)col.set([.62*k,1*k,.02*k],(i*2+j)*3);if(i<n-1)ix.push(i*2,i*2+1,i*2+2,i*2+1,i*2+3,i*2+2)}b.setAttribute('color',new T.BufferAttribute(col,3));b.setIndex(ix);
    this.tr=new T.Mesh(b,new T.MeshBasicMaterial({vertexColors:true,blending:T.AdditiveBlending,transparent:true,depthWrite:false,side:T.DoubleSide,fog:false}));this.tr.frustumCulled=false;W.add(this.tr);this.anch=[];W.on(t=>this.upd(t))}
  hold(t0,t1,p,f=.12){this.anch.push([t0,t1,p,f]);return this}
  // steer clear of the words: nudge every free key to the nearest spot where the bulb hides no text
  avoid(rects){const K=this.keys,held=t=>this.anch.some(([a,b])=>t>a-.15&&t<b+.15),fit=()=>{this.f=pchip(K.map(k=>[k[0],k.slice(1)]))},cost=(a,b)=>{let c=0,n=0;for(let t=a;t<=b;t+=1/24){if(held(t))continue;const k=this.f(t),h=Math.tan(cam(t,1).fov*RAD/2)*k[2],bw=k[3]*.46/(h*.5625),bh=k[3]*.55/h;n++;for(const r of rects(this.W,t)){const ox=Math.min(k[0]+bw,r[2])-Math.max(k[0]-bw,r[0]),oy=Math.min(k[1]+bh,r[3])-Math.max(k[1]-bh,r[1]);if(ox>0&&oy>0)c+=ox*oy/(4*bw*bh)}}return n?c/n:0};
    for(let pass=0;pass<2;pass++)for(let i=0;i<K.length;i++){const k=K[i],t=k[0];if(t<.05||held(t)||t>END-1)continue;const a=(K[i-1]?.[0]??t)*.5+t*.5,b=(K[i+1]?.[0]??t)*.5+t*.5,x0=k[1],y0=k[2];if(cost(a,b)<.04)continue;let best=[1e9];for(const x of [-.76,-.6,-.3,0,.3,.6,.76])for(const y of [-.8,-.6,-.4,-.2,0,.2,.4,.6,.8]){k[1]=x;k[2]=y;fit();const c=cost(a,b)*4+Math.hypot(x-x0,(y-y0)*.8)*.35;if(c<best[0])best=[c,x,y]}k[1]=best[1];k[2]=best[2];fit()}}
  pos(t){const L=this.link;if(L&&t<L.x+.38){const q=L.from.pos(t);q.p.add(L.from.W.O).sub(this.W.O);if(t<L.x-.02)return q;const o=this.own(t),m=smooth(t,L.x-.02,L.x+.38);q.p.lerp(o.p,m);q.s=mix(q.s,o.s,m);q.k=q.k.map((v,i)=>mix(v,o.k[i],m));return q}return this.own(t)}
  own(t){const k=this.f(t),c=cam(t-.03,1),h=Math.tan(c.fov*RAD/2)*k[2];const p=V(k[0]*h*.5625+Math.sin(RT(t)*3.1)*.05*k[2]/5*IDL(t),k[1]*h+Math.sin(RT(t)*4.3)*.045*k[2]/5*IDL(t),-k[2]).applyQuaternion(c.q).add(c.p).sub(this.W.O);let s=k[3];for(const [a,b,q,f] of this.anch){const m=smooth(t,a-f,a)*(1-smooth(t,b,b+f));if(m>0){const Q=typeof q==='function'?q(t):q;p.lerp(V(...Q),m)}}return {p,s,k,c}}
  upd(t){const on=t>=this.t0-.01&&t<=this.t1+.01;this.g.visible=this.tr.visible=on;if(!on)return;const a=this.pos(t),b=this.pos(t-.045),v=a.p.clone().sub(b.p).multiplyScalar(1/.045),side=v.clone().applyQuaternion(a.c.q.clone().invert()),sp=v.length();
    this.g.position.copy(a.p);const st=clamp(sp*.006,0,.22);this.g.scale.set(a.s*(1-st*.5),a.s*(1+st),a.s*(1-st*.5));this.g.quaternion.copy(a.c.q);const face=this.face?this.face(t):0;if(face)this.g.quaternion.slerp(this.fq||new T.Quaternion(),face);const damp=1-face;
    this.g.rotateY((Math.sin(RT(t)*2.3)*.38*IDL(t)+a.k[5]*RAD)*damp+(face?0:0));this.g.rotateZ(clamp(-side.x*.045,-.6,.6)*damp+Math.sin(RT(t)*3.7)*.06*damp*IDL(t));this.g.rotateX(clamp(side.y*.02,-.3,.3)*damp);
    const gw=a.k[4];this.m.material.emissiveIntensity=.07+.40*gw;this.gl.material.emissiveIntensity=.05+2.6*gw*gw;this.gl.material.opacity=.32+.4*gw;this.W.pt.position.copy(a.p).add(V(0,HOLE*a.s,0).applyQuaternion(a.c.q)).addScaledVector(V(0,0,1).applyQuaternion(a.c.q),a.s*.5);this.W.pt.intensity=(this.pw??3.6)*gw*Math.min(3,a.s*a.s);
    const P=this.tr.geometry.attributes.position,cp=a.c.p.clone().sub(this.W.O),wd=a.s*.085;let pr=null;const Q=[];for(let i=0;i<this.n;i++)Q.push(i?this.pos(t-i*.019).p:a.p.clone());for(let i=0;i<this.n;i++){const d=(Q[i+1]||Q[i]).clone().sub(Q[i?i-1:0]);const nrm=d.cross(cp.clone().sub(Q[i])).normalize().multiplyScalar(wd*(1-i/this.n));if(!isFinite(nrm.x))nrm.set(0,0,0);P.setXYZ(i*2,Q[i].x+nrm.x,Q[i].y+nrm.y,Q[i].z+nrm.z);P.setXYZ(i*2+1,Q[i].x-nrm.x,Q[i].y-nrm.y,Q[i].z-nrm.z)}P.needsUpdate=true;this.tr.material.opacity=clamp(gw)*clamp(sp*.09)}}

// ---------- camera: one continuous track in global space ----------
const K=[];let off=O[0],Y=0;const k=(t,p,yaw=0,pit=0,roll=0,fov=52,foc=7,ap=.035)=>K.push([t,[off.x+p[0],off.y+p[1],off.z+p[2],yaw+Y,pit,roll,fov,Math.log(foc),ap]]);
let camF=null,shakes=[];
const SG=.12,TB=240;let camT=null;
function smoothCam(){const M=Math.round(END*TB)+1,raw=[];for(let i=0;i<M;i++)raw.push(camF(FT(i/TB)));camT=[];for(let i=0;i<M;i++){const sg=Math.min(SG,(i+.5)/TB/2.6,(M-i-.5)/TB/2.6)*TB,R=Math.ceil(sg*2.6);let W=0;const o=new Array(9).fill(0);for(let j=-R;j<=R;j++){const e=Math.exp(-.5*(j/sg)**2),q=raw[Math.max(0,Math.min(M-1,i+j))];W+=e;for(let k=0;k<9;k++)o[k]+=e*q[k]}camT.push(o.map(v=>v/W))}}
const camA=t=>{if(!camT)return camF(t);const x=Math.max(0,Math.min(camT.length-1.001,RT(t)*TB)),i=Math.floor(x),u=x-i,A=camT[i],B=camT[i+1];return A.map((v,k)=>v+(B[k]-v)*u)};
function cam(t,raw){const a=camA(t),c={p:V(a[0],a[1],a[2]),fov:a[6],focus:Math.exp(a[7]),ap:a[8]};let y=a[3],p=a[4],r=a[5];
  if(!raw){const calm=1-smooth(t,END-.5,END-.05)*1,s0=smooth(t,0,.3);const hs=calm*s0,z=RT(t);y+=hs*(Math.sin(z*2.1)*.55+Math.sin(z*3.7+1)*.3);p+=hs*(Math.sin(z*2.6+2)*.45+Math.sin(z*4.9)*.2);r+=hs*Math.sin(z*1.7+.5)*.9;
    for(const [t0,g0] of shakes){const g=g0*.45;const d=RT(t)-RT(t0);if(d>0&&d<.7){const e=g*Math.exp(-d*8.5);y+=e*1.5*Math.sin(d*71+t0);p+=e*2.1*Math.sin(d*83+t0*2+1);r+=e*1.7*Math.sin(d*64+t0*3)}}}
  c.q=new T.Quaternion().setFromEuler(new T.Euler(p*RAD,y*RAD,r*RAD,'YXZ'));return c}


const ctx={T,C,V,RAD,World,G,textGeo,rbox,lathe,tube,pchip,clamp,mix,lin,smooth,outExpo,outCub,inCub,back,spring,rnd,RT,LIME,INK,CREAM,GREY,GOLD,w,END,fx,say,tag,anim,person,floorOf,pillars,dust,burst,shock,Bulb,TX,k,K,O,worlds,R,markG,HOLE,HR,DARK,DAY,HEAT,COLD,COOL,LIMEW,bodyG,headG,eyeG,lp,setOff:(i,y)=>{off=O[i];if(y!==undefined)Y=y},cam:(t,r)=>cam(t,r)};
const {sets}=await import('./sets.js?'+Date.now());const S=await sets(ctx);
K.sort((a,b)=>a[0]-b[0]);camF=pchip(K);smoothCam();shakes=EV.filter(e=>e.shake).map(e=>[e.t+(e.type==='slam'?.06:e.type==='thud'?.10:0),e.shake]);
for(const x of TX){x.W.scene.updateMatrixWorld(true);x.c=x.m.getWorldPosition(V())}
const rcache=new Map(),rects=(W,t)=>{const key=W.name+t.toFixed(3);if(rcache.has(key))return rcache.get(key);const c=cam(t,1),q=c.q.clone().invert(),h=Math.tan(c.fov*RAD/2),o=[];for(const x of TX){if(x.W!==W||t<x.t0-.05||t>x.t1)continue;const p=x.c.clone().add(W.O).sub(c.p).applyQuaternion(q),d=-p.z;if(d<.5)continue;const X=p.x/(d*h*.5625),Y=p.y/(d*h),w=x.w/2/(d*h*.5625),e=x.h/2/(d*h);o.push([X-w,Y-e,X+w,Y+e])}rcache.set(key,o);return o};
if(S.avoid!==false)for(const W of worlds)for(const b of W.bulbs||[])b.avoid(rects);
// the exact moment the camera crosses each portal
S.portals.forEach((p,i)=>{const n=V(...p.n);let hit=null;for(let t=p.t0;t<p.t1;t+=1/960){const c=cam(t);if(c.p.clone().sub(p.c).dot(n)<p.eps){hit=t;break}}p.x=hit;if(hit===null)console.log('portal never crossed',p.name);
  const A=worlds[i].bulb,Z=worlds[i+1].bulb;if(!Z.free){Z.link={from:A,x:hit};Z.t0=Math.min(Z.t0,hit-1)}A.t1=Math.max(i?0:A.t1,hit+.05)});      // one bulb for the whole film: the next world's bulb takes over the path of the last one
const post=t=>({bloom:S.bloom?S.bloom(t):.04,fl:S.flash(t),ca:.02,vg:.30});
return {ctx,END,W:worlds,cam:s=>cam(s),filmCam:cam,rawCam:camF,EV:EV.map(e=>({...e,f:e.t})),TX,S,time:FT,screen:RT,post,stage(t){let i=0;const P=S.portals;while(i<P.length&&P[i].x!==null&&t>=P[i].x)i++;const p=P[i],last=P[i-1],cur=i?last.to:{W:worlds[0],map:{o:O[0],s:1}};
  const fwd=p&&t>p.vis,bk=!fwd&&last&&last.back&&t<last.backUntil,next=fwd?p.to:bk?last.back:null;P.forEach((q,j)=>{if(q.mesh)q.mesh.visible=(fwd&&j===i)||(!!bk&&j===i-1)});return {cur,next}}}
}
