"""Walking pedestrians from the MakeHuman base mesh (CC0): shape targets, dressed by region, skinned walk cycle baked to frames."""
import numpy as np, json, sys, math, base64, fast_simplification
from scipy.spatial import cKDTree
from geo import hexc
A='assets/'; OUT=sys.argv[1]; NF=16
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
CH=[dict(sex='male',top='#27303d',bot='#1c1f26',shoe='#1a1512',skin='#d3a281',hair='#2a1d14',sl=1,ntri=1500),dict(sex='female',top='#b9a27c',bot='#23262b',shoe='#3a2a20',skin='#dfb393',hair='#5b3a22',sl=1,ntri=1500,coat=1,long=1),dict(sex='male',top='#e4e0d6',bot='#4c5a6e',shoe='#e8e6e0',skin='#c08a65',hair='#15110f',sl=0,ntri=1500),dict(sex='female',top='#a33b2c',bot='#a33b2c',shoe='#d9c9b0',skin='#e2b99b',hair='#1c1512',sl=0,ntri=1500,skirt=1,long=1),dict(sex='female',top='#eef0ee',bot='#3f5877',shoe='#f1f1ef',skin='#b87f5c',hair='#33211a',sl=0,ntri=1500),dict(sex='male',top='#5c6b52',bot='#a28f70',shoe='#4a3524',skin='#dcab8b',hair='#8a8580',sl=1,ntri=1500)]
out=[]
for ci,c in enumerate(CH):
    P=V0+target(f'caucasian-{c["sex"]}-young')+target(f'universal-{c["sex"]}-young-averagemuscle-averageweight'); s=1.0
    body=tris(['body']); used=np.unique(body); H=P[used,1].max()-P[used,1].min(); hgt={'male':1.78,'female':1.66}[c['sex']]; k=hgt/H; P=(P-[0,P[used,1].min(),0])*k; y=P[:,1]
    # region colours & cloth inflation
    N=np.zeros_like(P); n=np.cross(P[body[:,1]]-P[body[:,0]],P[body[:,2]]-P[body[:,0]]); [np.add.at(N,body[:,i],n) for i in range(3)]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    r=GW.argmax(1); neck=jp(P,'neck01')[1] if 'neck01' in bones else hgt*.84; wrist=jp(P,'wrist.L'); elbow=jp(P,'lowerarm01.L'); hipy=jp(P,'upperleg01.L')[1]; ank=jp(P,'foot.L')[1]
    col=np.tile(hexc(c['skin']),(len(P),1)); inf=np.zeros(len(P)); arm=np.isin(r,[9,10,11,12]); ax=np.abs(P[:,0]); waist=hipy+.09
    top=((y<neck+.015)&(y>waist)&~arm)|(arm&(ax<(wrist[0]-.015 if c['sl'] else elbow[0]-.06))); leg=(y<=waist)&~arm; shoe=(y<ank+.035)&~arm
    col[top]=hexc(c['top']); inf[top]=.016 if not c['sl'] else .024; col[leg]=hexc(c['bot']); inf[leg]=.014+.012*np.clip((hipy-y[leg])/hipy,0,1); col[shoe]=hexc(c['shoe']); inf[shoe]=.012
    if c.get('coat'): m=(y<=waist)&(y>hipy-.25)&~arm; col[m]=hexc(c['top']); inf[m]=.05
    if c.get('skirt'): m=(y<hipy-.42)&~shoe&~arm; col[m]=hexc(c['skin']); inf[m]=0
    hb=jp(P,'head'); hs=(r==2)&((y>hgt*.945)|((P[:,2]<hb[2]-.0)&(y>hgt*.885))); col[hs]=hexc(c['hair']); inf[hs]=.014
    P2=P+N*inf[:,None]; Fs=[body]; 
    F=np.concatenate(Fs)
    if c.get('long'): hf=tris(['helper-hair']); hv=np.unique(hf); col[hv]=hexc(c['hair']); GW[hv]=0; GW[hv,2]=1; F=np.r_[F,hf]
    if c.get('skirt'): sf=tris(['helper-skirt']); sv=np.unique(sf); keep=(y[sf].min(1)>hipy-.52); sf=sf[keep]; col[sv]=hexc(c['bot']); F=np.r_[F,sf]
    u,inv=np.unique(F,return_inverse=True); vv=P2[u]; ff=inv.reshape(-1,3); v2,f2=fast_simplification.simplify(vv.astype('f4'),ff.astype('i4'),target_count=c['ntri'],agg=3); v2=v2.astype(float); _,nn=cKDTree(vv).query(v2); cc=col[u][nn]; gw=GW[u][nn].copy()
    if c.get('skirt'): pass
    gw/=gw.sum(1,keepdims=True)+1e-9; J=dict(hip=jp(P,'root'),chest=jp(P,'spine03'),head=jp(P,'neck02') if 'neck02' in bones else jp(P,'head'))
    for S in 'LR': J['thigh'+S]=jp(P,'upperleg01.'+S); J['shin'+S]=jp(P,'lowerleg01.'+S); J['foot'+S]=jp(P,'foot.'+S); J['arm'+S]=jp(P,'upperarm01.'+S); J['fore'+S]=jp(P,'lowerarm01.'+S)
    a=J['foreL']-J['armL']; down=math.atan2(-a[1],a[0]); lower=math.radians(80)-down
    fr=[];nr=[]
    for q in range(NF):
        t=q/NF*2*math.pi; G={}
        def T(R,p,par=None): M=np.eye(4); M[:3,:3]=R; M[:3,3]=p-R@p; return (G[par]@M) if par else M
        bob=.018*math.cos(2*t); M=T(ry(.07*math.sin(t)),J['hip']); M[1,3]+=bob-.012; G['hip']=M; G['chest']=T(ry(-.16*math.sin(t))@rx(.03),J['chest'],'hip'); G['head']=T(ry(.08*math.sin(t)),J['head'],'chest')
        for S,ph in(('L',0),('R',math.pi)):
            th=.44*math.sin(t+ph)+.06; kn=.10+.95*max(0,math.sin(t+ph+math.pi*.42-math.pi*.0+.35))**2*(1 if True else 0) if False else .08+.85*max(0,math.cos(t+ph))**1.6; 
            G['thigh'+S]=T(rx(-th),J['thigh'+S],'hip'); G['shin'+S]=T(rx(kn),J['shin'+S],'thigh'+S); G['foot'+S]=T(rx(-.22*math.sin(t+ph)-.1*max(0,math.cos(t+ph))),J['foot'+S],'shin'+S)
            sg=1 if S=='L' else -1; G['arm'+S]=T(rx(.38*math.sin(t+ph))@rz(-sg*lower),J['arm'+S],'chest'); G['fore'+S]=T(rz(0)@rx(0) if False else ry(-sg*(.28+.12*math.sin(t+ph)))if False else np.eye(3),J['fore'+S],'arm'+S)
        Mx=np.stack([G[n] for n in RG]); Vh=np.c_[v2,np.ones(len(v2))]; D=np.einsum('vb,bij,vj->vi',gw,Mx,Vh)[:,:3]; n=np.cross(D[f2[:,1]]-D[f2[:,0]],D[f2[:,2]]-D[f2[:,0]]); Nn=np.zeros_like(D); [np.add.at(Nn,f2[:,i],n) for i in range(3)]; Nn/=np.linalg.norm(Nn,axis=1,keepdims=True)+1e-9
        D[:,1]-=min(D[:,1].min(),0) if False else D[:,1].min()*.7; fr.append(D);nr.append(Nn)
    fr=np.array(fr); nr=np.array(nr); b64=lambda a:base64.b64encode(a.tobytes()).decode(); print(ci,c['sex'],'verts',len(v2),'tris',len(f2),'bounds',fr.min((0,1)).round(2),fr.max((0,1)).round(2))
    out.append(dict(n=len(v2),pos=b64(np.round(fr*8000).astype('<i2')),nrm=b64(np.round(nr*127).astype('i1')),col=b64((np.clip(cc,0,1)*255).astype('u1')),idx=b64(f2.astype('<u2'))))
    if ci in(0,1,3,4): np.savez(f'{OUT}/_p{ci}.npz',V=fr,F=f2,C=cc,N=nr)
json.dump(dict(frames=NF,scale=1/8000,chars=out),open(f'{OUT}/people.json','w'))
