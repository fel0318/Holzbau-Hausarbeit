"""Walking pedestrians from the MakeHuman base mesh (CC0). Each one wears real layers: trousers or skirt, top, coat, shoes, hair are
separate shells draped over the body, so every seam is sharp. Skinned in the shader; the walk cycle is a small table of bone matrices."""
import numpy as np, json, sys, math, base64, fast_simplification
from scipy.spatial import cKDTree
from geo import hexc
A='assets/'; OUT=sys.argv[1]; NF=64
V=[];faces={};g=None
for l in open(A+'base.obj'):
    t=l.split()
    if not t: continue
    if t[0]=='v': V.append([float(x) for x in t[1:4]])
    elif t[0]=='g': g=t[1]
    elif t[0]=='f': faces.setdefault(g,[]).append([int(x.split('/')[0])-1 for x in t[1:]])
V0=np.array(V)
def tris(gs): 
    o=[]
    for g in gs:
        for f in faces[g]: o+=[(f[0],f[i],f[i+1]) for i in range(1,len(f)-1)]
    return np.array(o)
def target(n):
    d=np.zeros_like(V0)
    for l in open(A+n+'.target'):
        t=l.split()
        if len(t)==4 and t[0][0]!='#': d[int(t[0])]=[float(x) for x in t[1:]]
    return d
sk=json.load(open(A+'default.mhskel')); wt=json.load(open(A+'default_weights.mhw'))['weights']; bones=sk['bones']; JV=sk['joints']
order=[]; 
def visit(b):
    if b in order: return
    p=bones[b]['parent']; 
    if p: visit(p)
    order.append(b)
for b in bones: visit(b)
idx={b:i for i,b in enumerate(order)}; Wt=np.zeros((len(V0),len(order)),'f4')
for b,L in wt.items():
    if b in idx:
        for v,w in L: Wt[int(v),idx[b]]=w
def grp(b):  # collapse bones to a simple rig
    n=b.lower(); s='L' if n.endswith('.l') else 'R' if n.endswith('.r') else ''
    if n.startswith('upperleg'): return 'thigh'+s
    if n.startswith('lowerleg'): return 'shin'+s
    if n.startswith('foot') or n.startswith('toe'): return 'foot'+s
    if n.startswith(('upperarm',)): return 'arm'+s
    if n.startswith(('lowerarm','wrist','finger','metacarpal','hand')): return 'fore'+s
    if n.startswith(('head','neck','jaw','eye','tongue','oris','orbi','special','levator','risorius','temporalis','oculi','cheek')): return 'head'
    if n.startswith(('spine','clavicle','shoulder','breast')): return 'chest' if not n.startswith(('spine05','spine04')) else 'hip'
    return 'hip'
RG=['hip','chest','head','thighL','thighR','shinL','shinR','footL','footR','armL','armR','foreL','foreR']; GW=np.zeros((len(V0),13))
for b in order: GW[:,RG.index(grp(b))]+=Wt[:,idx[b]]
def jp(P,b,e='head'): return P[JV[bones[b][e]]].mean(0)
def rx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def rz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def ry(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])

from scipy.spatial import ConvexHull; from scipy.ndimage import gaussian_filter,maximum_filter1d
SKIN,TOP,BOT,SHOE,HAIR,COAT,BAG,DARK=range(8)
smooth=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def vn(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V); [np.add.at(N,F[:,i],n) for i in range(3)]; return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
def noise(p,f): return np.sin(p[:,0]*f+1.3*np.sin(p[:,1]*f*.7+.5))*np.sin(p[:,1]*f*1.1+p[:,2]*f*.9)
BODY=tris(['body'])
CH=[dict(sex='male',coat='jacket',fit=.088,hair='short'),dict(sex='female',coat='coat',fit=.062,hair='long'),dict(sex='male',sl=1,fit=.080,hair='short',pack=1),dict(sex='female',sl=1,skirt=.62,hair='long'),
 dict(sex='female',coat='jacket',fit=.088,hair='bun'),dict(sex='male',coat='coat',fit=.082,hair='short'),dict(sex='male',sl=0,fit=.092,hair='crop'),dict(sex='female',sl=1,fit=.070,hair='long',pack=1),dict(sex='female',coat='coat',skirt=.5,hair='bun'),dict(sex='male',sl=1,fit=.074,hair='crop')]
out=[]; rigs={}
for ci,c in enumerate(CH):
    P=V0+target(f'caucasian-{c["sex"]}-young')+target(f'universal-{c["sex"]}-young-averagemuscle-averageweight'); used=np.unique(BODY); hgt={'male':1.78,'female':1.66}[c['sex']]; P=(P-[0,P[used,1].min(),0])*hgt/np.ptp(P[used,1]); x,y,z=P.T; N=vn(P,BODY); ax=np.abs(x); r=GW.argmax(1); arm=np.isin(r,[9,10,11,12]); isb=np.zeros(len(P),bool); isb[used]=1
    J=dict(hip=jp(P,'root'),chest=jp(P,'spine03'),head=jp(P,'neck02')); 
    for S in 'LR': J['thigh'+S]=jp(P,'upperleg01.'+S); J['shin'+S]=jp(P,'lowerleg01.'+S); J['foot'+S]=jp(P,'foot.'+S); J['arm'+S]=jp(P,'upperarm01.'+S); J['fore'+S]=jp(P,'lowerarm01.'+S); J['wrist'+S]=jp(P,'wrist.'+S)
    neck=jp(P,'neck01')[1]; hipy=J['thighL'][1]; waist=hipy+.10; ank=J['footL'][1]; kny=J['shinL'][1]; eye=[P[np.unique(tris([f'helper-{s_}-eye']))].mean(0) for s_ in 'lr']; ey=eye[0][1]; ez=eye[0][2]
    # drape: outline of the trunk, held out over the waist the way cloth hangs
    trunk=isb&~arm&(y>hipy-.12)&(y<neck+.02)&(ax<.24); cz=z[trunk].mean(); nt,nh=36,44; yh=np.linspace(hipy-.12,neck+.02,nh); G=np.zeros((nh,nt)); th=np.arctan2(x,z-cz); rr=np.hypot(x,z-cz); iy=np.clip(((y-yh[0])/(yh[1]-yh[0])).round().astype(int),0,nh-1); it=((th+math.pi)/(2*math.pi)*nt).astype(int)%nt; np.maximum.at(G,(iy[trunk],it[trunk]),rr[trunk])
    for _ in range(12): G=np.where(G>0,G,np.maximum.reduce([np.roll(G,1,1),np.roll(G,-1,1),np.r_[G[1:],G[-1:]],np.r_[G[:1],G[:-1]]])*.995)
    hang=maximum_filter1d(G,11,axis=0)*.95; hang[nh-6:]=0; hang=gaussian_filter(np.maximum(G,hang),(1.6,1.0),mode=('nearest','wrap'))
    def outline(yy,tt): a=np.clip((yy-yh[0])/(yh[1]-yh[0]),0,nh-1.001); b=((tt+math.pi)/(2*math.pi)*nt-.5)%nt; i=a.astype(int); j=b.astype(int); u=a-i; v=b-j; j2=(j+1)%nt; return (hang[i,j]*(1-v)+hang[i,j2]*v)*(1-u)+(hang[i+1,j]*(1-v)+hang[i+1,j2]*v)*u
    def limb(q,A,B,C,R0,R1,t_min):   # tube of cloth around upper and lower limb: at least radius R, never tighter than the skin + t_min
        o=q.copy(); d1,d2=B-A,C-B; k=np.clip(((q-B)@d2)/(d2@d2),-1e9,1); low=k>0; t=np.where(low,.5+.5*k,.5*np.clip(((q-A)@d1)/(d1@d1),0,1)); cen=np.where(low[:,None],B+np.clip(k,0,1)[:,None]*d2,A+np.clip(((q-A)@d1)/(d1@d1),0,1)[:,None]*d1); v=q-cen; l=np.linalg.norm(v,axis=1)+1e-9; R=R0+(R1-R0)*t; f=smooth(0,.16,t); want=np.maximum(l+t_min,R*f); return cen+v/l[:,None]*want[:,None]
    parts=[]
    def shell(sel,Q,kind,n,col='#ffffff',flip=False,W=None):
        """faces whose corners are all selected -> its own mesh"""
        F=BODY[sel[BODY].all(1)]; u,inv=np.unique(F,return_inverse=True); parts.append([Q[u],inv.reshape(-1,3),GW[u] if W is None else W[u],kind,n,col])
    wr=np.where(x>0,J['wristL'][0],-J['wristR'][0]); el=np.where(x>0,J['foreL'][0],-J['foreR'][0]); long_=c.get('sl',1)
    # trousers
    if 'skirt' not in c:
        Q=P.copy(); leg=isb&~arm&(y<waist+.05)&(y>ank-.0)
        for S,sg in(('L',1),('R',-1)): m=leg&(x*sg>=0)&(y<hipy+.02); m2=m; Q[m2]=limb(P[m2],J['thigh'+S],J['shin'+S],J['foot'+S]-[0,.03,0],c['fit']+.012,c['fit'],.010)
        up=leg&(y>=hipy+.02); Q[up]+=N[up]*.012; b=smooth(hipy-.10,hipy+.02,y)[:,None]; m=leg&(y<hipy+.02); Q[m]=Q[m]*(1-b[m])+(P[m]+N[m]*.012)*b[m]
        fold=noise(P,34)*.004*smooth(kny+.1,ank,y)+noise(P,60)*.0025*np.exp(-((y-kny)/.07)**2)+noise(P,48)*.003*np.exp(-((y-hipy)/.06)**2); Q+=N*fold[:,None]; Q[leg&(y<ank+.05),1]-=.02; shell(leg,Q,BOT,1000)
    # top: shirt or jumper, sleeves as tubes
    def torso(hem,off,rs,sleeve,kind,n,openn=0):
        Q=P.copy(); t=isb&~arm&(y>hem)&(y<neck+(.024 if kind==COAT else .004+.012*(ci%3))); s_=smooth(neck-.02,neck-.16,y); R=np.maximum(rr+off,(outline(y,th)+off)*s_*smooth(.26,.19,ax)); Q[t,0]=(x*R/(rr+1e-9))[t]; Q[t,2]=(cz+(z-cz)*R/(rr+1e-9))[t]
        sh=t&(y>neck-.12); Q[sh]=Q[sh]*(1-smooth(.12,.02,neck-y[sh])[:,None])+(P[sh]+N[sh]*off)*smooth(.12,.02,neck-y[sh])[:,None]
        a=isb&arm&(ax<(wr-.012 if sleeve else el-.05)) 
        for S,sg in(('L',1),('R',-1)): m=a&(x*sg>0); L=limb(P[m],J['arm'+S],J['fore'+S],J['wrist'+S],rs+.010,rs,off*.7); w=smooth(0,.09,(ax-abs(J['arm'+S][0]))[m])[:,None]; Q[m]=L*w+(P[m]+N[m]*off)*(1-w)
        fold=noise(P,38)*.005*np.exp(-((ax-el)/.07)**2)*arm+noise(P,30)*.0045*smooth(neck-.2,hipy,y)*~arm+noise(P,44)*.004*np.exp(-((ax-.17)/.05)**2)*(y>neck-.25); fl=.016*smooth(hem+.09,hem,y)*t; fold=fold+fl; Q+=N*fold[:,None]; shell(t|a,Q,kind,n)
    ct=c.get('coat')
    if ct:
        torso(hipy-.045 if ct=='jacket' else hipy+.0,.028,.056,1,COAT,1500)
        # shirt or scarf showing in the collar
        m=isb&~arm&(y>neck-.075)&(y<neck+.034)&(ax<.10); Q=P+N*.007; shell(m,Q,TOP,200)
        for sg in(-1,1):     # lapels
            t=np.linspace(0,1,9); L=[]
            for q in t:
                yy=neck+.028-(.33 if ct=='coat' else .26)*q; a=sg*(.62-.56*q); R=float(np.interp(yy,yh,hang[:,int((a+math.pi)/(2*math.pi)*nt)%nt]))+.042; wdt=.055*math.sin(math.pi*min(1,.22+q*.8))+.006; p0=np.array([R*math.sin(a),yy,cz+R*math.cos(a)]); p1=np.array([R*math.sin(a+sg*wdt/R),yy+.012,cz+R*math.cos(a+sg*wdt/R)+.004]); L+=[p0,p1]
            F=np.array([f for i in range(8) for f in((2*i,2*i+1,2*i+3),(2*i,2*i+3,2*i+2))]); F=F if sg<0 else F[:,::-1]; w=np.zeros((18,13)); w[:,1]=1; parts.append([np.array(L),np.r_[F,F[:,::-1]],w,COAT,99,'#d8d8d8'])
    else: torso(hipy-(.02 if 'skirt' not in c else -.09),.015,.047 if long_ else .060,long_,TOP,1500)
    # skirts and coat tails: a tube that hangs from the hips and follows both legs
    def tube(y0,y1,off,flare,kind,rows,slit=0):
        n=40; a=np.linspace(-math.pi,math.pi,n,endpoint=False); ys=np.linspace(y0,y1,rows); V=[];Wt_=[]; H0=outline(np.full(n,max(y0,yh[0]+.01)),a); Hm=np.maximum(H0,outline(np.full(n,hipy-.02),a)*.99)
        for k,yy in enumerate(ys):
            t=(y0-yy)/(y0-y1); R=(H0*(1-smooth(0,.35,t))+Hm*smooth(0,.35,t))+off+flare*t+.012*t*np.sin(a*7+1.)+.006*t*np.sin(a*13); V.append(np.stack([R*np.sin(a),np.full(n,yy),cz+R*np.cos(a)*(1+.10*t)],1)); w=np.zeros((n,13)); lw=.80*smooth(0,.8,t); l=smooth(-.09,.09,V[-1][:,0]); w[:,3]=lw*l; w[:,4]=lw*(1-l); w[:,0]=1-lw; Wt_.append(w)
        V=np.concatenate(V); I=np.arange(n*rows).reshape(rows,n); q=np.stack([I[:-1],I[1:],np.roll(I[1:],-1,1),np.roll(I[:-1],-1,1)],-1).reshape(-1,4); F=np.r_[q[:,[0,1,2]],q[:,[0,2,3]]]; Vi=V-vn(V,F)*.006; F2=F[:,::-1]+len(V); parts.append([np.r_[V,Vi],np.r_[F,F2],np.concatenate(Wt_*2),kind,9999,'#ffffff'])
    if 'skirt' in c: tube(waist+.03,hipy-c['skirt']*.75,.022,.085,BOT,9)
    if ct=='coat': tube(hipy+.05,kny+.02,.034,.045,COAT,9)
    # belt line hidden, shoes as smooth hulls
    for S,sg in(('L',1),('R',-1)):
        m=isb&(x*sg>0)&(y<ank+.045)&~arm; q=P[m]; h=ConvexHull(q+0); F=h.simplices.copy(); cc_=q[h.vertices].mean(0); nn=np.cross(q[F[:,1]]-q[F[:,0]],q[F[:,2]]-q[F[:,0]]); fl=((q[F].mean(1)-cc_)*nn).sum(1)<0; F[fl]=F[fl][:,::-1]; V=q+N[m]*.010; V[:,1]=np.maximum(V[:,1],-.012); 
        for _ in range(1):   # finer
            E={}; Vl=list(V); 
            def mid(a,b):
                k=(min(a,b),max(a,b)); 
                if k not in E: E[k]=len(Vl); Vl.append((Vl[a]+Vl[b])/2)
                return E[k]
            F=np.array([t for a,b,d in F for t in((a,mid(a,b),mid(a,d)),(b,mid(b,d),mid(a,b)),(d,mid(a,d),mid(b,d)),(mid(a,b),mid(b,d),mid(a,d)))]); V=np.array(Vl)
        u,inv=np.unique(F,return_inverse=True); V=V[u]; F=inv.reshape(-1,3); w=np.zeros((len(V),13)); w[:,7 if S=='L' else 8]=1; low=V[:,1]<.016; parts.append([V,F,w,SHOE,190,np.where(low[:,None],hexc('#e9e6df' if ci%3 else '#2a2522')*np.ones(3),np.ones(3))])
    # skin that shows
    sk_=np.tile(hexc('#d6b49d'),(len(P),1)); mouth=P[JV['joint-mouth']].mean(0) if 'joint-mouth' in JV else np.array([0,ey-.072,ez+.02]); ld=np.hypot((x-0)/.024,(y-(ey-.073))/.0085); lips=(ld<1)&(z>ez); sk_[lips]=hexc('#b98a7e'); chk=np.exp(-(((ax-.036)/.02)**2+((y-(ey-.038))/.02)**2))*(z>ez-.01); sk_*=1-chk[:,None]*np.array([.0,.05,.05])*1.; sk_*=1-(np.exp(-(((ax-abs(eye[0][0]))/.017)**2+((y-ey)/.010)**2))*(z>ez-.02)*.28)[:,None]
    shell(isb&~arm&(y>neck-.03),P,SKIN,2100,sk_)
    hand=isb&arm&(ax>(wr-.035 if (long_ or ct) else el-.09)); shell(hand,P,SKIN,900 if (long_ or ct) else 1200,sk_)
    if 'skirt' in c: shell(isb&~arm&(y<hipy-.05)&(y>ank-.02),P+N*.002,DARK if ci%2 else SKIN,700,sk_ if not ci%2 else '#2a2628')
    # eyes and brows
    for k,s_ in enumerate('lr'):
        F=tris([f'helper-{s_}-eye']); u,inv=np.unique(F,return_inverse=True); V=P[u]; F=inv.reshape(-1,3); e=V.mean(0); d=np.hypot(V[:,0]-e[0],V[:,1]-e[1]); w=np.zeros((len(V),13)); w[:,2]=1; col=np.where((d<.0062)[:,None],hexc('#1d1510'),hexc('#d8d2cb')); parts.append([V,F,w,SKIN,140,col]); sg=np.sign(e[0]); t=np.linspace(0,1,7); hd=isb&(r==2)&(z>ez-.02); L=[]
        for q in t:
            px,py=e[0]+sg*(-.019+.043*q),ey+.0245+.0045*math.sin(q*2.6+.2)-.003*q; i=np.argmin(np.where(hd,np.hypot(x-px,y-py)*1.+0*z,9)); pz=z[i]+.0035-.0*q; hh=.0042*math.sin(math.pi*min(1,.3+q*.72))+.0008; L+=[(px,py-hh,pz),(px,py+hh,pz-.001)]
        F=np.array([f for i in range(6) for f in((2*i,2*i+2,2*i+3),(2*i,2*i+3,2*i+1))]); w=np.zeros((14,13)); w[:,2]=1; parts.append([np.array(L),np.r_[F,F[:,::-1]],w,HAIR,99,'#909090'])
    # hair: a cap with a real hairline, then length
    hb=J['head']; back=ez-.085; hl=ey+.058+.016*smooth(.03,.0,ax)-.03*smooth(.035,.07,ax); side=(z<ez-.030)&(y>ey-.012); nape=(z<ez-.095)&(y>ey-.075); st=c['hair']; cap=isb&(r==2)&(((y>hl)|side|nape))&(y>ey-.09); ear=(ax>.072)&(y<ey+.028)&(y>ey-.06)&(z>ez-.12)&(z<ez-.045); cap&=~ear; lift={'crop':.008,'short':.017,'long':.020,'bun':.013}[st]; H=smooth(ey+.03,ey+.13,y); lf=lift*(.45+.9*H)*(1+.35*noise(P,70)+.25*noise(P,130)); shell(cap,P+N*lf[:,None]+np.array([0,.0,.006])*H[:,None]*(z>ez-.05)[:,None]*(st=='short'),HAIR,900,np.repeat((.82+.25*(noise(P,150)*.5+.5))[:,None],3,1))
    if st=='bun':
        t=np.linspace(0,math.pi,9); u=np.linspace(0,2*math.pi,15); V=np.array([[(.036*math.sin(a)*math.cos(b),ey+.055+.034*math.sin(a)*math.sin(b),ez-.185-.030*math.cos(a)) for b in u] for a in t]).reshape(-1,3); I=np.arange(135).reshape(9,15); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); F=np.r_[q[:,[0,2,1]],q[:,[0,3,2]]]; w=np.zeros((135,13)); w[:,2]=1; V+=vn(V,F)*(.004*noise(V,140))[:,None]
        if ((vn(V,F)*(V-V.mean(0))).sum()<0): F=F[:,::-1]
        parts.append([V,F,w,HAIR,220,'#e8e8e8'])
    if st=='long':       # falls to the shoulder blades, open at the face
        n,m=26,11; An=np.linspace(math.radians(62),math.radians(298),n); Ln=.27 if ci%2 else .20; V=[]
        for k in range(m):
            t=k/(m-1); yy=ey+.075-t*(Ln+.075); 
            for a in An: 
                ba=.5-.5*math.cos(a); R=(.083+.022*ba)*(1+.12*math.sin(t*math.pi))+.012*t+.004*math.sin(a*17+t*3)+.003*math.sin(a*31); zz=ez-.088+R*math.cos(a)*(1.0+.1*t)-.012*t; xx=R*math.sin(a)*(.93+.12*t); V.append((xx,yy-(.03*ba*t)+.012*math.sin(a*9)*t*t,zz))
        V=np.array(V); I=np.arange(n*m).reshape(m,n); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); F=np.r_[q[:,[0,1,2]],q[:,[0,2,3]]]; N_=vn(V,F); F=F if (N_[:,2]*(V[:,2]-(ez-.088))+N_[:,0]*V[:,0]).sum()>0 else F[:,::-1]; w=np.zeros((len(V),13)); d=smooth(ey-.05,ey-.24,V[:,1]); w[:,2]=1-d*.8; w[:,1]=d*.8; g=np.tile((.8+.3*(np.sin(np.tile(An,m)*23)*.5+.5))[:,None],(1,3)); parts.append([np.r_[V,V-vn(V,F)*.008],np.r_[F,F[:,::-1]+len(V)],np.r_[w,w],HAIR,9999,np.r_[g,g*.6]])
    if c.get('pack'):       # backpack with straps
        Bk=float(np.interp(neck-.22,yh,hang[:,0])); u=np.linspace(0,2*math.pi,21); t=np.linspace(-1,1,11); se=lambda v,p:np.sign(v)*np.abs(v)**p; V=np.array([[(.145*se(math.cos(b),.5)*(1-q**6*.35),neck-.24+.215*q,cz-Bk-.085+.085*se(math.sin(b),.6)*(1-q**4*.55)) for b in u] for q in t]).reshape(-1,3); I=np.arange(231).reshape(11,21); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); F=np.r_[q[:,[0,2,1]],q[:,[0,3,2]]]; tc=len(V); V=np.r_[V,[(0,neck-.25-.215,cz-Bk-.085),(0,neck-.24+.22,cz-Bk-.085)]]; F=np.r_[F,[(tc,i+1,i) for i in range(20)],[(tc+1,210+i,211+i) for i in range(20)]]; F=F if (vn(V,F)*(V-V.mean(0))).sum()>0 else F[:,::-1]; w=np.zeros((len(V),13)); w[:,1]=1; parts.append([V,F,w,BAG,420,'#ffffff'])
        for sg in(-1,1):
            L=[]
            for q in np.linspace(0,1,12):
                a=math.pi*(1-q)*.0+0; yy=neck+.0-.30*abs(q*2-1)**1.6 if True else 0; fr_=1 if q<.5 else -1; xx=sg*(.095+.012*math.sin(q*math.pi)); m=isb&~arm&(np.abs(x-xx)<.02)&(np.abs(y-min(yy,neck-.015))<.03)&((z-cz)*fr_>-.0); zz=(z[m].max() if fr_>0 else z[m].min()) if m.any() else cz; yt=yy if m.any() else yy; L.append((xx,min(yy+.045*math.exp(-((q-.5)/.12)**2),neck+.055),zz+fr_*.040))
            L=np.array(L); L=gaussian_filter(L,(1.8,0),mode='nearest'); V=np.concatenate([L+[-.018,0,0],L+[.018,0,0]]); k=len(L); F=np.array([f for i in range(k-1) for f in((i,i+1,i+k+1),(i,i+k+1,i+k))]); w=np.zeros((len(V),13)); w[:,1]=1; parts.append([V,np.r_[F,F[:,::-1]],w,BAG,99,'#c8c8c8'])
    # two levels of detail
    lod=[]
    for q in(1.,.2):
        Ls=[[] for _ in range(6)]; o=0
        for V,F,w,kind,n,col in parts:
            C=np.tile(hexc(col),(len(V),1)) if isinstance(col,str) else np.asarray(col,float)[...,:3]
            if len(C)==len(P): sel_=cKDTree(P).query(V)[1] if kind==SKIN else cKDTree(P[used]).query(V)[1]; C=C[sel_ if kind==SKIN else used[sel_]]
            t=max(12,int(min(n,len(F))*q)); V=V.astype(float)
            if len(F)>t and not(n==99 and q==1): v2,f2=fast_simplification.simplify(V.astype('f4'),F.astype('i4'),target_count=t,agg=7); v2=v2.astype(float); nn=cKDTree(V).query(v2)[1]
            else: v2,f2,nn=V,F,np.arange(len(V))
            g=w[nn]; Nn=vn(v2,f2); ln=np.linalg.norm(Nn,axis=1)
            if (ln<.5).any(): Nn[ln<.5]=[0,0,1]
            if n==99: h=len(f2)//2; Nn=vn(v2,f2[:h]); f2=np.r_[f2[:h],f2[h:]+len(v2)]; v2=np.r_[v2,v2]; Nn=np.r_[Nn,-Nn]; g=np.r_[g,g]; nn=np.r_[nn,nn]
            top4=np.argsort(-g,1)[:,:4]; ww=np.take_along_axis(g,top4,1); ww/=ww.sum(1,keepdims=True)+1e-9; W8=np.round(ww*255).astype(int); W8[:,0]+=255-W8.sum(1)
            for a,b in zip(Ls,(v2,Nn,np.c_[np.clip(C[nn],0,1)*255,np.full(len(v2),kind)],top4,W8,f2+o)): a.append(b)
            o+=len(v2)
        lod.append([np.concatenate(a) for a in Ls])
    if c['sex'] not in rigs:      # bone matrices of one walk cycle
        fr=[]; a=J['foreL']-J['armL']; lower=math.radians(90)-math.atan2(-a[1],a[0])
        def rod(k,t): k=k/np.linalg.norm(k); K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+math.sin(t)*K+(1-math.cos(t))*K@K
        for q in range(NF):
            t=q/NF*2*math.pi; G={}
            def T(R,p,par=None): M=np.eye(4); M[:3,:3]=R; M[:3,3]=p-R@p; return (G[par]@M) if par else M
            M=T(ry(.09*math.sin(t))@rz(.025*math.cos(t)),J['hip']); M[1,3]+=.016*math.cos(2*t)-.014; M[0,3]+=.012*math.cos(t); G['hip']=M; G['chest']=T(ry(-.19*math.sin(t))@rx(.04)@rz(-.03*math.cos(t)),J['chest'],'hip'); G['head']=T(ry(.10*math.sin(t))@rx(-.03),J['head'],'chest')
            for S,ph in(('L',0),('R',math.pi)):
                th_=.42*math.sin(t+ph)+.07; kn=.07+.95*max(0,math.cos(t+ph))**1.7+.10*max(0,math.sin(t+ph-.9)); G['thigh'+S]=T(rx(-th_),J['thigh'+S],'hip'); G['shin'+S]=T(rx(kn),J['shin'+S],'thigh'+S); G['foot'+S]=T(rx(-.20*math.sin(t+ph)+.28*max(0,-math.sin(t+ph-.5))**2-.12*max(0,math.cos(t+ph))),J['foot'+S],'shin'+S)
                sg=1 if S=='L' else -1; G['arm'+S]=T(rx(.40*math.sin(t+ph)+.02)@rz(-sg*lower),J['arm'+S],'chest'); d=J['wrist'+S]-J['fore'+S]; G['fore'+S]=T(rz(-sg*.10)@rod(np.cross(d,[0,0,1.]),.30+.20*max(0,-math.sin(t+ph))),J['fore'+S],'arm'+S)
            fr.append(np.stack([G[n] for n in RG]))
        fr=np.array(fr); V,_,_,bi,bw,_=lod[1]; D=np.einsum('vk,qvkij,vj->qvi',bw/255.,fr[:,bi],np.c_[V,np.ones(len(V))]); fr[:,:,1,3]-=D[:,:,1].min(1)[:,None]*.85; rigs[c['sex']]=fr
    fr=rigs[c['sex']]; b64=lambda a:base64.b64encode(a.tobytes()).decode(); print(ci,c['sex'],[(len(L[0]),len(L[5])) for L in lod],flush=True)
    out.append(dict(rig=c['sex'],lod=[dict(n=len(V),pos=b64(np.round(V*16000).astype('<i2')),nrm=b64(np.round(n_*127).astype('i1')),col=b64(np.round(C).astype('u1')),bi=b64(bi.astype('u1')),bw=b64(bw.astype('u1')),idx=b64(F.astype('<u2'))) for V,n_,C,bi,bw,F in lod]))
    np.savez(f'{OUT}/_q{ci}.npz',V=lod[0][0],F=lod[0][5],C=lod[0][2],bi=lod[0][3],bw=lod[0][4],fr=fr)
json.dump(dict(frames=NF,scale=1/16000,rigs={k:b64(v[:,:,:3].astype('<f4')) for k,v in rigs.items()},chars=out),open(f'{OUT}/people.json','w'),separators=(',',':'))
