// node test/frame.test.mjs : checks the frame solver against closed-form solutions, then equilibrium of the four wall models
import {solve,E,SEC} from '../site/js/frame.js'; import {analyse} from '../site/js/walls.js';
let bad=0;const ok=(n,a,b,t=1e-3)=>{const e=Math.abs(a-b)/Math.max(1e-9,Math.abs(b),t);if(e>t){bad++;console.log('FAIL',n,a,b)}else console.log('ok  ',n,a.toPrecision(5))};
const s='HEB 300',EI=E*SEC[s].I*1e-8,L=6,w=20,P=50;
let r=solve({nodes:[[0,0],[L,0]],members:[{i:0,j:1,s,q:[[0,-w]]}],sup:{0:[1,1,0],1:[0,1,0]}}).members[0];ok('simple beam M',r.M(3),w*L*L/8);ok('simple beam V',r.V(0),w*L/2);ok('simple beam deflection',-r.defl(3)[1],5*w*L**4/384/EI);
r=solve({nodes:[[0,0],[L,0]],members:[{i:0,j:1,s,q:[[0,0,-w]]}],sup:{0:[1,1,0],1:[0,1,0]}}).members[0];ok('triangular load M max',r.M(L/Math.sqrt(3)),w*L*L/(9*Math.sqrt(3)));ok('triangular deflection',-r.defl(L*.5193)[1],.00652*w*L**4/EI,2e-3);
r=solve({nodes:[[0,0],[L,0]],members:[{i:0,j:1,s}],sup:{0:[1,1,1]},P:[{n:1,y:-P}]}).members[0];ok('cantilever M',r.M(0),-P*L);ok('cantilever tip',-r.defl(L)[1],P*L**3/3/EI);
r=solve({nodes:[[0,0],[L,0]],members:[{i:0,j:1,s,q:[[0,-w]]}],sup:{0:[1,1,1],1:[1,1,1]}}).members[0];ok('fixed beam end M',r.M(0),-w*L*L/12);ok('fixed beam mid',-r.defl(3)[1],w*L**4/384/EI);
r=solve({nodes:[[0,0],[L,0]],members:[{i:0,j:1,s,pj:1,q:[[0,-w]]}],sup:{0:[1,1,1],1:[1,1,0]}}).members[0];ok('propped beam, hinged end',r.M(0),-w*L*L/8);ok('hinge M',r.M(L)+1,1);ok('propped max deflection',-r.defl(L*.5785)[1],w*L**4/184.6/EI,2e-3);
r=solve({nodes:[[0,0],[3,4],[6,0]],members:[{i:0,j:1,s,pi:1,pj:1},{i:1,j:2,s,pi:1,pj:1},{i:0,j:2,s,pi:1,pj:1}],sup:{0:[1,1,0],2:[0,1,0]},P:[{n:1,y:-80}]}).members;ok('truss rafter N',r[0].maxN,-50);ok('truss tie N',r[2].maxN,30);
// portal frame, fixed feet, sway load: beam/column stiffness ratio k=1 (h=b, same I): foot moment = Ph/2 * (3k+1)/(6k+1)
r=solve({nodes:[[0,0],[0,5],[5,5],[5,0]],members:[{i:0,j:1,s},{i:1,j:2,s},{i:2,j:3,s}],sup:{0:[1,1,1],3:[1,1,1]},P:[{n:1,x:100}]});ok('portal sway foot moment',Math.abs(r.members[0].M(0)),100*5/2*4/7,1.5e-2);
for(const id of['truss','core','cant','earth']){const a=analyse(id,{}),B=a.B;let X=0,Y=0,Mz=0;for(const p of B.P){const[x,y]=B.nodes[p.n];X+=p.x||0;Y+=p.y||0;Mz+=x*(p.y||0)-y*(p.x||0)}
 for(const m of a.members){const[p,q]=[B.nodes[m.m.i],B.nodes[m.m.j]];for(let i=0;i<200;i++){const t=(i+.5)/200,w=(m.w1+(m.w2-m.w1)*t)*m.L/200,ax=m.px*m.L/200,x=p[0]+(q[0]-p[0])*t,y=p[1]+(q[1]-p[1])*t,fx=ax*m.c-w*m.s,fy=ax*m.s+w*m.c;X+=fx;Y+=fy;Mz+=x*fy-y*fx}}
 let RX=0,RY=0,RM=0;for(const s in a.react){const[x,y]=B.nodes[s],[f,g,m]=a.react[s];RX+=f;RY+=g;RM+=x*g-y*f+m}ok(id+' sum H',RX+1e3,1e3-X,1e-6);ok(id+' sum V',RY+1e3,1e3-Y,1e-6);ok(id+' sum M',RM+1e4,1e4-Mz,1e-5);
 // joints: member end forces and loads cancel
 let w=0;B.nodes.forEach((_,n)=>{if(B.sup[n])return;let x=0,y=0,m=0;for(const p of B.P)if(p.n===n){x+=p.x||0;y+=p.y||0}for(const e of a.members)for(const[end,sg]of[[0,1],[e.L,-1]])if((end?e.m.j:e.m.i)===n){const N=e.N(end)*sg,V=-e.V(end)*sg;x+=N*e.c-V*e.s;y+=N*e.s+V*e.c;m+=e.M(end)*sg}w=Math.max(w,Math.abs(x),Math.abs(y),Math.abs(m))});ok(id+' joint balance',w+1,1,1e-6);
 const mx=k=>a.members.reduce((p,q)=>Math.abs(q[k])>Math.abs(p[k])?q:p),d=Math.max(...a.sls.members.flatMap(m=>[0,.25,.5,.75,1].map(t=>Math.hypot(...m.defl(t*m.L)))));
 console.log(`== ${id}: N ${mx('maxN').maxN.toFixed(0)} (${mx('maxN').m.r}) V ${mx('maxV').maxV.toFixed(0)} (${mx('maxV').m.r}) M ${mx('maxM').maxM.toFixed(0)} (${mx('maxM').m.r}) use ${mx('use').use.toFixed(2)} (${mx('use').m.r} ${mx('use').m.s} ${B.nodes[mx('use').m.i]}) defl ${(d*1e3).toFixed(1)} mm, reactions`,Object.entries(a.react).map(([n,v])=>B.nodes[n]+': '+v.map(x=>x.toFixed(0))).join(' | '));
 if(process.argv[2]===id)a.members.forEach(m=>console.log(m.m.r,m.m.s,B.nodes[m.m.i],B.nodes[m.m.j],'N',m.maxN.toFixed(0),'V',m.maxV.toFixed(0),'M',m.maxM.toFixed(0),'use',m.use.toFixed(2)))}
console.log(bad?bad+' FAILED':'all passed');process.exit(bad?1:0);
