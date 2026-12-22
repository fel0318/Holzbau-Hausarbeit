// Plane frame solver (direct stiffness method, linear elastic, Euler-Bernoulli). Units: kN, m, kNm.
// N: tension positive. M: positive when the fibre on the member's local -y side is in tension. Local x runs i -> j, local y is 90 degrees to its left.
export const E=210e6,FY=355e3,GM=1.05;
// h,b,tw,tf in mm; A cm2, I cm4, W (plastic) cm3, iz cm (weak axis), Av cm2 (shear area); d,t for tubes
export const SEC={
 'HEB 200':{h:200,b:200,tw:9,tf:15,A:78.1,I:5696,W:642.5,iz:5.07,Av:24.83},
 'HEB 220':{h:220,b:220,tw:9.5,tf:16,A:91,I:8091,W:827,iz:5.59,Av:27.92},
 'HEB 240':{h:240,b:240,tw:10,tf:17,A:106,I:11260,W:1053,iz:6.08,Av:33.23},
 'HEB 260':{h:260,b:260,tw:10,tf:17.5,A:118.4,I:14920,W:1283,iz:6.58,Av:37.59},
 'HEB 300':{h:300,b:300,tw:11,tf:19,A:149.1,I:25170,W:1869,iz:7.58,Av:47.43},
 'HEB 360':{h:360,b:300,tw:12.5,tf:22.5,A:180.6,I:43190,W:2683,iz:7.49,Av:60.6},
 'HEB 400':{h:400,b:300,tw:13.5,tf:24,A:197.8,I:57680,W:3232,iz:7.4,Av:69.98},
 'HEB 500':{h:500,b:300,tw:14.5,tf:28,A:238.6,I:107200,W:4815,iz:7.27,Av:89.8},
 'HEM 300':{h:340,b:310,tw:21,tf:39,A:303.1,I:59200,W:4078,iz:8,Av:90.53},
 'CHS 139.7x8':{d:139.7,t:8,A:33.1,I:720,W:139,iz:4.66,Av:21.1},
 'CHS 168.3x10':{d:168.3,t:10,A:49.7,I:1564,W:251,iz:5.61,Av:31.6},
 'CHS 193.7x10':{d:193.7,t:10,A:57.7,I:2442,W:338,iz:6.5,Av:36.7},
 'CHS 219.1x12.5':{d:219.1,t:12.5,A:81.1,I:4345,W:534,iz:7.32,Av:51.6},
 'CHS 244.5x12.5':{d:244.5,t:12.5,A:91.1,I:6147,W:673,iz:8.21,Av:58}};
// model: nodes [[x,y]], members [{i,j,s,pi,pj,q:[[qx,qy1,qy2]] global loads per metre of member, Lcr}], sup {node:[ux,uy,rz]}, P [{n,x,y,m}]
export function solve(M){const nn=M.nodes.length,nd=nn*3,K=Array.from({length:nd},()=>new Float64Array(nd)),F=new Float64Array(nd);
 const mem=M.members.map(m=>{const[a,b]=[M.nodes[m.i],M.nodes[m.j]],dx=b[0]-a[0],dy=b[1]-a[1],L=Math.hypot(dx,dy),c=dx/L,s=dy/L,S=SEC[m.s],ko=m.off?1e-7:1,EA=E*S.A*1e-4*ko,EI=E*S.I*1e-8*ko;   // a beam taken out keeps its place but no stiffness
  // local loads: px uniform, w1..w2 linear along local y
  let px=0,w1=0,w2=0;for(const[gx,g1,g2=g1]of m.q||[]){const gm=(g1+g2)/2;px+=gx*c+gm*s;w1+=-gx*s+g1*c;w2+=-gx*s+g2*c}if(m.qh){w1+=-m.qh[0]*s;w2+=-m.qh[1]*s;px+=(m.qh[0]+m.qh[1])/2*c}
  const l2=L*L,k=[[EA/L,0,0,-EA/L,0,0],[0,12*EI/L**3,6*EI/l2,0,-12*EI/L**3,6*EI/l2],[0,6*EI/l2,4*EI/L,0,-6*EI/l2,2*EI/L],[-EA/L,0,0,EA/L,0,0],[0,-12*EI/L**3,-6*EI/l2,0,12*EI/L**3,-6*EI/l2],[0,6*EI/l2,2*EI/L,0,-6*EI/l2,4*EI/L]];
  const f=[px*L/2,L*(7*w1+3*w2)/20,l2*(3*w1+2*w2)/60,px*L/2,L*(3*w1+7*w2)/20,-l2*(2*w1+3*w2)/60];   // equivalent nodal loads
  const k0=k.map(r=>[...r]),f0=[...f];
  for(const[p,d]of[[m.pi,2],[m.pj,5]])if(p){const kd=k[d][d],rd=[...k[d]],cd=k.map(r=>r[d]),fd=f[d];if(Math.abs(kd)<1e-9)continue;for(let i=0;i<6;i++){for(let j=0;j<6;j++)k[i][j]-=cd[i]*rd[j]/kd;f[i]-=cd[i]*fd/kd}}
  const T=[[c,s,0],[-s,c,0],[0,0,1]],dof=[m.i*3,m.i*3+1,m.i*3+2,m.j*3,m.j*3+1,m.j*3+2],R=(i,j)=>(i<3)===(j<3)?T[i%3][j%3]:0;
  for(let a=0;a<6;a++){let fa=0;for(let i=0;i<6;i++)fa+=R(i,a)*f[i];F[dof[a]]+=fa;for(let b=0;b<6;b++){let v=0;for(let i=0;i<6;i++){const ra=R(i,a);if(ra)for(let j=0;j<6;j++)v+=ra*k[i][j]*R(j,b)}K[dof[a]][dof[b]]+=v}}
  return{m,L,c,s,S,EA,EI,px,w1,w2,k,f,k0,f0,dof,R}});
 for(const p of M.P||[]){F[p.n*3]+=p.x||0;F[p.n*3+1]+=p.y||0;F[p.n*3+2]+=p.m||0}
 const fix=new Uint8Array(nd);for(const n in M.sup)M.sup[n].forEach((v,i)=>{if(v)fix[n*3+i]=1});for(let i=0;i<nd;i++)if(!fix[i]&&Math.abs(K[i][i])<1e-6)fix[i]=1;   // rotation of an all-hinged joint
 const fr=[...Array(nd).keys()].filter(i=>!fix[i]),n=fr.length,A=fr.map(i=>{const r=new Float64Array(n+1);fr.forEach((j,k)=>r[k]=K[i][j]);r[n]=F[i];return r});
 for(let i=0;i<n;i++){let p=i;for(let r=i+1;r<n;r++)if(Math.abs(A[r][i])>Math.abs(A[p][i]))p=r;if(Math.abs(A[p][i])<1e-6)throw Error('mechanism at dof '+fr[i]);[A[i],A[p]]=[A[p],A[i]];for(let r=i+1;r<n;r++){const q=A[r][i]/A[i][i];if(q)for(let k=i;k<=n;k++)A[r][k]-=q*A[i][k]}}
 const u=new Float64Array(nd);for(let i=n-1;i>=0;i--){let v=A[i][n];for(let k=i+1;k<n;k++)v-=A[i][k]*u[fr[k]];u[fr[i]]=v/A[i][i]}
 const react={};for(const s in M.sup)react[s]=[0,1,2].map(i=>{const d=s*3+i;if(!M.sup[s][i])return 0;let v=-F[d];for(let j=0;j<nd;j++)v+=K[d][j]*u[j];return v});
 const out=mem.map(e=>{const ug=e.dof.map(d=>u[d]),d=[0,1,2,3,4,5].map(i=>{let v=0;for(let j=0;j<6;j++)v+=e.R(i,j)*ug[j];return v}),q=[0,1,2,3,4,5].map(i=>{let v=-e.f[i];for(let j=0;j<6;j++)v+=e.k[i][j]*d[j];return v});
  // real end rotations where the end is hinged
  const{L,EI,EA,px,w1,w2,m}=e;const a=4*EI/L,b=2*EI/L,rhs=i=>e.f0[i]-(e.k0[i][1]*d[1]+e.k0[i][4]*d[4]);if(m.pi&&m.pj){const r1=rhs(2),r2=rhs(5),D=a*a-b*b;d[2]=(a*r1-b*r2)/D;d[5]=(a*r2-b*r1)/D}else if(m.pi)d[2]=(rhs(2)-b*d[5])/a;else if(m.pj)d[5]=(rhs(5)-b*d[2])/a;
  const dw=w2-w1,N=x=>-q[0]-px*x,V=x=>q[1]+w1*x+dw*x*x/(2*L),Mo=x=>-q[2]+q[1]*x+w1*x*x/2+dw*x**3/(6*L);
  const defl=x=>{const t=x/L,h1=1-3*t*t+2*t**3,h2=L*(t-2*t*t+t**3),h3=3*t*t-2*t**3,h4=L*(t**3-t*t);const ax=d[0]+(d[3]-d[0])*t+px*x*(L-x)/(2*EA),v=h1*d[1]+h2*d[2]+h3*d[4]+h4*d[5]+(w1*x*x*(L-x)**2/24+dw*x*x*(L-x)**2*(2*L+x)/(120*L)*1)/EI;return[ax*e.c-v*e.s,ax*e.s+v*e.c]};
  // design check: section bending + axial (with buckling) and shear, EN 1993-1-1
  const S=e.S,n=24;let mN=0,mM=0,mV=0;for(let i=0;i<=n;i++){const x=L*i/n;if(Math.abs(N(x))>Math.abs(mN))mN=N(x);if(Math.abs(Mo(x))>Math.abs(mM))mM=Mo(x);if(Math.abs(V(x))>Math.abs(mV))mV=V(x)}
  const lam=(m.Lcr??L)/(S.iz*.01)/(93.9*.8136),al=S.d?.21:.49,ph=.5*(1+al*(lam-.2)+lam*lam),chi=mN<0?Math.min(1,1/(ph+Math.sqrt(ph*ph-lam*lam))):1,NpRd=S.A*1e-4*FY/GM,NRd=NpRd*chi,VRd=S.Av*1e-4*FY/Math.sqrt(3)/GM;
  // more than half the shear strength used: the web gives less to bending (EN 1993-1-1, 6.2.8)
  const nv=Math.abs(mV)/VRd,rho=nv>.5?Math.min(1,(2*nv-1)**2):0,Aw=S.d?0:(S.h-2*S.tf)*S.tw/100,Wv=S.d?S.W*(1-rho):S.W-rho*Aw*Aw/(4*S.tw/10),MRd=Wv*1e-6*FY/GM;
  const uN=Math.abs(mN)/NRd,uM=Math.abs(mM)/MRd,uV=nv,use=m.off?0:Math.max(uN+uM,uV),el=S.d?S.d/2e3:S.h/2e3;
  const sig=(x,y)=>(N(x)/S.A*1e4-Mo(x)*y/(S.I*1e-8))/1e3;   // N/mm2 at height y (m) above the axis, tension positive
  let mS=0,xS=0;for(let i=0;i<=n;i++)for(const y of[el,-el]){const v=sig(L*i/n,y);if(Math.abs(v)>Math.abs(mS)){mS=v;xS=L*i/n}}
  return{m,L,c:e.c,s:e.s,N,V,M:Mo,defl,maxN:mN,maxM:mM,maxV:mV,NRd,NpRd,MRd,VRd,chi,lam,rho,uN,uM,uV,use,sig,maxS:mS,xS,el,w1,w2,px}});
 return{members:out,u,react}}
