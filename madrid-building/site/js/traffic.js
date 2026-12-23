// Traffic on the roundabout, without any drawing code so it can be tested on its own (test/traffic.test.mjs).
// Every vehicle follows one fixed path. Who waits for whom is strictly ordered, which is what keeps it from locking up:
//   road out > outer ring lane > inner ring lane > entering. Nobody ever waits for someone of lower rank.
const TAU=Math.PI*2,FAR=590,RING=[23.2,26.2],SKIP=2.9;   // SKIP: closer than this sideways means "in my lane"
const ARM=[[1,0,[2.0,5.05]],[0,1,[2.2,2.2]],[-1,0,[2.0,5.05]],[0,-1,[2.2,2.2]]];
const clamp=(v,a,b)=>v<a?a:v>b?b:v,mod=(a,b)=>((a%b)+b)%b;
export const KINDS=[['sedan',4.68,17],['hatch',4.28,17],['suv',4.46,16],['mini',3.62,9],['taxi',4.68,19],['van',5.1,7],['bus',12,5],['moto',2.1,10]];
export const CYCLE=44,phase=t=>{const c=t%CYCLE;return{ew:c<18,ns:c>=22&&c<40}};
const at=(p,s)=>{const S=p.S;let a=0,b=S.length-1;while(b-a>1){const m=(a+b)>>1;S[m]<=s?a=m:b=m}const f=(s-S[a])/(S[b]-S[a]||1),A=p.P[a],B=p.P[b];return[A[0]+(B[0]-A[0])*f,A[1]+(B[1]-A[1])*f]};
// the western arm swings round the Cibeles fountain, 374 m away
function buildPaths(){const paths=[],bez=(P,a,b,c,d,n)=>{for(let i=1;i<=n;i++){const t=i/n,u=1-t;P.push([0,1].map(k=>u*u*u*a[k]+3*u*u*t*b[k]+3*u*t*t*c[k]+t*t*t*d[k]))}},off=(M,o,d)=>{if(M[0]<0)o+=Math.sign(o)*16*Math.exp(-(((d-374)/25)**2));return[M[0]*d-M[1]*o,M[1]*d+M[0]*o]};
 for(let a=0;a<4;a++)for(let q=1;q<=4;q++)for(let l=0;l<2;l++){const b=(a+q)%4;if(q===4&&(l||a%2))continue;if(q===1&&!l)continue;if(q===3&&l)continue;
  const A=ARM[a],B=ARM[b],r=RING[l],ta=a*Math.PI/2+.42,tb=b*Math.PI/2+(b<=a?TAU:0)-.42,cs=t=>[r*Math.cos(t),r*Math.sin(t)],tg=t=>[-Math.sin(t),Math.cos(t)],P=[off(A,A[2][l],FAR)];
  for(let d=FAR-3;d>44;d-=3)P.push(off(A,A[2][l],d));const e0=off(A,A[2][l],42),e1=cs(ta),g=tg(ta);P.push(e0);const stop=P.length-1;bez(P,e0,off(A,A[2][l],33),[e1[0]-g[0]*7,e1[1]-g[1]*7],e1,14);const i0=P.length-1;
  const n=Math.max(2,Math.round((tb-ta)/.05));for(let i=1;i<=n;i++)P.push(cs(ta+(tb-ta)*i/n));const i1=P.length-1,x0=cs(tb),h=tg(tb),x1=off(B,-B[2][l],42);bez(P,x0,[x0[0]+h[0]*7,x0[1]+h[1]*7],off(B,-B[2][l],33),x1,14);const i2=P.length-1;for(let d=45;d<=FAR;d+=3)P.push(off(B,-B[2][l],d));
  const S=[0];for(let i=1;i<P.length;i++)S.push(S[i-1]+Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]));const p={P,S,len:S.at(-1),a,b,l,q,ta,tb,r,stop:S[stop]-.5,in:S[i0],out:S[i1],end:S[i2],i:paths.length};
  // give-way line: last point before the front of the car would reach the outer ring lane
  let g0=S[stop];for(let s=S[stop];s<p.in;s+=.25){const w=at(p,s);if(Math.hypot(w[0],w[1])<RING[1]+2.6){g0=s;break}g0=s}p.gate=g0;paths.push(p)}
 // for a vehicle on path j at s, where does it stand on path i (or -1 if it is not in that lane)
 for(const p of paths){p.on=paths.map(q=>{const n=Math.ceil(q.len)+1,T=new Float32Array(n).fill(-1);if(q===p){for(let k=0;k<n;k++)T[k]=k;return T}
   for(let k=0;k<n;k++){const w=at(q,Math.min(k,q.len)),w2=at(q,Math.min(k+1,q.len)),w1=at(q,Math.max(0,Math.min(k+1,q.len)-1));let bd=1e9,bs=-1;for(let i=1;i<p.P.length;i++){const A=p.P[i-1],B=p.P[i],dx=B[0]-A[0],dy=B[1]-A[1],L=dx*dx+dy*dy,t=clamp(((w[0]-A[0])*dx+(w[1]-A[1])*dy)/L,0,1),d=Math.hypot(w[0]-A[0]-dx*t,w[1]-A[1]-dy*t);if(d<bd){const m=Math.sqrt(L);const c=((w2[0]-w1[0])*dx+(w2[1]-w1[1])*dy)/m;if(c>-.2){bd=d;bs=p.S[i-1]+m*t}}}if(bd<SKIP*.72)T[k]=bs}return T})}
 return paths}
export class Traffic{
 constructor(rnd,scale=1){this.rnd=rnd;this.t=0;this.paths=buildPaths();this.cars=[];this.done=0;this.rescued=0;
  for(const[k,len,n]of KINDS)for(let i=0;i<Math.round(n*scale);i++)this.cars.push({k,len,v:7,wait:0,vm:k==='bus'?9:10.5+rnd()*3.2,acc:k==='bus'?1.1:k==='moto'?2.6:1.5+rnd()*.7,hw:1.3+rnd()*.5,brake:0,p:-1,s:0,x:0,y:-900,dx:1,dy:0,hold:0});
  this.cars.sort(()=>rnd()-.5);
  for(const c of this.cars)for(let n=0;n<60;n++){const p=this.pick(c),s=n<40?20+rnd()*(p.stop-40):p.end+rnd()*(p.len-p.end-20);if(this.clear(p,s,c,c.len>9?16:9)){this.place(c,p,s);break}}
  for(const c of this.cars)if(c.p<0)c.hold=1+rnd()*20}
 pick(c){const L=this.paths,w=p=>({1:.8,2:2.2,3:.9,4:.12}[p.q])*(p.a%2?.62:1)*(p.b%2&&p.q===2?.7:1)*(c.k==='bus'&&!(p.l&&p.q<3)?0:1);let s=0;for(const p of L)s+=w(p);s*=this.rnd();for(const p of L){s-=w(p);if(s<=0)return p}return L[0]}
 clear(p,s,c,m){return this.cars.every(o=>{if(o===c||o.p<0)return true;const q=p.on[o.p][Math.round(o.s)];return q<0||Math.abs(q-s)>(o.len+c.len)/2+m})}
 place(c,p,s){c.p=p.i;c.s=s;c.v=Math.min(c.vm,8);c.wait=0;this.pose(c)}
 at(p,s){return at(p,s)}
 pose(c){const p=this.paths[c.p],h=c.len*.32,a=at(p,Math.max(0,c.s-h)),b=at(p,Math.min(p.len,c.s+h));c.x=(a[0]+b[0])/2;c.y=(a[1]+b[1])/2;const d=Math.hypot(b[0]-a[0],b[1]-a[1])||1;c.dx=(b[0]-a[0])/d;c.dy=(b[1]-a[1])/d;if(c.k==='bus'){const k=clamp((c.s-p.stop+6)/10,0,1)*clamp((p.end+8-c.s)/12,0,1),o=.75*k*k*(3-2*k);c.x+=c.dy*o;c.y-=c.dx*o}}   // buses swing out
 rank(c){const p=this.paths[c.p];return c.s>p.end?4:c.s>p.out?3.5:c.s+c.len/2>p.gate?(p.l?3:2):c.s+c.len/2>p.stop?1:0}
 // distance (along my path) to the back of whoever is in front of me
 ahead(c,p,front,look){let gap=1e3,vo=0;for(const o of this.cars){if(o===c||o.p<0||c.free>0&&o._r<=c._r&&o.p!==c.p)continue;const dx=o.x-c.x,dy=o.y-c.y,far=look+c.len/2+o.len;if(dx*dx+dy*dy>far*far)continue;
   // a bus needs the whole bend: in the ring nobody drives next to it on the inside
   if(o.k==='bus'&&!p.l&&this.paths[o.p].l&&front>p.stop-3&&c.s<p.end&&o._r>0&&o._r<4){const f=dx*c.dx+dy*c.dy,l=Math.abs(-dx*c.dy+dy*c.dx),al=o.dx*c.dx+o.dy*c.dy;if(f>-3.5&&f<look&&l<5.2&&al>.2){const g=Math.max(.1,f-o.len/2-c.len/2);if(g<gap){gap=g;vo=o.v}}}
   const T=p.on[o.p],h=o.len/2-.5;let g=1e3;
   for(const e of o.len>9?[-h,-h/2,0,h/2,h]:[-h,0,h]){const q=T[Math.max(0,Math.min(T.length-1,Math.round(o.s+e)))];if(q>c.s+.2&&q-c.s<look+20)g=Math.min(g,q-.5-front)}
   if(g>look||g>=gap)continue;
   if(o.p!==c.p){const U=this.paths[o.p].on[c.p],k=c.len/2-.5;let sees=false;for(const e of[-k,0,k]){const q=U[Math.max(0,Math.min(U.length-1,Math.round(c.s+e)))];if(q>o.s+.2){sees=true;break}}
    if(sees&&(g<3||o.wait>4&&c.wait>1)){const a=c._r,b=o._r;if(a>b||a===b&&(c.s-p.in>o.s-this.paths[o.p].in))continue}}
   gap=g;vo=o.v*Math.max(0,o.dx*c.dx+o.dy*c.dy)}return[gap,vo]}
 // is there room to join the ring at angle th? lanes: which ring lanes matter
 room(c,th,lanes,b,own){for(const o of this.cars){if(o===c||o.p<0)continue;const p=this.paths[o.p];if(!lanes.includes(p.l)||o._r<2||o.s>p.out+2)continue;let back=mod(th-Math.atan2(o.y,o.x),TAU);if(back>4.6)back-=TAU;const d=back*p.r-o.len/2,left=(p.tb-mod(Math.atan2(o.y,o.x)-p.ta,TAU)-p.ta)*p.r;
   if(left<back*p.r-1.5&&!(own&&p.b===b&&b%2))continue;            // it leaves the ring before it gets here
   if(back*p.r+o.len/2<-1.5)continue;if(d<3+Math.max(o.v,2.5)*(c.k==='bus'?3.2:2.35))return false}return true}
 step(dt){this.t+=dt;const{ew,ns}=phase(this.t),C=this.cars;this.sig={ew,ns};for(const c of C)if(c.p>=0)c._r=this.rank(c);
  for(const c of C){if(c.p<0){c.hold-=dt;if(c.hold<=0){const p=this.pick(c);if(this.clear(p,c.len*.5,c,12))this.place(c,p,c.len*.5);else c.hold=.5+this.rnd()}continue}
   if(c.free>0)c.free-=dt;const p=this.paths[c.p],front=c.s+c.len/2,look=12+c.v*3.2;let v0=c.vm;const inRing=front>p.stop+4&&c.s<p.out+12;if(inRing)v0=c.k==='bus'?5.2:6.8;else if(front<p.stop&&p.stop-front<30)v0=Math.min(v0,6.8+(p.stop-front)*.2);
   let[gap,vo]=this.ahead(c,p,front,look);const halt=d=>{if(d<gap){gap=Math.max(.05,d);vo=0}};
   const toStop=p.stop-front,green=p.a%2?ns:ew;if(toStop>-.3&&!green&&toStop>c.v*c.v/7-.5)halt(toStop+1.4);
   const g=p.gate-front;if(g>-.2&&g<14&&!c.go){if(g<7&&this.room(c,p.ta-.12,p.l?[1]:[0,1],-1))c.go=1;else halt(g+1.4)}if(front>p.gate+1)c.go=0;
   if(!p.l){const x=p.out-front+1.5;if(x>-.2&&x<12&&!c.ex){if(x<8&&this.room(c,p.tb+.16,[1],p.b,true))c.ex=1;else halt(x+1.4)}if(c.s>p.end)c.ex=0}
   // intelligent driver model: smooth start, smooth stop
   const want=1.6+c.v*c.hw+c.v*(c.v-vo)/(2*Math.sqrt(c.acc*2.6));let a=c.acc*(1-(c.v/v0)**4-(gap<900?(Math.max(1.6,want)/Math.max(gap,.1))**2:0));a=clamp(a,-7.5,c.acc);if(c.v>v0)a=Math.max(a,gap<900?a:-2);
   c.v=Math.max(0,c.v+a*dt);if(gap<.35)c.v=0;c.brake=a<-.8||c.v<.1&&gap<6?1:0;
   if(c.v<.15&&front>p.stop+1){c.wait+=dt;if(c.wait>26){c.go=c.ex=1;c.wait=0;c.free=5;this.rescued++}}else c.wait=0;
   c.s+=c.v*dt;if(c.s>p.len-1){c.p=-1;c.s=0;c.y=-900;c.x=0;c.go=c.ex=0;c.hold=.5+this.rnd()*6;this.done++;continue}this.pose(c)}}
}
