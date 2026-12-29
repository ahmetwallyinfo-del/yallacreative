// One-shot film engine: every output frame is the average of many sub-frames, each with its own
// time, lens position, light position and sky direction. That gives true motion blur, depth of field,
// soft area shadows, sky occlusion and anti-aliasing from one simple forward renderer.
import * as T from 'three';
import {toCreasedNormals} from 'three/addons/utils/BufferGeometryUtils.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {HDRLoader} from 'three/addons/loaders/HDRLoader.js';
export {T};
export const C=h=>new T.Color(h);
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), mix=(a,b,k)=>a+(b-a)*k;
export const lin=(t,a,b)=>clamp((t-a)/(b-a)), smooth=(t,a,b)=>{const x=lin(t,a,b);return x*x*(3-2*x)};
export const outExpo=(t,a,b)=>{const x=lin(t,a,b);return x>=1?1:1-Math.pow(2,-10*x)}, inCub=(t,a,b)=>lin(t,a,b)**3, outCub=(t,a,b)=>1-(1-lin(t,a,b))**3;
export const back=(t,a,b,s=1.9)=>{const x=lin(t,a,b)-1;return x<=-1?0:1+x*x*((s+1)*x+s)};
export const spring=(t,a,f=3.2,d=7)=>t<=a?0:1-Math.exp(-d*(t-a))*Math.cos(2*Math.PI*f*(t-a));
export const rnd=n=>{const s=Math.sin(n*127.1+311.7)*43758.5453;return s-Math.floor(s)};
export const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z), RAD=Math.PI/180;
export function pchip(K){ // K: [[t, [values…]]…] -> f(t): smooth, never overshoots, never stops between keys
  const n=K.length,d=K[0][1].length,M=K.map(()=>new Float64Array(d));
  for(let j=0;j<d;j++){const h=[],s=[];for(let i=0;i<n-1;i++){h[i]=K[i+1][0]-K[i][0];s[i]=(K[i+1][1][j]-K[i][1][j])/h[i]}
    for(let i=1;i<n-1;i++){if(s[i-1]*s[i]<=0)M[i][j]=0;else{const a=2*h[i]+h[i-1],b=h[i]+2*h[i-1];M[i][j]=(a+b)/(a/s[i-1]+b/s[i])}}
    M[0][j]=s[0]||0;M[n-1][j]=s[n-2]||0}
  return t=>{let i=0;t=clamp(t,K[0][0],K[n-1][0]);while(i<n-2&&t>K[i+1][0])i++;const h=K[i+1][0]-K[i][0],x=(t-K[i][0])/h,x2=x*x,x3=x2*x,o=new Array(d);
    for(let j=0;j<d;j++)o[j]=(2*x3-3*x2+1)*K[i][1][j]+(x3-2*x2+x)*h*M[i][j]+(3*x2-2*x3)*K[i+1][1][j]+(x3-x2)*h*M[i+1][j];return o}}

// ---------- worlds: each one has its own sky, fog and light; everything in it shares them ----------
const SKY=`uniform vec3 uTop,uHor,uGlow,uGDir;uniform float uGPow,uSpread,uDens,uNight,uTime;
vec3 skyc(vec3 d){float h=max(d.y,0.);vec3 c=mix(uHor,uTop,pow(smoothstep(0.,uSpread,h),.8));float g=max(dot(normalize(vec3(d.x,d.y*1.35,d.z)),uGDir),0.);return c+uGlow*pow(g,uGPow);}`;
export class World{
  constructor(name,e){this.name=name;this.scene=new T.Scene();this.scene.matrixWorldAutoUpdate=true;this.fns=[];this.cache={};
    this.u={uTop:{value:C('#fff')},uHor:{value:C('#fff')},uGlow:{value:C('#000')},uGDir:{value:V(0,.1,-1).normalize()},uGPow:{value:8},uSpread:{value:.7},uDens:{value:.02},uNight:{value:0},uTime:{value:0},uRef:{value:null},uRes:{value:new T.Vector2()},uMir:{value:0}};
    this.key=new T.DirectionalLight('#fff',3);this.dome=new T.DirectionalLight('#fff',1.4);this.hemi=new T.HemisphereLight('#fff','#888',.5);this.pt=new T.PointLight('#C6FF00',0,14,1.6);
    for(const [l,s,r] of [[this.key,1024,15],[this.dome,512,15]]){l.castShadow=true;l.shadow.mapSize.set(s,s);const c=l.shadow.camera;c.left=c.bottom=-r;c.right=c.top=r;c.near=1;c.far=90;l.shadow.bias=-.0012;l.shadow.normalBias=.035;this.scene.add(l,l.target)}
    this.scene.add(this.hemi,this.pt);this.keyDir=V(.5,1,.45);this.soft=.10;this.e={};this.env(e);
    const g=new T.SphereGeometry(1,32,24),m=new T.ShaderMaterial({uniforms:this.u,side:T.BackSide,depthWrite:false,depthTest:false,fog:false,vertexShader:'varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);gl_Position=p.xyww;}',fragmentShader:SKY+'varying vec3 d;void main(){gl_FragColor=vec4(skyc(normalize(d)),1.);}'});
    this.sky=new T.Mesh(g,m);this.sky.frustumCulled=false;this.sky.renderOrder=-100;this.scene.add(this.sky)}
  env(e){Object.assign(this.e,e);const s=this.e,u=this.u;u.uTop.value.set(s.top);u.uHor.value.set(s.hor);u.uGlow.value.set(s.glow||'#000').multiplyScalar(s.gk??1);if(s.gdir)u.uGDir.value.set(...s.gdir).normalize();
    u.uGPow.value=s.gp??8;u.uSpread.value=s.spread??.7;u.uDens.value=s.dens??.02;this.key.color.set(s.key||'#fff');this.key.intensity=s.ki??3;this.dome.color.set(s.dome||s.top);this.dome.intensity=s.di??1.3;
    this.hemi.color.set(s.hemi||s.top);this.hemi.groundColor.set(s.gnd||s.hor);this.hemi.intensity=s.hi??.5;if(s.kdir)this.keyDir.set(...s.kdir);this.scene.environmentIntensity=s.ei??.5;this.envi=s;return this}
  lerpEnv(a,b,k){const o={};for(const key of new Set([...Object.keys(a),...Object.keys(b)])){const x=a[key]??b[key],y=b[key]??a[key];o[key]=typeof x==='string'?'#'+C(x).lerp(C(y),k).getHexString():Array.isArray(x)?x.map((v,i)=>mix(v,y[i],k)):mix(x,y,k)}this.env(o)}
  mat(p={}){const key=JSON.stringify(p);if(this.cache[key])return this.cache[key];
    const {color='#fff',rough=.5,metal=0,emit=0,ec,coat=0,op=1,side,win=0,mir=0,mark=0,vc=0,add=0,spec,map,normalMap,arm,flat=0}=p;
    const m=new (coat||spec!==undefined?T.MeshPhysicalMaterial:T.MeshStandardMaterial)({color,roughness:rough,metalness:metal,emissive:emit?(ec||color):'#000',emissiveIntensity:emit,vertexColors:!!vc,flatShading:!!flat,side:side==='d'?T.DoubleSide:side==='b'?T.BackSide:T.FrontSide});
    if(spec!==undefined)m.specularIntensity=spec;if(coat){m.clearcoat=coat;m.clearcoatRoughness=.12}if(op<1){m.transparent=true;m.opacity=op;m.depthWrite=false}if(add){m.blending=T.AdditiveBlending;m.transparent=true;m.depthWrite=false}
    return this.cache[key]=this.patch(m,{win,mir,mark})}
  patch(m,{win=0,mir=0,mark=0}={}){const u=this.u;m.fog=false;m.onBeforeCompile=s=>{Object.assign(s.uniforms,u);
      s.vertexShader=s.vertexShader.replace('#include <fog_pars_vertex>','varying vec3 vVP;').replace('#include <fog_vertex>','vVP=mvPosition.xyz;');
      s.fragmentShader=s.fragmentShader.replace('#include <fog_pars_fragment>','varying vec3 vVP;'+SKY+(mir?'uniform sampler2D uRef;uniform vec2 uRes;uniform float uMir;':'')+'float hh(vec3 p){return fract(sin(dot(p,vec3(12.98,78.23,37.71)))*43758.54);}')
        .replace('#include <emissivemap_fragment>',win?`#include <emissivemap_fragment>
          vec3 wp=(vec4(vVP,1.)-vec4(viewMatrix[3].xyz,0.)).xyz*mat3(viewMatrix);vec3 wn=normalize(cross(dFdx(wp),dFdy(wp)));if(abs(wn.y)<.5){vec2 q=vec2(abs(wn.x)>.5?wp.z:wp.x,wp.y)/vec2(1.05,1.35);vec2 c=floor(q),f=fract(q);
          float in_=step(.2,f.x)*step(f.x,.8)*step(.22,f.y)*step(f.y,.8)*step(1.,q.y);float r=hh(vec3(c,step(.5,abs(wn.x))*5.+step(0.,wp.x)*13.));float on=step(.52,r);
          diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*mix(.72,.25,uNight),in_);totalEmissiveRadiance+=in_*uNight*on*mix(vec3(1.5,.86,.32),vec3(1.25,1.12,.8),fract(r*7.))*(.55+.9*fract(r*31.));}`:'#include <emissivemap_fragment>')
        .replace('#include <fog_fragment>',`{float D=length(vVP);float F=1.-exp(-D*D*uDens*uDens);vec3 wd=normalize((vec4(vVP,0.)*viewMatrix).xyz);${mir?'vec2 sc=gl_FragCoord.xy/uRes;float fr=mix(.35,1.,pow(1.-abs(wd.y),4.));gl_FragColor.rgb+=min(texture2D(uRef,sc).rgb,vec3(6.))*uMir*fr;':''}
          ${add_(m)?'gl_FragColor.rgb*=1.-F;':`vec3 q=wd;gl_FragColor.rgb=mix(gl_FragColor.rgb,skyc(vec3(q.x,max(q.y,0.),q.z)),F);`}${mark?'gl_FragColor.a=0.;':''}}`)};
    m.customProgramCacheKey=()=>'yf'+[win,mir,mark,add_(m)];return m}
  on(f){this.fns.push(f);return this}
  add(...o){this.scene.add(...o);return o[0]}
  mesh(g,p,pos,rot,sc){const m=new T.Mesh(g,p.isMaterial?p:this.mat(p));m.castShadow=m.receiveShadow=true;if(pos)m.position.set(...pos);if(rot)m.rotation.set(...rot);if(sc)typeof sc==='number'?m.scale.setScalar(sc):m.scale.set(...sc);this.scene.add(m);return m}
  group(pos,...kids){const g=new T.Group();if(pos)g.position.set(...pos);if(kids.length)g.add(...kids);this.scene.add(g);return g}
  update(t){this.u.uTime.value=t;for(const f of this.fns)f(t)}
}
const add_=m=>m.blending===T.AdditiveBlending?1:0;

// ---------- geometry ----------
export let G={};export const loadGlyphs=async u=>{G=await (await fetch(u)).json()};
const gc={};
export function textGeo(s,{depth=.2,bevel=.045,seg=4}={}){const k=s+depth+'|'+bevel;if(gc[k])return gc[k];const g=G[s];if(!g)throw Error('no glyphs: '+s);
  const sh=g.p.map(r=>{const o=new T.Shape(r[0].map(p=>new T.Vector2(...p)));o.holes=r.slice(1).map(h=>new T.Path(h.map(p=>new T.Vector2(...p))));return o});
  let e=new T.ExtrudeGeometry(sh,{depth:Math.max(.001,depth-2*bevel),bevelEnabled:bevel>0,bevelSize:g.i,bevelOffset:0,bevelThickness:bevel,bevelSegments:seg,curveSegments:1});e.translate(0,0,-(depth-2*bevel)/2);
  e.deleteAttribute('uv');e=toCreasedNormals(e,38*RAD);const nn=e.attributes.normal,cc=new Float32Array(nn.count*3);for(let i=0;i<nn.count;i++){const a=clamp((Math.abs(nn.getZ(i))-.25)/.5),v=.30+.70*a*a*(3-2*a);cc[i*3]=cc[i*3+1]=cc[i*3+2]=v}e.setAttribute('color',new T.BufferAttribute(cc,3));return gc[k]=e}
export function rbox(w,h,d,r=.1,s=5){const a=w/2-r,b=h/2-r,sh=new T.Shape();sh.absarc(a,b,r*.999,0,Math.PI/2);sh.absarc(-a,b,r*.999,Math.PI/2,Math.PI);sh.absarc(-a,-b,r*.999,Math.PI,1.5*Math.PI);sh.absarc(a,-b,r*.999,1.5*Math.PI,2*Math.PI);
  const bv=Math.min(d*.42,r*.45);const g=new T.ExtrudeGeometry(sh,{depth:d-2*bv,bevelSize:bv,bevelOffset:-bv,bevelThickness:bv,bevelSegments:s,curveSegments:8});g.translate(0,0,-(d-2*bv)/2);g.deleteAttribute('uv');return toCreasedNormals(g,40*RAD)}
export const lathe=(p,n=48)=>new T.LatheGeometry(p.map(q=>new T.Vector2(...q)),n);
export const tube=(pts,r,n=24,m=10)=>new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(p=>V(...p))),n,r,m);
export const gltf=u=>new Promise((a,b)=>new GLTFLoader().load(u,g=>a(g.scene),undefined,b));
export const hdr=u=>new HDRLoader().loadAsync(u);

// ---------- renderer ----------
const FS='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
export class Renderer{
  constructor(canvas,w,h){this.w=w;this.h=h;const r=this.r=new T.WebGLRenderer({canvas,antialias:false,preserveDrawingBuffer:true});r.setSize(w,h,false);r.shadowMap.enabled=true;r.shadowMap.type=T.PCFShadowMap;r.shadowMap.autoUpdate=false;r.toneMapping=T.NoToneMapping;r.autoClear=true;
    const rt=(W,H,type=T.HalfFloatType,depth=false)=>{const t=new T.WebGLRenderTarget(W,H,{type,minFilter:T.LinearFilter,magFilter:T.LinearFilter,depthBuffer:depth});if(depth){t.depthTexture=new T.DepthTexture(W,H,T.UnsignedIntType)}return t};
    this.main=rt(w,h,T.HalfFloatType,true);this.port=rt(w,h,T.HalfFloatType,true);this.ref=rt(w>>1,h>>1,T.HalfFloatType,true);this.acc=rt(w,h,T.FloatType);
    this.bl=[];for(let i=1;i<=6;i++)this.bl.push([rt(w>>i,h>>i),rt(w>>i,h>>i)]);
    this.quad=new T.Mesh(new T.PlaneGeometry(2,2));this.quad.frustumCulled=false;this.qs=new T.Scene();this.qs.add(this.quad);this.qc=new T.Camera();
    const M=(f,u,x={})=>new T.ShaderMaterial({vertexShader:FS,fragmentShader:f,uniforms:u,depthTest:false,depthWrite:false,...x});
    this.mAcc=M(`varying vec2 v;uniform sampler2D c,z;uniform mat4 A;uniform float k;void main(){float d=texture2D(z,v).r;vec4 s=texture2D(c,v);vec4 q=A*vec4(v*2.-1.,min(d,.99995)*2.-1.,1.);vec2 e=(q.xy/q.w*.5+.5-v);if(s.a<.5||q.w<=0.)e=vec2(0.);float L=length(e);if(L>.12)e*=.12/L;
      vec3 o=min(s.rgb,vec3(14.));float n=1.;if(L>.0015){for(int i=1;i<5;i++){vec4 t=texture2D(c,clamp(v+e*(float(i)/5.),0.,1.));float w=step(.5,t.a);o+=min(t.rgb,vec3(14.))*w;n+=w;}}gl_FragColor=vec4(o/n*k,k);}`,{c:{value:null},z:{value:null},A:{value:new T.Matrix4()},k:{value:1}},{blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,blendEquation:T.AddEquation,transparent:true});
    this.mDown=M(`varying vec2 v;uniform sampler2D c;uniform vec2 p;uniform float th;void main(){vec3 s=vec3(0.);for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){float w=(x==0?2.:1.)*(y==0?2.:1.);s+=texture2D(c,v+vec2(x,y)*p).rgb*w;}s/=16.;if(th>0.){float b=max(s.r,max(s.g,s.b));s*=smoothstep(th,th*2.6,b);}gl_FragColor=vec4(s,1.);}`,{c:{value:null},p:{value:new T.Vector2()},th:{value:0}});
    this.mUp=M(`varying vec2 v;uniform sampler2D a,b;uniform vec2 p;uniform float g;void main(){vec3 s=vec3(0.);for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){float w=(x==0?2.:1.)*(y==0?2.:1.);s+=texture2D(b,v+vec2(x,y)*p).rgb*w;}gl_FragColor=vec4(texture2D(a,v).rgb+s/16.*g,1.);}`,{a:{value:null},b:{value:null},p:{value:new T.Vector2()},g:{value:1}});
    this.mFin=M(`varying vec2 v;uniform sampler2D c,b;uniform float t,bk,ca,vg,ex,fl;uniform vec2 R;
      float n(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+t*7.13)*43758.5453);}
      vec3 tm(vec3 x){float m=max(x.r,max(x.g,x.b));float k=m<.7?m:.7+.3*(1.-exp(-(m-.7)/.3*.75));vec3 y=x*(k/max(m,1e-4));return mix(y,vec3(k),smoothstep(1.4,9.,m)*.6);}
      void main(){vec2 d=v-.5;vec2 o=d*dot(d,d)*ca;vec3 s=vec3(texture2D(c,v+o).r,texture2D(c,v).g,texture2D(c,v-o).b);s+=texture2D(b,v).rgb*bk;s*=ex;s*=1.-vg*smoothstep(.25,.95,length(d*vec2(.95,1.05))*1.25);s=s*(1.+fl*2.6)+vec3(.9,1.,.6)*fl*fl*.5;
      s=tm(s);s=pow(max(s,0.),vec3(1./2.2));s=mix(s,s*s*(3.-2.*s),.42);float lu=dot(s,vec3(.299,.587,.114));s=max(mix(vec3(lu),s,1.10),0.);s+=(n(gl_FragCoord.xy)-.5)*.014;gl_FragColor=vec4(s,1.);}`,{c:{value:null},b:{value:null},t:{value:0},bk:{value:.10},ca:{value:.012},vg:{value:.38},ex:{value:1},fl:{value:0},R:{value:new T.Vector2(w,h)}});
    this.cam=new T.PerspectiveCamera(50,w/h,.05,1200);this.cam.matrixAutoUpdate=false;this.cam.matrixWorldAutoUpdate=false;
    this.portalMat=new T.ShaderMaterial({uniforms:{c:{value:this.port.texture},R:{value:new T.Vector2(w,h)},k:{value:1}},side:T.DoubleSide,vertexShader:'void main(){gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform sampler2D c;uniform vec2 R;void main(){gl_FragColor=vec4(texture2D(c,gl_FragCoord.xy/R).rgb,1.);}'});
    const gl=r.getContext(),ff=gl.frontFace.bind(gl);this.flip=false;gl.frontFace=m=>ff(this.flip?(m===gl.CW?gl.CCW:gl.CW):m);this.ff=ff;this.gl=gl;r.setClearColor('#000',1)}
  async envMap(tex){const p=new T.PMREMGenerator(this.r);tex.mapping=T.EquirectangularReflectionMapping;const e=p.fromEquirectangular(tex).texture;return e}
  pass(m,target,u){for(const k in u)m.uniforms[k].value=u[k];this.quad.material=m;this.r.setRenderTarget(target);this.r.render(this.qs,this.qc)}
  setCam(s,map,jx,jy,lx,ly){ // s: {p,q,fov,focus}; map: global -> local similarity {o,s}
    const c=this.cam;c.fov=s.fov;c.updateProjectionMatrix();const k=map?1/map.s:1,p=map?s.p.clone().sub(map.o).multiplyScalar(k):s.p.clone();const f=s.focus*k;lx*=k;ly*=k;
    const P=c.projectionMatrix.elements;p.add(V(lx,ly,0).applyQuaternion(s.q));P[8]+=-P[0]*lx/f+jx*2/this.w;P[9]+=-P[5]*ly/f+jy*2/this.h;c.projectionMatrixInverse.copy(c.projectionMatrix).invert();
    c.matrixWorld.compose(p,s.q,V(1,1,1));c.matrixWorldInverse.copy(c.matrixWorld).invert();c.position.copy(p);return c}
  lights(W,focus,i,N){const a=(i+.5)/N,g=(i*.61803)%1,r=Math.sqrt(a)*W.soft*1.6,th=g*6.2832,d=W.keyDir.clone().normalize();const u=V(0,1,0).cross(d).normalize(),v=d.clone().cross(u);d.addScaledVector(u,r*Math.cos(th)).addScaledVector(v,r*Math.sin(th)).normalize();
    const R=W.shadowR||15;for(const l of [W.key,W.dome]){const c=l.shadow.camera;if(c.right!==R){c.left=c.bottom=-R;c.right=c.top=R;c.updateProjectionMatrix()}}
    W.key.target.position.copy(focus);W.key.position.copy(focus).addScaledVector(d,42);const j=(i*7)%N,b=(j+.5)/N,h=(i*.7549)%1*6.2832,sr=Math.sqrt(b*.93);W.dome.target.position.copy(focus);W.dome.position.copy(focus).add(V(sr*Math.cos(h),Math.sqrt(1-sr*sr)+.12,sr*Math.sin(h)).normalize().multiplyScalar(42))}
  world(W,s,map,target,j,i,N){const r=this.r;const c=this.setCam(s,map,...j);const fw=V(0,0,-1).applyQuaternion(s.q),k=map?1/map.s:1;const f=c.position.clone().addScaledVector(fw,Math.min(W.sdist||11,40));f.y=Math.max(0,f.y*.5);this.lights(W,f,i,N);
    r.shadowMap.needsUpdate=true;W.scene.updateMatrixWorld();
    if(W.mirror){const e=c.matrixWorldInverse.clone(),mw=c.matrixWorld.clone(),a=(i+.5)/N*6.2832*2.4,q=W.mirrorBlur??.035,sx=Math.cos(a)*q*Math.sqrt((i+.5)/N),sz=Math.sin(a)*q*2.2*Math.sqrt((i+.5)/N);const M=new T.Matrix4().set(1,sx,0,0,0,-1,0,0,0,sz,1,0,0,0,0,1);
      W.mirror.visible=false;c.matrixWorldInverse.multiply(M);c.matrixWorld.copy(c.matrixWorldInverse).invert();this.flip=true;this.ff(this.gl.CW);r.state.reset();this.ff(this.gl.CW);r.setRenderTarget(this.ref);r.render(W.scene,c);this.flip=false;this.ff(this.gl.CCW);r.state.reset();W.mirror.visible=true;c.matrixWorldInverse.copy(e);c.matrixWorld.copy(mw);W.u.uRef.value=this.ref.texture;W.u.uRes.value.set(target.width,target.height)}
    r.setRenderTarget(target);r.render(W.scene,c);return c}
  frame(film,t,base,shutter=.62,fps=30){ // more sub-frames when the camera is fast, fewer when it drifts
    const c0=film.cam(t),c1=film.cam(t+shutter/fps),q=c0.p.clone().addScaledVector(V(0,0,-1).applyQuaternion(c0.q),c0.focus).sub(c1.p).applyQuaternion(c1.q.clone().invert()),dv=Math.hypot(q.x,q.y,q.z+c0.focus)/(c0.focus*Math.tan(c0.fov*RAD/2)),N=Math.max(3,Math.round(base*clamp(.75+dv*3.2,.75,1.9)));const r=this.r,dt=shutter/fps/N;const vp0=new T.Matrix4(),inv=new T.Matrix4();r.setRenderTarget(this.acc);r.setClearColor('#000',0);r.clear();r.setClearColor('#000',1);r.autoClear=true;
    for(let i=0;i<N;i++){const ts=t+(i+.5)*dt,s=film.cam(ts),s2=film.cam(ts+dt),st=film.stage(ts),a=(i+.5)/N,g=(i*2.39996),j=[((i*.7549)%1)-.5,((i*.5698)%1)-.5,s.ap*Math.sqrt(a)*Math.cos(g),s.ap*Math.sqrt(a)*Math.sin(g)];
      if(st.next){st.next.W.update(film.time?film.time(ts):ts);this.world(st.next.W,s,st.next.map,this.port,j,i,N)}
      st.cur.W.update(film.time?film.time(ts):ts);const c=this.world(st.cur.W,s,st.cur.map,this.main,j,i,N);inv.copy(c.projectionMatrix).multiply(c.matrixWorldInverse).invert();const c2=this.setCam(s2,st.cur.map,...j);vp0.copy(c2.projectionMatrix).multiply(c2.matrixWorldInverse).multiply(inv);
      r.autoClear=false;this.pass(this.mAcc,this.acc,{c:this.main.texture,z:this.main.depthTexture,A:vp0,k:1/N});r.autoClear=true}
    let src=this.acc,W=this.w,H=this.h;this.bl.forEach((b,i)=>{this.pass(this.mDown,b[0],{c:src.texture,p:new T.Vector2(1/W,1/H),th:i?0:1.0});src=b[0];W>>=1;H>>=1});
    let up=this.bl[5][0];for(let i=4;i>=0;i--){const b=this.bl[i];this.pass(this.mUp,b[1],{a:b[0].texture,b:up.texture,p:new T.Vector2(1/up.width,1/up.height),g:1.0});up=b[1]}
    const p=film.post?film.post(t):{};this.pass(this.mFin,null,{c:this.acc.texture,b:up.texture,t:t%10,bk:p.bloom??.16,ca:p.ca??.02,vg:p.vg??.3,ex:p.ex??1,fl:p.fl??0})}
}
