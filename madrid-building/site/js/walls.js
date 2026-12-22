// Structural models of four walls. Loads after CTE DB SE-AE (Madrid), steel S355, checks after EN 1993-1-1. Teaching model of an invented building.
import {solve,SEC} from './frame.js';
// T: width of floor that one wall carries (m), sp: pile spacing, front: width of the street front per core wall
export const GEO={truss:{T:6.5},core:{T:4.8,front:15,cp:1.3},cant:{T:3.25,pool:2.75},earth:{sp:2,H:4,K0:.5,gam:19,sur:10}};
export const LOAD={slab:3.5,finish:1.5,part:1.0,live:2,club:5,roof:5,facade:8,qb:.42};
export const ce=z=>{const T=[[3,1.3],[6,1.4],[9,1.7],[12,1.9],[15,2.1],[18,2.2],[24,2.4],[30,2.6]];if(z<=3)return 1.3;for(let i=1;i<T.length;i++)if(z<=T[i][0]){const[a,b]=[T[i-1],T[i]];return a[1]+(b[1]-a[1])*(z-a[0])/(b[0]-a[0])}return 2.6};
const builder=()=>{const nodes=[],members=[],sup={},P=[],loads=[],id={};const n=(x,y)=>{const k=x.toFixed(3)+','+y.toFixed(3);if(!(k in id)){id[k]=nodes.length;nodes.push([x,y])}return id[k]};
 return{nodes,members,sup,P,loads,n,mem(a,b,s,o={}){const m={i:n(...a),j:n(...b),s,...o};members.push(m);return m},fix(p,v){sup[n(...p)]=v},pt(p,x,y,label,kind){P.push({n:n(...p),x,y});loads.push({t:'p',at:p,x,y,label,kind})},
  line(m,g1,g2,label,kind){(m.q??=[]).push([0,g1,g2]);loads.push({t:'q',a:nodes[m.i],b:nodes[m.j],x:0,y1:g1,y2:g2,label,kind})}}};
// f: partial factors {G,Q,W,R}; k: slider positions {live,wind,pool}
const MODELS={
 truss(f,k){const B=builder(),z0=5,z1=9,g=LOAD.slab+LOAD.finish+LOAD.part,T=GEO.truss.T,X=[1.4,5.3,8.9,12.45,13.75,16.65,18.5,20.65,22.75,25,29.65],lev=[12.6,16.2,19.8,23.4,27,30.8];
  for(let i=0;i<X.length-1;i++){const h=X[i]>=18&&X[i]<22,t=B.mem([X[i],z1],[X[i+1],z1],h?'HEM 300':'HEB 300',{r:'Top chord'}),b=B.mem([X[i],z0],[X[i+1],z0],h||X[i]===8.9?'HEM 300':'HEB 300',{r:'Bottom chord'});B.line(t,-(f.G*g+f.Q*LOAD.live*k.live)*T,undefined,'Floor 2','floor');B.line(b,-(f.G*g+f.Q*LOAD.club*k.live)*T,undefined,'Club floor','floor')}
  const D=(a,b,s,r='Diagonal')=>B.mem(a,b,s,{r,pi:1,pj:1}),door=(a,b,h,s='HEB 260')=>{const z=z0+h;for(const x of[a,b]){B.mem([x,z0],[x,z],s,{r:'Post beside the door'});B.mem([x,z],[x,z1],s,{r:'Post beside the door'})}B.mem([a,z],[b,z],'HEB 260',{r:'Lintel'});D([a,z],[b,z1],'CHS 168.3x10','Brace over the door');D([a,z1],[b,z],'CHS 168.3x10','Brace over the door')};
  for(const x of X)if(![13.75,16.65,20.65,22.75].includes(x))B.mem([x,z0],[x,z1],[1.4,12.45,29.65].includes(x)?'HEB 300':'HEB 260',{r:'Post'});door(13.75,16.65,2.95);door(20.65,22.75,2.75,'HEM 300');
  D([1.4,z0],[5.3,z1],'HEM 300');D([5.3,z1],[8.9,z0],'CHS 168.3x10');D([8.9,z1],[12.45,z0],'HEM 300');D([12.45,z0],[13.75,z1],'CHS 168.3x10');D([16.65,z0],[18.5,z1],'CHS 193.7x10');D([18.5,z1],[20.65,z0],'HEM 300');D([22.75,z0],[25,z1],'HEB 300');D([25,z1],[29.65,z0],'HEB 300');
  const C=[1.4,5.3,8.9,12.45,18.5,25,29.65],nF=lev.length;C.forEach((x,i)=>{const w=((C[i+1]??x)-(C[i-1]??x))/2,N=w*T*((f.G*g+f.Q*LOAD.live*k.live)*(nF-1)+(f.G*(g+.8)+f.Q*LOAD.roof*k.live))+(i===0||i===C.length-1?f.G*LOAD.facade*T*nF:0);B.pt([x,z1],0,-N,'Column above','col')});
  for(const x of[1.4,12.45,20.65,29.65])B.fix([x,z0],[x===12.45?1:0,1,0]);return B},
 core(f,k){const B=builder(),y0=14.5,y1=21.65,Z=[-4,0,5,9,12.6,16.2,19.8,23.4,27,30.8],g=LOAD.slab+LOAD.finish+LOAD.part,T=GEO.core.T;const cs=i=>i<3?'HEM 300':i<5?'HEB 300':'HEB 260',bs=i=>i<4?'CHS 219.1x12.5':i<7?'CHS 193.7x10':'CHS 139.7x8';
  for(let i=0;i<Z.length-1;i++){const a=Z[i],b=Z[i+1],h=b-a,m=[(y0+y1)/2,(a+b)/2];for(const y of[y0,y1])B.mem([y,a],[y,b],cs(i),{r:'Column'});const e=B.mem([y0,b],[y1,b],'HEB 300',{r:'Floor beam'});B.line(e,-(f.G*g+f.Q*(i===8?LOAD.roof:LOAD.live)*k.live)*T,undefined,'Floor','floor');
   for(const p of[[y0,a],[y1,a],[y0,b],[y1,b]])B.mem(p,m,bs(i),{r:'Wind brace',pi:1})
   if(b>0){const H=(h+(Z[i+2]??b)-b)/2,W=f.W*k.wind*LOAD.qb*ce(b)*GEO.core.cp*GEO.core.front*H;B.pt([y0,b],W,0,'Wind','wind')}}
  B.fix([y0,-4],[1,1,0]);B.fix([y1,-4],[1,1,0]);B.fix([y1,0],[1,0,0]);return B},
 cant(f,k){const B=builder(),z=30.8,z0=27,g=LOAD.slab+2.5,T=GEO.cant.T,Y=[0,1.6,4.2,8.1,12,16.8,21.65];
  for(let i=0;i<Y.length-1;i++){const s=i<4?'HEB 400':'HEB 360',b=B.mem([Y[i],z],[Y[i+1],z],s,{r:i<2?'Cantilever beam':'Roof beam',Lcr:3});B.line(b,-(f.G*g+f.Q*LOAD.roof*k.live)*T,undefined,'Roof terrace','floor')}
  // rooftop pool: 45 cm of water and its shell, 2.75 m wide strip on this beam, from y 1.6 to 5.2 m
  const w=-f.G*(4.5*k.pool+2)*2.75;B.line(B.members[1],w,undefined,'Pool','water');B.pt([4.2,z],0,w*1,'','water');
  B.pt([0,z],0,-f.G*3*T,'Parapet','col');for(const y of[4.2,12,21.65]){B.mem([y,z0],[y,z],y===4.2?'HEB 300':'HEB 240',{r:'Column'});B.fix([y,z0],[1,1,0])}
  for(const y of[8.1,16.8]){B.mem([y,z0],[y,z],'HEB 200',{r:'Wall post',pi:1,pj:1});B.fix([y,z0],[1,1,0])}
  const D=(a,b)=>B.mem(a,b,'CHS 139.7x8',{r:'Wall brace',pi:1,pj:1});D([4.2,z0],[8.1,z]);D([16.8,z],[21.65,z0]);return B},
 // one steel pile of the basement wall, seen in cross-section (x = into the garage). The pile spans between the garage floor and the ground slab.
 earth(f,k){const B=builder(),{sp,H,K0,gam}=GEO.earth,sur=GEO.earth.sur*k.live,n=4;let prev=null;for(let i=0;i<n;i++){const a=-H+i*H/n,b=a+H/n,m=B.mem([.2,a],[.2,b],'HEB 220',{r:'Steel pile',Lcr:H});const p=z=>sp*(f.G*K0*gam*-z+f.Q*K0*sur);
    (m.q??=[]).push([0,0,0]);m.hx=[p(a),p(b)];B.loads.push({t:'h',a:[.2,a],b:[.2,b],w1:p(a),w2:p(b),label:'Earth pressure',kind:'earth'})}
  B.pt([.2,0],0,-sp*3*(f.G*6+f.Q*LOAD.live*k.live),'Ground slab','col');B.fix([.2,-H],[1,1,0]);B.fix([.2,0],[1,0,0]);return B}};
// horizontal, linearly varying loads (earth pressure) act along global x on a vertical member; steel weighs 78.5 kN/m3
const PRE={'Top chord':'T','Bottom chord':'B','Post':'P','Post beside the door':'P','Diagonal':'D','Brace over the door':'D','Lintel':'L','Column':'C','Floor beam':'F','Wind brace':'W','Cantilever beam':'R','Roof beam':'R','Wall post':'P','Wall brace':'D','Steel pile':'S'};
function prep(B,f,o){const no={};B.members.forEach((m,i)=>{if(m.hx)m.qh=m.hx;m.id=PRE[m.r]+(no[PRE[m.r]]=(no[PRE[m.r]]||0)+1);m.s0=m.s;if(o.sec?.[i])m.s=o.sec[i];if(o.off?.[i])m.off=true;else(m.q??=[]).push([0,-f.G*SEC[m.s].A*.00785])});return B}
export const ULS={truss:{G:1.35,Q:1.5,W:0},core:{G:1.35,Q:1.05,W:1.5},cant:{G:1.35,Q:1.5,W:0},earth:{G:1.35,Q:1.5,W:0}},SLS={G:1,Q:1,W:1};
// k: slider positions, o: {sec:{memberIndex:profile}, off:{memberIndex:true}}. Returns the design (ULS) result with the everyday (SLS) one in .sls
export function analyse(id,k,o={}){const kk={live:1,wind:1,pool:1,...k};const run=f=>{const B=prep(MODELS[id](f,kk),f,o);return{B,f,...solve(B)}};const u=run(ULS[id]);u.sls=run(SLS);u.id=id;u.k=kk;u.run=run;return u}
