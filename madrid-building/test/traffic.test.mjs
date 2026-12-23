// node test/traffic.test.mjs : an hour of traffic. It must keep moving, never lock up and hardly ever touch.
import {Traffic} from '../site/js/traffic.js';
let bad=0;const ok=(n,c,x='')=>{console.log(c?'ok  ':'FAIL',n,x);if(!c)bad++};
const hw=c=>c.k==='moto'?.4:c.k==='bus'?1.25:.9;
const hit=(a,b)=>{const dx=b.x-a.x,dy=b.y-a.y;if(dx*dx+dy*dy>170)return false;for(const[x,y]of[[a.dx,a.dy],[-a.dy,a.dx],[b.dx,b.dy],[-b.dy,b.dx]]){const r=c=>Math.abs(c.dx*x+c.dy*y)*c.len/2+Math.abs(-c.dy*x+c.dx*y)*hw(c);if(Math.abs(dx*x+dy*y)>r(a)+r(b)-.05)return false}return true};
const V=process.argv.includes('-v');
for(const seed of[1,2,3]){const rnd=(s=>()=>((s=(s*16807)%2147483647)-1)/2147483646)(seed*7919);const T=new Traffic(rnd),N=T.cars.length;let sum=0,n=0,low=9,touch=0,pairs=new Map(),stuck=0,q=0,qm=0,win=[];const t0=Date.now();
 for(let m=0;m<20*60;m++){for(let k=0;k<20;k++)T.step(.05);const L=T.cars.filter(c=>c.p>=0);let v=0;for(const c of L){v+=c.v;stuck=Math.max(stuck,c.wait)}v/=L.length;sum+=v;n++;win.push(v);if(win.length>60)win.shift();if(m>60)low=Math.min(low,win.reduce((a,b)=>a+b)/win.length);
  q=L.filter(c=>c.v<.5).length;qm=Math.max(qm,q);for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++)if(hit(L[i],L[j])){touch++;const a=L[i],b=L[j],key=[a,b].map(c=>`${T.paths[c.p].a}${T.paths[c.p].q}${T.paths[c.p].l}r${c._r}${c.k==='bus'?'B':''}`).sort().join('/');pairs.set(key,(pairs.get(key)||0)+1)}}
 console.log(`seed ${seed}: mean ${(sum/n*3.6).toFixed(0)} km/h, slowest minute ${(low*3.6).toFixed(0)} km/h, most standing ${qm}/${N}, longest wait in the ring ${stuck.toFixed(0)} s, trips ${T.done}, touching ${touch} car-seconds, rescued ${T.rescued}, ${Date.now()-t0} ms`);
 if(V)console.log([...pairs].sort((a,b)=>b[1]-a[1]).slice(0,12));
 ok('keeps moving',low*3.6>12);ok('nobody is stuck in the ring',stuck<30);ok('hardly ever touching',touch<20)}
console.log(bad?bad+' failed':'all passed');process.exit(bad?1:0);
