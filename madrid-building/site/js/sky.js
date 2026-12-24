// Sky: photographed skies (Poly Haven, CC0) drive the background, the reflections and the ambient light.
import * as THREE from 'three';
export const TIMES={
 day:{sun:[-.605,.613,.508],si:7.6,sc:'#ffefd9',gnd:[.30,.275,.24],uDay:1,tint:'#ffffff',lamp:.55,night:0,expOut:.98,expIn:2.1,fog:.92,disc:40,glass:.42,ei:1,ao:1},
 dusk:{sun:[-.86,.15,.44],si:4.6,sc:'#ff9148',gnd:[.10,.082,.078],uDay:.40,tint:'#ffcfae',lamp:.95,night:.5,expOut:1.0,expIn:1.45,fog:.62,disc:14,glass:.72,ei:1,ao:.9},
 night:{sun:[.45,.62,.60],si:.10,sc:'#9fb6e6',gnd:[.022,.016,.012],uDay:.018,tint:'#8ea6d8',lamp:1.32,night:1,expOut:2.1,expIn:1.3,fog:1.1,disc:0,glass:.95,ei:1,ao:.75}};
const G=`uniform sampler2D tS;uniform float mx,disc,night;uniform vec3 sun,sc,gnd,hz,fg;
vec3 sky(vec3 d,bool bg){float v=asin(clamp(d.y,-1.,1.))*.63661977;vec2 u=vec2(atan(d.z,d.x)*.15915494+.5,max(v,.012));vec3 c=textureLod(tS,u,0.).rgb;c=c*c*c*mx;
 float h=max(d.y,0.);c=mix(c,hz,.55*exp(-h*16.));c+=night*vec3(.085,.047,.022)*exp(-h*7.)*.42;
 float m=max(dot(d,sun),0.);if(bg)c+=sc*disc*smoothstep(.99990,.99997,m);if(disc>0.)c+=sc*(pow(m,900.)*1.2+pow(m,60.)*.10);
 if(bg)c=mix(c,fg,exp(-h*22.));          // the sky meets the haze of the far city without a seam
 if(d.y<0.)c=mix(bg?fg:mix(hz,gnd,.5),bg?fg:gnd,smoothstep(0.,-.08,d.y));return c;}`;
export class Sky{constructor(r){this.r=r;this.pm=new THREE.PMREMGenerator(r);this.u={tS:{value:null},mx:{value:1},disc:{value:0},night:{value:0},sun:{value:new THREE.Vector3()},sc:{value:new THREE.Color()},gnd:{value:new THREE.Vector3()},hz:{value:new THREE.Vector3()},fg:{value:new THREE.Vector3()}};
  this.small=new THREE.WebGLRenderTarget(1024,512,{type:THREE.HalfFloatType,depthBuffer:false});this.small.texture.mapping=THREE.EquirectangularReflectionMapping;
  this.mat=new THREE.ShaderMaterial({uniforms:this.u,fragmentShader:G+'varying vec2 vUv;void main(){float ph=(vUv.x-.5)*6.2831853,th=(vUv.y-.5)*3.14159265;gl_FragColor=vec4(sky(vec3(cos(th)*cos(ph),sin(th),cos(th)*sin(ph)),false),1.);}',vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}',depthTest:false,depthWrite:false});
  this.sc=new THREE.Scene();const q=new THREE.Mesh(new THREE.PlaneGeometry(2,2),this.mat);q.frustumCulled=false;this.sc.add(q);this.cam=new THREE.Camera();
  this.dome=new THREE.Mesh(new THREE.SphereGeometry(1,48,32),new THREE.ShaderMaterial({uniforms:this.u,side:THREE.BackSide,depthWrite:false,depthTest:false,vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*vec4(mat3(viewMatrix)*position*50.,1.);}',fragmentShader:G+'varying vec3 d;void main(){gl_FragColor=vec4(sky(normalize(d),true),1.);}'}));this.dome.frustumCulled=false;this.dome.renderOrder=-100}
 async load(base){this.info=await (await fetch(base+'sky.json')).json();const L=new THREE.TextureLoader();this.tx={};await Promise.all(Object.keys(this.info).map(async k=>{const t=await L.loadAsync(`${base}sky_${k}.webp`);t.colorSpace=THREE.NoColorSpace;t.wrapS=THREE.RepeatWrapping;t.generateMipmaps=false;t.minFilter=t.magFilter=THREE.LinearFilter;this.tx[k]=t}))}
 paint(t){const T=TIMES[t],u=this.u,I=this.info[t];for(const k in this.tx)if(k!==t)this.tx[k].dispose();   // only the sky in use stays on the graphics card
  u.tS.value=this.tx[t];u.mx.value=I.max;u.sun.value.set(...T.sun).normalize();u.sc.value.set(T.sc);u.gnd.value.set(...T.gnd);u.hz.value.set(...I.hor);u.night.value=T.night>.9?1:0;u.disc.value=T.disc;
  const f=I.hor.map((v,i)=>v*T.fog+(T.night>.9?[.036,.02,.009][i]:0));this.fog=f;u.fg.value.set(...f);
  this.r.setRenderTarget(this.small);this.r.render(this.sc,this.cam);this.r.setRenderTarget(null);this.env?.dispose();this.env=this.pm.fromEquirectangular(this.small.texture);return this.env.texture}}
