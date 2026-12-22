// Materials: PBR surfaces lit by light baked in Blender/Cycles (day + lamps) plus a live sun and reflections.
import * as THREE from 'three';
// one invalid pixel in a reflection capture would spread over the whole room, so every material drops such values
export const SAFE='gl_FragColor.rgb=(any(isnan(gl_FragColor.rgb))||any(isinf(gl_FragColor.rgb)))?vec3(0.):clamp(gl_FragColor.rgb,0.,64.);';
THREE.ShaderChunk.opaque_fragment+='\n'+SAFE;THREE.ShaderChunk.beginnormal_vertex+='\nif(dot(objectNormal,objectNormal)<.01)objectNormal=vec3(0.,1.,0.);';
export const U={day:{value:1},lamp:{value:.4},tint:{value:new THREE.Color(1,1,1)},night:{value:0},time:{value:0},bmin:{value:new THREE.Vector3()},bmax:{value:new THREE.Vector3()},bpos:{value:new THREE.Vector3()},box:{value:0},occ:{value:1},minL:{value:0},sun:{value:new THREE.Vector3(0,1,0)},sunCol:{value:new THREE.Color()},sunL:{value:new THREE.Color()},env:{value:null},inner:{value:null},inside:{value:0},c0:{value:new THREE.Vector3()},c1:{value:new THREE.Vector3()},cut:{value:0},sig:{value:new THREE.Vector2(1,0)},gin:{value:.5}};
export const LM=new THREE.LoadingManager(); let wT=[]; LM.onLoad=()=>{wT.forEach(f=>f());wT=[]}; const TL=new THREE.TextureLoader(LM); export const texReady=()=>new Promise(r=>{LM.itemStart('q');wT.push(r);setTimeout(()=>LM.itemEnd('q'))}); const cache={}; let aniso=8; export const setAniso=a=>aniso=a;
export const texList=[]; 
export function tex(n,srgb=true,size=1,flip=false){const k=n+srgb+size+flip; if(cache[k])return cache[k];
  let base=cache['b'+n+flip]; if(!base){base=cache['b'+n+flip]=TL.load(`assets/tex/${n}.webp`,()=>{base._ok=1;base._kids?.forEach(k=>{k.needsUpdate=true})}); base.flipY=flip; base.wrapS=base.wrapT=THREE.RepeatWrapping; base.anisotropy=aniso}
  const s=Array.isArray(size)?size:[size,size]; const t=base.clone(); t.colorSpace=srgb?THREE.SRGBColorSpace:THREE.NoColorSpace; t.repeat.set(1/s[0],1/s[1]); (base._kids??=[]).push(t); if(!base._ok)t.version=0; return cache[k]=t}
// c colour, r roughness, m metalness, t texture, s metres per tile, n normal map, ns strength, z metres per normal tile
const D={
 wall:{c:'#f3efe6',r:.95,xn:'plaster',s:2.4,ns:.22},wallx:{c:'#8c9284',r:.95,x:'plaster',s:2.2,ns:.4},wallk:{c:'#cfdad6',r:.95,xn:'plaster',s:2.4,ns:.22},wallc:{c:'#2b2529',r:1.2,x:'velvet',s:.8,ns:.8},ceiling:{c:'#f7f4ee',r:.95,xn:'plaster',s:3,ns:.10},wallcap:{c:'#23211f',r:.9},
 floor:{x:'oakh',s:3.4,r:3.4,ns:.5},floor_k:{t:'slabs',s:1.8,r:.24},floor_h:{t:'marble',s:3,r:.14},floor_cafe:{t:'hidra',s:.5,r:.42},marble:{t:'marble',s:3,r:.13},marble_l:{t:'marble',s:4,r:.1,c:'#f3ead9'},marble_d:{t:'marquina',s:2.4,r:.12},hydraulic:{t:'hidra',s:.5,r:.45},tile:{t:'zellige',s:.9,r:.16,n:'zellige_n',ns:.5,z:.9},travertine:{x:'travertine',s:2.6,r:.8,ns:.5},drape:{c:'#3a2b30',x:'velvet',s:.7,r:1.2,ns:.8,d:1},carpet:{c:'#5b4844',x:'boucle',s:.7,r:1.4,ns:.9},epoxy:{c:'#a6a9ab',x:'floorc',s:4,r:.72,ns:.12},paintline:{c:'#f2f0e6',r:.6},
 stone:{x:'ashlar',s:3,r:1.6,ns:.9,c:'#fffaf0'},stone2:{x:'travertine',s:2.6,r:1,ns:.7},stone2f:{x:'travertine',s:2.6,ns:.5,r:.8},granite:{x:'slabs',s:2.4,r:1,ns:.8},concrete:{x:'concrete',s:2.6,r:1.1,ns:.7},bronze:{c:'#5a4531',r:.42,m:.85},soffit:{c:'#efe8da',r:1,xn:'plaster',s:3,ns:.2},deck:{x:'oak',s:1.5,r:1.7,ns:1,c:'#d2ac8c'},deck2:{x:'oak',s:1.5,r:1.7,ns:1,c:'#c99b73'},awn:{c:'#eee4cf',r:.9,d:1},
 counter:{t:'marble',s:2.2,r:.12},cab:{c:'#8e8f82',r:.42},wood:{x:'walnut',s:1,r:.8,ns:.35},oakp:{x:'oakp',s:1.83,r:.95,ns:.4},teak:{x:'teak',s:1,r:.95,ns:.4},linen:{c:'#ffffff',x:'linen',s:.5,r:1.25,ns:.7},cloth:{c:'#ffffff',x:'linen',s:.45,r:1.25,ns:.7},matte:{c:'#ffffff',r:.8},glossy:{c:'#ffffff',r:.1},ceramic:{c:'#ffffff',r:.09},
 fab_sofa:{c:'#d8cfbf',x:'boucle',s:.6,r:1.35,ns:.75,sh:1},fab_a:{c:'#46574c',x:'velvet',s:.6,r:1.1,ns:1,sh:1},fab_b:{c:'#a4693f',x:'linen',s:.45,r:1.2,ns:.8,sh:1},fab_c:{c:'#8b6c50',x:'linen',s:.4,r:1.2,ns:1,sh:1},leather:{c:'#ffffff',x:'leather',s:.5,r:.75,ns:.8},leatherc:{c:'#7a4627',x:'leather',s:.5,r:.72,ns:.9},
 rug:{c:'#cfc1a8',x:'boucle',s:.8,r:1.4,ns:1.1},rug2:{t:'rug2',s:2.4,r:1,xn:'boucle',xs:.8,ns:1.1},brass:{c:'#c39a5b',r:.24,m:1},brassmesh:{c:'#8a6d40',r:.4,m:.9,op:.35,d:1},black:{c:'#161616',r:.42,m:.3},chrome:{c:'#e4e4e4',r:.08,m:1},steel:{c:'#c2c4c6',r:.28,m:1},alloy:{c:'#c9ccd0',r:.25,m:1},rubber:{c:'#121212',r:.85},rubberm:{c:'#3b3d3f',r:.95},rubberc:{c:'#4d8190',r:.55},
 rattan:{c:'#c59a62',r:.8,n:'weave_n',ns:1.2,z:.12,d:1},foliage:{c:'#ffffff',r:.6},piano:{c:'#070707',r:.05},pooltile:{t:'pooltile',s:.8,r:.2},carp:{c:'#ffffff',r:.28,m:.25,cc:1},carglass:{c:'#0b0e11',r:.04},headl:{c:'#f3f5f7',r:.1},taill:{c:'#8a0d10',r:.2},plate:{c:'#f5f5f0',r:.5},taxired:{c:'#c4161c',r:.4},solar:{c:'#0d1730',r:.12,m:.4},
 mirror:{c:'#e9ecec',r:.02,m:1},art:{t:'art',s:1,r:.75,f:1},curtain:{c:'#fbf7ee',r:1,op:.78,d:1,xn:'linen',xs:.5,ns:.35},
 ...Object.fromEntries([['armclegs',.9],['armcpillow',.9],['lounge',.9],['ctab',.8],['pp1pot',1],['pp1leaf',.9,1],['pp2pot',1],['pp2leaf',.85,1],['pp4',.9],['pachbark',1],['pachleaf',.8,0,1],['cala',.8,1],['anth',.75,1],['cabt',.9],['osetch',.9],['osettb',.9],['bust',.8],['bowl',.8],['pears',.8],['otto',.9],['v1',.8],['v2',.8],['v3',.8],['v4',.8],['horse',.7],['bvase',.9]].map(([n,r,a,d])=>['m_'+n,{m_:1,r,at:a?.42:0,d:a||d,m:n==='bvase'?1:0}])),
 m_tree:{t:'x_leaf',n:'x_leaf_n',ns:.45,r:.6,at:.42,d:1,c:'#e6ecd2'},
 k_fringe:{t:'k_fringe',r:.8},k_frame:{t:'k_frame',r:.45},k_ffab:{t:'k_ffab',r:.8},k_paisley:{t:'k_paisley',r:.85},k_stripe:{t:'k_stripe',r:.85},k_brown:{t:'k_brown',r:.7},k_leaf:{t:'k_leaf',r:.45,at:.4,d:1},k_pot:{t:'k_pot',r:.75},k_flower:{t:'k_flower',r:.6,at:.4,d:1},k_board:{t:'k_board',r:.3},k_cw:{c:'#e9dfc9',r:.25},k_cb:{c:'#211a16',r:.25},k_lamp:{c:'#c39a5b',r:.3,m:1}
};
// interior styles per residence: every floor gets its own designer
export const PAL={
 A:{},
 castizo:{fab_sofa:{c:'#cdbf9f'},fab_a:{c:'#6b1f26'},fab_b:{c:'#b48a45'},fab_c:{c:'#4b3426'},cab:{c:'#3e4a40'},wallx:{c:'#7c3a30'},floor_k:{t:'hidra',s:.6,r:.4},rug:{c:'#b9a184'}},
 mediterraneo:{floor:{x:'oak',s:2.6,r:1.25,ns:.6,c:'#fff3e0'},fab_sofa:{c:'#efe9dc'},fab_a:{c:'#3f6f86'},fab_b:{c:'#d9b56b'},fab_c:{c:'#b9a88c'},cab:{c:'#e6e1d4'},wood:{x:'oakp',s:1.83,r:.95,ns:.4,c:'#fff6e8'},wallx:{c:'#9db4b5'},rug:{c:'#e6dfcf'},counter:{x:'travertine',s:2.6,ns:.5,r:.8}},
 nogal:{floor:{x:'oakh',s:3.4,r:3.2,ns:.5,c:'#86705f'},fab_sofa:{c:'#7d7468'},fab_a:{c:'#20343c'},fab_b:{c:'#b4793b'},fab_c:{c:'#1f1f22'},cab:{c:'#2c2d2e'},counter:{t:'marquina',s:2.2,r:.1},wallx:{c:'#3b4543'},rug:{c:'#a79c8b'},brass:{c:'#b98d57',r:.3,m:1}},
 galeria:{floor:{x:'oakh',s:3.4,r:3.2,ns:.5,c:'#f3e2cf'},fab_sofa:{c:'#2e4a3f'},fab_a:{c:'#c9a48f'},fab_b:{c:'#b65f45'},fab_c:{c:'#e0d6c6'},cab:{c:'#c9b7a4'},counter:{t:'viola',s:2.4,r:.12},wallx:{c:'#c8a08c'},rug:{c:'#d9cdbb'}},
 azul:{fab_sofa:{c:'#c3c7c4'},fab_a:{c:'#1f3a5f'},fab_b:{c:'#a63d40'},fab_c:{c:'#6f5a48'},cab:{c:'#27384a'},counter:{t:'marble',s:2.2,r:.1},wallx:{c:'#51677a'},rug:{c:'#b8bdbd'}},
 atico:{floor:{x:'oak',s:2.8,r:1.1,ns:.6,c:'#e9cfb2'},fab_sofa:{c:'#e2d8c6'},fab_a:{c:'#5d6b52'},fab_b:{c:'#8a3f2a'},fab_c:{c:'#a88a66'},cab:{c:'#5b4a3c'},counter:{t:'viola',s:2.6,r:.1},wallx:{c:'#6d6a5c'}}
};
const probed=new Set(); let probeTex=null,probeInt=1;
export function setProbe(t,i=1){probeTex=t;probeInt=i;probed.forEach(m=>{m.envMap=t;m.envMapIntensity=i*(m.userData.ei||1)})}
export const lampMats=[];
const envChunk=()=>THREE.ShaderChunk.envmap_physical_pars_fragment.replace('vec4 envMapColor = textureCubeUV( envMap, envMapRotation * reflectVec, roughness );',
`if(uBox>.5&&all(greaterThan(vWp,uBmin-.05))&&all(lessThan(vWp,uBmax+.05))){vec3 a=(uBmax-vWp)/reflectVec,b=(uBmin-vWp)/reflectVec,c=max(a,b);float d=min(min(c.x,c.y),c.z);reflectVec=normalize(vWp+reflectVec*d-uBpos);}
 vec4 envMapColor=textureCubeUV(envMap,envMapRotation*reflectVec,roughness);`);
export const MAC=`float mh(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float mn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mh(i),mh(i+vec2(1,0)),f.x),mix(mh(i+vec2(0,1)),mh(i+vec2(1,1)),f.x),f.y);}float mac(vec3 p){vec2 q=p.xz+p.y*vec2(.73,.41);return mn(q*.42)*.5+mn(q*1.7+9.)*.3+mn(q*6.1+3.)*.2;}`;
export const WP=`\nvWp=(modelMatrix*
#ifdef USE_INSTANCING
 instanceMatrix*
#endif
 vec4(transformed,1.)).xyz;\n`;
// fabrics and leather: texture projected per pixel from the main direction of the surface, so nothing stretches on arms and seams
function triMap(s,size){s.uniforms.uTri={value:1/size};const C=THREE.ShaderChunk,f=n=>C[n].replaceAll('vMapUv','tUv').replaceAll('vNormalMapUv','tUv').replaceAll('vRoughnessMapUv','tUv');let q=s.fragmentShader.replace('#include <clipping_planes_fragment>',`#include <clipping_planes_fragment>\nvec3 tn=abs(cross(dFdx(vWp),dFdy(vWp)));vec2 tUv=(tn.y>tn.x&&tn.y>tn.z?vWp.xz:tn.x>tn.z?vWp.zy:vWp.xy)*uTri;`).replace('#include <common>','#include <common>\nuniform float uTri;');for(const n of['map_fragment','roughnessmap_fragment','normal_fragment_begin','normal_fragment_maps'])q=q.replace(`#include <${n}>`,f(n));s.fragmentShader=q}
function bakedPatch(m,mode,lm,shell){const leaf=/^(m_tree|m_pachleaf|m_pp.leaf|k_leaf|foliage|m_cala|m_anth)$/.test(m.name),big=/^(stone|granite|concrete|deck|epoxy|floor|travertine)/.test(m.name);m.onBeforeCompile=s=>{Object.assign(s.uniforms,{uDay:U.day,uLamp:U.lamp,uTint:U.tint,uNight:U.night,uMinL:U.minL,uBmin:U.bmin,uBmax:U.bmax,uBpos:U.bpos,uBox:U.box,uOcc:U.occ,uC0:U.c0,uC1:U.c1,uCut:U.cut}); if(mode==='lm'){s.uniforms.tD={value:lm.d};s.uniforms.tL={value:lm.l}}
  s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>\ncentroid varying vec3 vWp;${mode==='lm'?'attribute vec2 uv1;centroid varying vec2 vLm;':'attribute vec4 _day,_lamp;centroid varying vec3 vD,vL;'}`).replace('#include <project_vertex>','#include <project_vertex>'+WP+(mode==='lm'?'vLm=uv1;':'vD=_day.rgb;vL=_lamp.rgb;'));
  s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\ncentroid varying vec3 vWp;uniform float uDay,uLamp,uNight,uBox,uOcc,uCut,uMinL;uniform vec3 uTint,uBmin,uBmax,uBpos,uC0,uC1;${MAC}${mode==='lm'?'uniform sampler2D tD,tL;centroid varying vec2 vLm;':'centroid varying vec3 vD,vL;'}`)
   .replace('#include <clipping_planes_fragment>','#include <clipping_planes_fragment>\nif(uCut>.5&&all(greaterThan(vWp,uC0))&&all(lessThan(vWp,uC1)))discard;').replace('#include <map_fragment>',`#include <map_fragment>\n${big?'diffuseColor.rgb*=.90+.20*mac(vWp);':''}`)
   .replace('#include <envmap_physical_pars_fragment>',envChunk()).replace('#include <lights_fragment_maps>',`
   ${mode==='lm'?'vec3 bd=texture2D(tD,vLm).rgb,bl=texture2D(tL,vLm).rgb;':'vec3 bd=vD,bl=vL;'}
   bd=bd*bd*bd*2.4;bl=bl*bl*bl*1.2;vec3 bk=max(bd*uDay*uTint+bl*uLamp,vec3(uMinL));${leaf?'bk=max(bk*2.1,vec3(dot(bk,vec3(.8))));':''}
   ${shell?'bk+=uNight*vec3(1.,.62,.32)*(.16*exp(-max(vWp.y,0.)/9.)+.028)*(.6-.4*normalize(inverseTransformDirection(normal,viewMatrix)).y);':''}
   irradiance+=bk*PI;
   #if defined(USE_ENVMAP)&&defined(RE_IndirectSpecular)
   float so=mix(1.,clamp(dot(bk,vec3(.33))*3.2,0.,1.),uOcc);
   radiance+=getIBLRadiance(geometryViewDir,geometryNormal,material.roughness)*so;
   #ifdef USE_CLEARCOAT
   clearcoatRadiance+=getIBLRadiance(geometryViewDir,geometryClearcoatNormal,material.clearcoatRoughness)*so;
   #endif
   #endif`);if(m.userData.tri)triMap(s,m.userData.tri)};m.customProgramCacheKey=()=>'bk'+mode+(shell?1:0)+big+leaf+(m.userData.tri?'t':'')}
// neutral scans (mean grey .5) take their colour from the material, so the tint is doubled
const GREY=/^(plaster|linen|velvet|boucle|satin|leather|brick)$/;
function scan(m,o,name){const s=o.s||1;if(o.x){m.map=tex('x_'+o.x,true,s);m.normalMap=tex('x_'+o.x+'_n',false,s);m.normalScale.setScalar(o.ns??.6);m.roughnessMap=tex('x_'+o.x+'_r',false,s);if(GREY.test(o.x))m.color.multiplyScalar(2)}
 if(o.xn){m.normalMap=tex('x_'+o.xn+'_n',false,o.xs||s);m.normalScale.setScalar(o.ns??.4)}if(o.xr)m.roughnessMap=tex('x_'+o.xr+'_r',false,s);
 if(o.m_){m.map=tex(name);m.normalMap=tex(name+'_n',false);m.roughnessMap=tex(name+'_r',false)}}
const mc={};
export function bakedMat(name,{pal='A',lm=null,lmKey='',col=false,shell=false}){const o={...(D[name]||{c:'#cccccc',r:.7}),...(PAL[pal]?.[name]||{})}; const pn=PAL[pal]?.[name];if(pn?.c&&!pn.t&&!pn.x&&D[name]?.t&&!/rug/.test(D[name].t))delete o.t;if(pn?.t)delete o.x;
  const key=[name,JSON.stringify(PAL[pal]?.[name]||0),lm?lmKey:'v',col,shell].join('|'); if(mc[key])return mc[key];
  const C=o.cc||o.sh?THREE.MeshPhysicalMaterial:THREE.MeshStandardMaterial; const m=mc[key]=new C({color:o.c||'#ffffff',roughness:o.r??.7,metalness:o.m||0,vertexColors:col}); m.name=name;
  scan(m,o,name);if(o.t)m.map=tex(o.t,true,o.s||1,!!o.f); if(o.n&&o.ns){m.normalMap=tex(o.n,false,o.z||1);m.normalScale.setScalar(o.ns)} if(o.cc){m.clearcoat=1;m.clearcoatRoughness=.03} if(o.sh){m.sheen=.5;m.sheenRoughness=.5;m.sheenColor.set(o.c).lerp(new THREE.Color('#fff'),.35)}
  if(o.op){m.transparent=true;m.opacity=o.op;m.depthWrite=false} if(o.d)m.side=THREE.DoubleSide; if(o.at){m.alphaTest=o.at;m.alphaToCoverage=true}
  m.envMap=probeTex;m.envMapIntensity=probeInt;probed.add(m); if(!lm&&o.x&&/^(fab_|leather|linen|cloth)/.test(name))m.userData.tri=o.s||1; bakedPatch(m,lm?'lm':'v',lm,shell); return m}
// --- unlit / special surfaces inside the building
const sp={}; const canv=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;return t};
const lin=(g,h,...s)=>{const l=g.createLinearGradient(0,0,0,h);s.forEach(([p,c])=>l.addColorStop(p,c));return l};
const skyline=(g,w,h,y,c,seed)=>{g.fillStyle=c;g.beginPath();g.moveTo(0,h);let x=0,r=seed;const q=()=>(r=(r*16807)%2147483647)/2147483647;while(x<w){const a=y-q()*h*.16,d=w*(.02+q()*.05);g.lineTo(x,a);g.lineTo(x+d,a);x+=d}g.lineTo(w,h);g.fill()};
export function special(name){if(sp[name])return sp[name]; let m;
  if(name==='emis'){m=new THREE.MeshBasicMaterial({color:'#ffdcae',side:THREE.DoubleSide});m.userData.lum=1.25;lampMats.push(m)}
  if(name==='fire'){m=new THREE.ShaderMaterial({transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,uniforms:{t:U.time},vertexShader:'varying float h;varying vec3 w;uniform float t;void main(){vec3 p=position;w=(modelMatrix*vec4(p,1.)).xyz;h=uv.y;p.x+=sin(t*9.+w.x*30.)*.018*h*8.;p.z+=cos(t*7.+w.z*30.)*.012*h*8.;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}',fragmentShader:'varying float h;varying vec3 w;uniform float t;void main(){float f=.75+.25*sin(t*11.+w.x*20.);gl_FragColor=vec4(vec3(3.2,1.1,.22)*f,.55);}'})}
  if(name==='screen')m=new THREE.MeshBasicMaterial({map:canv(256,144,(g,w,h)=>{g.fillStyle=lin(g,h,[0,'#1d3b52'],[1,'#8fb4bd']);g.fillRect(0,0,w,h);g.fillStyle='rgba(255,255,255,.85)';g.fillRect(14,14,90,8);for(let i=0;i<5;i++)g.fillRect(14,36+i*14,60+i*17%50,4);g.fillStyle='#e0a03a';for(let i=0;i<7;i++)g.fillRect(140+i*14,120-i*9%60,9,10+i*9%60)}),color:'#b9b9b9'});
  if(name==='screen2')m=new THREE.MeshBasicMaterial({color:'#8fd3ff'});
  if(name==='tv'||name==='cinema')m=new THREE.MeshBasicMaterial({map:canv(1024,576,(g,w,h)=>{g.fillStyle=lin(g,h,[0,'#22365e'],[.45,'#c96f54'],[.62,'#f3c27a'],[1,'#3a2430']);g.fillRect(0,0,w,h);g.fillStyle='#ffe9b8';g.beginPath();g.arc(w*.66,h*.5,44,0,7);g.fill();skyline(g,w,h,h*.66,'#6d4a5a',77);skyline(g,w,h,h*.78,'#3b2a3c',9);skyline(g,w,h,h*.92,'#171320',1234)}),color:name==='tv'?'#7d7d7d':'#dddddd'});
  if(name==='glassy')m=new THREE.MeshPhysicalMaterial({color:'#eef6f5',roughness:.02,metalness:0,transparent:true,opacity:.2,envMapIntensity:1.6,side:THREE.DoubleSide,depthWrite:false});
  if(name==='water'||name==='water2'){m=new THREE.MeshPhysicalMaterial({color:'#5fb3bd',roughness:.04,transparent:true,opacity:.5,normalMap:tex('water_n',false,name==='water'?3.4:1.2),depthWrite:false});m.normalScale.setScalar(.16);m.userData.water=1;m.emissive=new THREE.Color('#2fc4d6');m.emissiveIntensity=0;waters.push(m)}
  if(name==='mirror')m=new THREE.MeshStandardMaterial({color:'#e9ecec',roughness:.02,metalness:1});
  if(name==='carglass')m=new THREE.MeshStandardMaterial({color:'#0b0e11',roughness:.05});
  if(m){m.name=name;if(m.envMap!==undefined&&m.isMeshStandardMaterial){probed.add(m);m.envMap=probeTex}} return sp[name]=m}
export const waters=[];
// architectural glass: Fresnel reflections of the captured city, slight waviness, sun glint
export const glass=new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendEquation:THREE.AddEquation,uniforms:{uEnv:U.env,uInner:U.inner,uInside:U.inside,uGin:U.gin,uSun:U.sun,uSunCol:U.sunCol,uNight:U.night,uC:{value:new THREE.Vector3(18,15,-18)},uCutP:{value:new THREE.Vector4()}},
 vertexShader:'varying vec3 w,n;void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;n=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*p;}',
 fragmentShader:`uniform vec4 uCutP;varying vec3 w,n;uniform samplerCube uEnv,uInner;uniform float uInside,uNight,uGin;uniform vec3 uSun,uSunCol,uC;
 float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
 void main(){if(dot(uCutP.xyz,w)+uCutP.w<0.)discard;vec3 N=normalize(n),V=normalize(cameraPosition-w);if(dot(N,V)<0.)N=-N;
  vec2 cell=floor(vec2(abs(N.x)>.7?w.z:w.x,w.y)/vec2(1.28,3.6));N=normalize(N+(vec3(h(cell),h(cell+3.),h(cell+7.))-.5)*.012*(1.-uInside)+.0035*vec3(sin(w.y*2.1+w.x*1.7),sin(w.x*2.3+w.z*1.9),sin(w.y*1.7+w.z*2.2)));
  float c=max(dot(N,V),0.);float F=.075+.925*pow(1.-c,5.);vec3 R=reflect(-V,N);vec3 col;float tint;
  if(uInside>.5){col=textureLod(uInner,R,0.).rgb;F*=mix(.55,1.,uNight);tint=1.-uGin;}
  else{vec3 L=w-uC;float b=dot(R,L),q=b*b-dot(L,L)+90.*90.;vec3 P=L+R*(-b+sqrt(max(q,0.)));P.y=max(P.y,-14.);col=textureLod(uEnv,normalize(P),0.).rgb;F=min(1.,F*1.75);tint=mix(.34,.08,uNight);col+=uSunCol*pow(max(dot(R,uSun),0.),1800.)*9.;}
  gl_FragColor=vec4(col*F,F+tint*(1.-F));}`});
// ---------------------------------------------------------------- city
const CD={asphalt:{x:'asphalt',s:4,r:1,ns:.8},paving:{x:'paving',s:2.7,r:1,ns:.8},kerb:{x:'limestone',s:2,c:'#cfc9bd',r:1.2},grass:{x:'grass',s:3.2,r:1.4,ns:.8},granite:{x:'slabs',s:2.4,r:1,ns:.8},mark:{c:'#d9d7cf',r:.7},farground:{c:'#8f8674',r:1},fwall:{c:'#ffffff',r:.95,wd:1},fwallc:{c:'#ffffff',r:.95,wd:1},fstone:{x:'limestone',s:2.6,c:'#fbf3e2',r:1.3,ns:.8},limestone:{x:'limestone',s:3,c:'#fff8ea',r:1.3,ns:1.2,fl:1},granitew:{x:'ashlar',s:3.6,c:'#e4ddd0',r:1.5,ns:1.2,fl:1},fstonew:{x:'limestone',s:2,c:'#f1eadb',r:1.2,fl:1},fframe:{c:'#ffffff',r:.55},fdoor:{x:'walnut',s:1,r:.8,c:'#b9a08a'},ironb:{c:'#17191a',r:.5,m:.4},iron:{t:'iron',r:.5,m:.3,at:.35,d:1,f:1},rooftile:{x:'rooftile',s:.8,r:1,ns:1.1},roofflat:{x:'concrete',s:4,c:'#e6cdb8',r:1.2},acbox:{c:'#b9bdbf',r:.5,m:.4},awnc:{c:'#ffffff',r:.9,xn:'linen',s:.6,ns:.6},bark:{x:'bark',s:1,r:1,ns:1.2},teakc:{x:'teak',s:1,r:1},rattanc:{c:'#b88a55',r:.85},m_osetch:{m_:1,r:1},m_osettb:{m_:1,r:1},petal:{c:'#ffffff',r:.8,d:1},leafy:{c:'#4c6a31',r:1},slate:{c:'#2b3036',r:.4},gold:{c:'#d9a93c',r:.25,m:1,fl:1},bronzest:{c:'#4d5a4e',r:.5,m:.6,fl:1},concretew:{x:'concrete',s:3,c:'#e6e4dc',r:1.1},fglassd:{c:'#24303a',r:.08,m:.3},lake:{c:'#31504f',r:.06},sierra:{c:'#6f7f95',r:1},blackhole:{c:'#0a0a0b',r:1},alloy:{c:'#c9ccd0',r:.25,m:1},carpaint:{c:'#ffffff',r:.3,m:.3,cc:1},black:{c:'#111213',r:.6},chrome:{c:'#e4e4e4',r:.12,m:1},rubber:{c:'#131313',r:.9},plate:{c:'#f2f2ec',r:.6},taxired:{c:'#c4161c',r:.4},buspaint:{c:'#1a57b5',r:.3,cc:1},buswhite:{c:'#eef0f0',r:.4},leather:{c:'#1a1716',r:.6}};
const EM={lampglass:['#fff1d8',.55,7],headl:['#eef3f8',.5,9],taill:['#a01014',.35,3.2],taxisign:['#54e08a',.5,1.6],busled:['#ff9a2e',1.2,2],tl_r:['#ff2a1c',1.6,2.2],tl_a:['#5a3a0a',0,0],tl_g:['#22e07a',1.6,2.2],shop:['#ffd9a0',.0,1.35]};
export const emi=[]; const cm={};
export function cityMat(name,col=false){const key=name+col; if(cm[key])return cm[key]; let m;
  const o=CD[name];
  if(name==='metrosign')m=new THREE.MeshBasicMaterial({map:canv(256,256,(g,w)=>{g.fillStyle='#d3141b';g.fillRect(0,0,w,w);g.fillStyle='#fff';g.fillRect(0,78,w,100);g.fillStyle='#10419a';g.fillRect(0,86,w,84);g.fillStyle='#fff';g.font='700 56px sans-serif';g.textAlign='center';g.fillText('Metro',128,146)}),side:THREE.DoubleSide});
  else if(name==='inscr')m=new THREE.MeshStandardMaterial({map:canv(1024,216,(g,w,h)=>{g.fillStyle='#ddd4c3';g.fillRect(0,0,w,h);g.fillStyle='#6b5f4c';g.font='600 82px Marcellus, Georgia, serif';g.textAlign='center';g.fillText('REGE CAROLO III',w/2,92);g.fillText('ANNO MDCCLXXVIII',w/2,182)}),roughness:.85});
  else if(EM[name]&&name!=='shop'){const e=EM[name];m=new THREE.MeshStandardMaterial({color:e[0],emissive:e[0],roughness:.25});emi.push([m,e[1],e[2]]);if(/^tl_/.test(name)){m.onBeforeCompile=s=>{common(s,'','uniform vec2 uSig;');s.uniforms.uSig=U.sig;s.fragmentShader=s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>\nfloat go=abs(vWp.x)>abs(vWp.z)?uSig.x:uSig.y;totalEmissiveRadiance*=${name==='tl_g'?'go':name==='tl_r'?'(1.-go)':'0.'};`)};m.customProgramCacheKey=()=>name}}
  else if(/^fac|^patio/.test(name)||name==='towerglass'){m=new THREE.MeshStandardMaterial({map:tex(name,true,1,true),roughness:.9});facPatch(m,tex(name+'_m',false,1,true),name)}
  else if(name==='fglass'||name==='shop'){m=new THREE.MeshStandardMaterial({color:name==='shop'?'#2a2723':'#1a2024',roughness:.06,metalness:.1,envMapIntensity:1.5});winPatch(m,name==='shop')}
  else if(name==='carglass')m=new THREE.MeshStandardMaterial({color:'#0a0d10',roughness:.05,metalness:.2,envMapIntensity:1.6});
  else if(name==='leaves'){m=new THREE.MeshStandardMaterial({map:tex('x_leaf'),normalMap:tex('x_leaf_n',false),alphaTest:.42,side:THREE.DoubleSide,roughness:.62,alphaToCoverage:true,color:'#e9f0d0'});m.normalScale.setScalar(.45);leafPatch(m)}
  else{const C=o?.cc?THREE.MeshPhysicalMaterial:THREE.MeshStandardMaterial;const q=o||{c:'#b9b2a5',r:.8};m=new C({color:q.c||'#ffffff',roughness:q.r,metalness:q.m||0});scan(m,q,name);if(q.t)m.map=tex(q.t,true,q.s||1,!!q.f);if(q.n){m.normalMap=tex(q.n,false,q.z);m.normalScale.setScalar(q.ns)}if(q.cc){m.clearcoat=1;m.clearcoatRoughness=.04}if(q.d)m.side=THREE.DoubleSide;if(q.at){m.alphaTest=q.at;m.alphaToCoverage=true}nightPatch(m,q.fl?1:0,/asphalt|paving|grass|mark|granite$|farground|lake/.test(name),q.wd,name)}
  if(/mark|grass|granite$/.test(name)){m.polygonOffset=true;m.polygonOffsetFactor=-2;m.polygonOffsetUnits=name==='mark'?-8:-3}
  m.vertexColors=col;m.name=name;return cm[key]=m}
const common=(s,vs='',fs='')=>{Object.assign(s.uniforms,{uNight:U.night,uTime:U.time});s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vWp;varying float vHash;uniform float uTime;'+vs).replace('#include <project_vertex>',`#include <project_vertex>${WP}
 #ifdef USE_INSTANCING
 vHash=fract(sin(dot(instanceMatrix[3].xyz,vec3(12.98,78.23,37.7)))*43758.5);
 #else
 vHash=0.;
 #endif
`);s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vWp;varying float vHash;uniform float uNight,uTime;float hsh(vec3 p){return fract(sin(dot(p,vec3(12.98,78.23,37.7)))*43758.5);}'+fs)};
const NG=(fl,ground)=>`#include <lights_fragment_maps>
 {float o=${ground?'1.':'mix(.55,1.,smoothstep(0.,20.,vWp.y))'};iblIrradiance*=o;irradiance*=o;float g=exp(-max(vWp.y,0.)/${fl?'26.':'10.'});float dc=max(abs(vWp.x),abs(vWp.z));irradiance+=uNight*vec3(1.,.6,.28)*(${fl?'1.1*(.6-.4*normalize(inverseTransformDirection(geometryNormal,viewMatrix)).y)':ground?'.2':'.42'}*g+.03)*smoothstep(1500.,200.,dc);}`;
// plaster or brick on every neighbouring wall, projected from world space; rain streaks and soot towards the street
const WALL=`{vec3 wn=normalize(cross(dFdx(vWp),dFdy(vWp)));vec2 wu=abs(wn.x)>abs(wn.z)?vWp.zy:vWp.xy;float br=smoothstep(.10,.16,vTint.r-vTint.b)*step(vTint.g,vTint.r*.55);
 vec3 pl=texture2D(uPl,wu/3.1).rgb*2.,bk=texture2D(uBk,wu/1.6).rgb*2.;float hi=smoothstep(4.6,5.,vWp.y);vec3 d=mix(mix(vec3(1.),pl,.75),mix(vec3(1.),bk,.95),br*hi);float st=mn(vec2(wu.x*2.3,wu.y*.12)),lo=mn(wu*.33+7.);diffuseColor.rgb*=mix(vec3(1.),d,WM)*(1.-WM*(.16*st*st+.13*(1.-lo)))*(1.-.18*WM*exp(-max(vWp.y-.2,0.)/1.6));}`;
const wallU=s=>{s.uniforms.uPl={value:tex('x_plaster',true,1)};s.uniforms.uBk={value:tex('x_brick',true,1)}};
const TV='varying vec3 vTint;',TS=`vTint=vec3(1.);
 #ifdef USE_COLOR
 vTint*=color.rgb;
 #endif
 #ifdef USE_INSTANCING_COLOR
 vTint*=instanceColor.rgb;
 #endif
`;
function nightPatch(m,fl,ground,wd,name){m.onBeforeCompile=s=>{common(s,wd?TV:'',MAC+(wd?TV+'uniform sampler2D uPl,uBk;':''));if(wd){wallU(s);s.vertexShader=s.vertexShader.replace('#include <uv_vertex>','#include <uv_vertex>\n'+TS)}
  const g=name==='asphalt'?'float a=mac(vWp*.6),t=mn(vWp.xz*vec2(.21,.17)+3.);diffuseColor.rgb*=.74+.42*a+.12*smoothstep(.55,.75,t);':name==='grass'?'float a=mac(vWp*.8);diffuseColor.rgb*=mix(vec3(.72,.86,.60),vec3(1.22,1.10,.92),a);':ground&&!/mark|lake/.test(name)?'diffuseColor.rgb*=.80+.36*mac(vWp*.7);':/rooftile|stone|granite|roofflat/.test(name)?'diffuseColor.rgb*=.84+.30*mac(vWp*.8);':'';
  s.fragmentShader=s.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n'+(wd?WALL.replaceAll('WM','1.'):g)).replace('#include <lights_fragment_maps>',NG(fl,ground))};m.customProgramCacheKey=()=>'np'+fl+ground+(wd||0)+name}
// what is behind a neighbour's window: roller blind, curtains or a dark room (seed picks which)
const PANE=`vec3 pane(vec2 q,float h,float night){float a=fract(h*7.31),b=fract(h*13.7),c=fract(h*29.1);vec3 r=mix(vec3(.030,.032,.034),vec3(.085,.070,.055),smoothstep(.75,.1,q.y));float cu=step(.45,b)*smoothstep(.02,.0,abs(q.x-.5)-.5+.13+.12*c)*0.+step(.35,b)*(1.-smoothstep(.10+.14*c,.12+.14*c,min(q.x,1.-q.x)));vec3 cc=mix(vec3(.62,.58,.50),vec3(.74,.73,.70),c)*(.72+.28*sin(q.x*90.));r=mix(r,cc*.62,cu);float dr=a<.30?0.:a<.62?.22+.3*b:a<.85?.55+.2*b:.97;float bl=step(1.-dr,q.y);vec3 bc=mix(vec3(.60,.57,.50),vec3(.36,.40,.36),step(.7,c))*(.80+.20*step(.25,fract(q.y*34.)));return mix(r,bc*.75,bl);}
float shade(vec2 q,float h){float a=fract(h*7.31),b=fract(h*13.7);float dr=a<.30?0.:a<.62?.22+.3*b:a<.85?.55+.2*b:.97;return step(1.-dr,q.y);}`;
function winPatch(m,shop){m.onBeforeCompile=s=>{common(s,'varying vec3 vLo;','varying vec3 vLo;'+PANE);s.vertexShader=s.vertexShader.replace('#include <uv_vertex>','#include <uv_vertex>\nvLo=position;');s.fragmentShader=s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
 float on=${shop?'step(.12,vHash)':'step(.56,vHash)'};float v=fract(vHash*7.3);vec3 wc=mix(vec3(1.,.56,.24),vec3(1.,.80,.55),v);totalEmissiveRadiance+=wc*on*uNight*${shop?'1.5':'(.35+.7*v)'}*(.75+.25*sin(vWp.x*3.+vWp.y*2.));
 ${shop?'totalEmissiveRadiance+=vec3(.16,.12,.08)*(1.-uNight)*(.6+.4*sin(vWp.x*4.+vWp.z*4.));':`vec2 wq=vec2(clamp((vLo.x-.9)/1.3,0.,1.),clamp((vLo.z-.1)/2.55,0.,1.));wq=vec2(fract(wq.x*.999),wq.y);diffuseColor.rgb=pane(wq,vHash,uNight);float sd=shade(wq,vHash);totalEmissiveRadiance*=1.-.85*sd;`}`)};m.customProgramCacheKey=()=>'wp'+shop}
function facPatch(m,mask,name){m.onBeforeCompile=s=>{common(s,'varying vec2 vF;'+TV,MAC+PANE+TV+'varying vec2 vF;uniform sampler2D uMask,uPl,uBk;');wallU(s);s.uniforms.uMask={value:mask};s.vertexShader=s.vertexShader.replace('#include <uv_vertex>','#include <uv_vertex>\nvF=uv;'+TS);const rows=name==='towerglass'?'6.':/f$/.test(name)?'6.':'7.4';
 const far=/f$/.test(name),tw=name==='towerglass';
 // window cells: 4 bays; street strips have a 4.8 m ground floor below 3.4 m storeys (25.9 m high in total)
 const cell=name==='patio'?'vec2 wc=vF*2.;':tw?'vec2 wc=vec2(vF.x*8.,vF.y*6.);':far?'vec2 wc=vec2(vF.x*4.,vF.y*6.);':'vec2 wc=vec2(vF.x*4.,(fract(vF.y)*25.9-4.8)/3.4);';
 s.fragmentShader=s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>\nfloat gm=texture2D(uMask,vF).r;${cell}vec2 wf=fract(wc);float hh=hsh(floor(vec3(wc,3.))+floor(vWp/40.));float up=step(0.,wc.y);
 ${tw?'diffuseColor.rgb*=mix(1.,.55+.6*fract(hh*5.),gm);':`{${WALL.replaceAll('WM','(1.-gm)')}}vec2 wq=${name==='patio'?'vec2(clamp((wf.x-.18)/.64,0.,1.),clamp((wf.y-.27)/.46,0.,1.))':'vec2(clamp((wf.x-.29)/.42,0.,1.),clamp((wf.y-.05)/.74,0.,1.))'};diffuseColor.rgb=mix(diffuseColor.rgb,pane(wq,hh,uNight),gm*up);`}float sd=${tw?'0.':'shade(wq,hh)*up'};`)
 .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,mix(.07,.75,sd),gm);').replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
 totalEmissiveRadiance+=gm*(1.-.85*sd)*step(.6,hh)*uNight*mix(vec3(1.,.55,.22),vec3(1.,.82,.6),fract(hh*9.))*.8;`).replace('#include <lights_fragment_maps>',NG(0,false))};m.customProgramCacheKey=()=>'fp'+rows0(name)}
const rows0=n=>n==='patio'?'p':n==='towerglass'?'t':/f$/.test(n)?'f':'n';
function leafPatch(m){m.onBeforeCompile=s=>{common(s,'varying float vAo;','varying float vAo;uniform vec3 uSunL;');s.uniforms.uSunL=U.sunL;s.vertexShader=s.vertexShader.replace('#include <uv_vertex>','#include <uv_vertex>\nvAo=color.r*color.r;');s.vertexShader=s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nfloat ph=instanceMatrix[3].x+instanceMatrix[3].z;transformed.x+=sin(uTime*1.3+ph+position.y)*.035;transformed.z+=cos(uTime*1.1+ph+position.x)*.03;');
 s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_begin>',THREE.ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0','1.0')).replace('#include <lights_fragment_maps>',NG(0,false)).replace('#include <lights_fragment_end>',`#include <lights_fragment_end>\n#if NUM_DIR_LIGHTS>0\n{vec3 L=directionalLights[0].direction;float th=pow(max(dot(-L,normalize(vViewPosition)),0.),3.)*.9+.22;reflectedLight.directDiffuse+=diffuseColor.rgb*vec3(1.05,1.25,.35)*mix(vec3(dot(uSunL,vec3(.3,.6,.1))),uSunL,.35)*th*vAo;}\n#endif`)};m.customProgramCacheKey=()=>'leaf'}
