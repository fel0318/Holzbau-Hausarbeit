// Sky: painted once per time of day into an equirectangular target (drives background, reflections and ambient light).
import * as THREE from 'three';
export const TIMES={
 day:{sun:[-.50,.60,.62],si:5,sc:'#ffecd2',zen:[.26,.42,.78],mid:[.50,.64,.90],hor:[.80,.86,.95],gnd:[.42,.40,.37],cloud:[1.25,1.22,1.18],cshade:[.62,.68,.80],cov:.50,uDay:1,tint:'#fff4e4',lamp:.75,night:0,expOut:.98,expIn:2.5,fog:'#c3cfdf',disc:60,glass:.27,ei:1},
 dusk:{sun:[-.90,.17,.36],si:2.6,sc:'#ff9a55',zen:[.10,.15,.32],mid:[.34,.30,.40],hor:[1.0,.52,.26],gnd:[.16,.14,.14],cloud:[1.25,.62,.40],cshade:[.26,.23,.34],cov:.58,uDay:.42,tint:'#ffc6a0',lamp:.95,night:.55,expOut:.95,expIn:1.35,fog:'#a98c86',disc:26,glass:.75,ei:1},
 night:{sun:[.45,.62,.60],si:.16,sc:'#9fb6e6',zen:[.008,.012,.028],mid:[.014,.018,.036],hor:[.075,.056,.050],gnd:[.02,.018,.018],cloud:[.06,.05,.052],cshade:[.018,.018,.026],cov:.45,uDay:.022,tint:'#8ea6d8',lamp:1.1*1.2,night:1,expOut:1.9,expIn:1.35,fog:'#17151a',disc:0,glass:.95,ei:1}};
const fs=`precision highp float;varying vec2 vUv;uniform vec3 sun,zen,mid,hor,gnd,cloud,cshade,sc;uniform float cov,disc,night;
float h(vec3 p){p=fract(p*.3183+vec3(.1,.17,.13));p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){float a=.5,s=0.;for(int i=0;i<7;i++){s+=a*n(p);p=p*2.03+vec3(3.1,1.7,9.2);a*=.5;}return s;}
float dens(vec3 q){float w=fbm(q*.55+7.);return smoothstep(1.-cov,1.-cov+.26,fbm(q+w*1.6)+.10*(w-.5));}
void main(){float ph=(vUv.x-.5)*6.2831853,th=(vUv.y-.5)*3.14159265;vec3 d=vec3(cos(th)*cos(ph),sin(th),cos(th)*sin(ph));vec3 S=normalize(sun);float y=max(d.y,0.);
 vec3 c=mix(hor,mid,smoothstep(0.,.32,y));c=mix(c,zen,smoothstep(.2,.95,y));float m=max(dot(d,S),0.);
 if(disc>0.){float low=1.-smoothstep(.1,.6,S.y);c+=sc*(pow(m,6.)*.10+pow(m,48.)*.30+pow(m,600.)*1.6)*(.5+low*.9);c=mix(c,c*vec3(.62,.66,.86),low*.55*(1.-m)*smoothstep(.0,.4,y));}
 if(night>.9){vec3 q=floor(d*120.);float r=h(q);vec3 o=fract(d*120.)-.3-.4*vec3(fract(r*71.),fract(r*137.),fract(r*311.));c+=vec3(.85,.92,1.)*step(.988,r)*(1.-smoothstep(.05,.24,length(o)))*smoothstep(.12,.5,d.y)*.42*fract(r*913.);c+=vec3(.9,.94,1.)*smoothstep(.99985,.9999,m)*1.6+vec3(.10,.12,.18)*pow(m,220.);}
 if(d.y>.012){vec3 q=vec3(d.xz/(d.y+.13)*1.25,1.3);float k=dens(q);vec3 q2=q+vec3(S.xz*.16,.10);float sh=dens(q2)*.7+dens(q+vec3(S.xz*.34,.2))*.3;vec3 cc=mix(cloud,cshade,smoothstep(.1,1.,sh)*.85);cc+=sc*pow(m,10.)*(1.-sh)*.5*step(.01,disc);float f=smoothstep(.012,.17,d.y);
  float ci=smoothstep(.45,.9,fbm(vec3(d.x*7./(d.y+.35),d.z*2.4/(d.y+.35),4.)))*.35;c=mix(c,mix(c,cloud,.6),ci*f);c=mix(c,cc,k*f*.93);}
 if(disc>0.)c+=sc*disc*smoothstep(.99990,.99996,m);
 if(disc>0.&&disc<1.||night>.9){float l=dot(c,vec3(.3,.5,.2));c=mix(vec3(l),c,.62);}
 else if(disc>1.){float l=dot(c,vec3(.3,.5,.2));c=max(mix(vec3(l),c,1.22),0.)*(m>.9998?1.:.86);}
 if(d.y<0.)c=mix(hor*.75,gnd,smoothstep(0.,-.10,d.y));gl_FragColor=vec4(c,1.);}`;
export class Sky{constructor(r,max=4096){this.r=r;this.pm=new THREE.PMREMGenerator(r);this.u={};for(const k of['sun','zen','mid','hor','gnd','cloud','cshade','sc'])this.u[k]={value:new THREE.Vector3()};for(const k of['cov','disc','night'])this.u[k]={value:0};
  const big=Math.min(max,r.capabilities.maxTextureSize); this.rt=new THREE.WebGLRenderTarget(big,big/2,{type:THREE.HalfFloatType,depthBuffer:false,generateMipmaps:false,minFilter:THREE.LinearFilter});this.rt.texture.mapping=THREE.EquirectangularReflectionMapping;this.rt.texture.wrapS=THREE.RepeatWrapping;
  this.small=new THREE.WebGLRenderTarget(1024,512,{type:THREE.HalfFloatType,depthBuffer:false});this.small.texture.mapping=THREE.EquirectangularReflectionMapping;
  this.mat=new THREE.ShaderMaterial({uniforms:this.u,fragmentShader:fs,vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}',depthTest:false,depthWrite:false});
  this.sc=new THREE.Scene();const q=new THREE.Mesh(new THREE.PlaneGeometry(2,2),this.mat);q.frustumCulled=false;this.sc.add(q);this.cam=new THREE.Camera();
  this.dome=new THREE.Mesh(new THREE.SphereGeometry(1,48,32),new THREE.ShaderMaterial({uniforms:{t:{value:this.rt.texture}},side:THREE.BackSide,depthWrite:false,depthTest:false,vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*vec4(mat3(viewMatrix)*position*50.,1.);}',fragmentShader:'varying vec3 d;uniform sampler2D t;void main(){vec3 n=normalize(d);vec2 u=vec2(atan(n.z,n.x)*.15915494+.5,asin(clamp(n.y,-1.,1.))*.31830989+.5);gl_FragColor=vec4(textureLod(t,u,0.).rgb,1.);}'}));this.dome.frustumCulled=false;this.dome.renderOrder=-100}
 paint(t){const T=TIMES[t],u=this.u;for(const k of['sun','zen','mid','hor','gnd','cloud','cshade'])u[k].value.set(...T[k]);const c=new THREE.Color(T.sc);u.sc.value.set(c.r,c.g,c.b);u.cov.value=T.cov;u.night.value=T.night;
  u.disc.value=T.disc;this.r.setRenderTarget(this.rt);this.r.render(this.sc,this.cam);u.disc.value=T.disc?1e-4:0;this.r.setRenderTarget(this.small);this.r.render(this.sc,this.cam);this.r.setRenderTarget(null);
  this.env?.dispose();this.env=this.pm.fromEquirectangular(this.small.texture);return this.env.texture}}
