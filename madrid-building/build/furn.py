"""Furniture library. Every piece: origin = centre of footprint on floor, back towards +Y, front towards -Y."""
from geo import *
import glbread, fast_simplification, os
AS=os.environ.get('ASSETS','assets')
W=lambda *c:tuple(c)
BRASS,BLK='brass','black'
class B(Bucket):
    def __init__(s): super().__init__(); s.lights=[]; s.mirrors=[]
    def light(s,x,y,z,pw,size=.12,col=(1,.72,.45),kind='p',dz=-1):
        M=s.stack[-1]; p=M@[x,y,z,1]; s.lights.append(dict(p=p[:3],pw=pw,size=size,col=col,kind=kind))
    def P(s,x=0,y=0,z=0,r=0,sc=1): return s.push(x,y,z,r,sc)
# ---------- scanned / authored assets from Khronos glTF sample set (CC0 / CC-BY, credited on the page)
_k={}
def khr(name,tris,rename,skip=()):
    if name in _k: return _k[name]
    j,parts,_=glbread.load(f'{AS}/{name}/{name}.glb'); out=[]; tot=sum(len(p['F']) for p in parts if not any(q in (p['name'] or '') for q in skip)); 
    for p in parts:
        if any(q in (p['name'] or '') for q in skip): continue
        mn=j['materials'][p['mat']].get('name','') if p['mat']>=0 else ''; mat=next((v for k,v in rename if k in (mn or '')+'|'+(p['name'] or '')),None)
        if mat is None: continue
        V=p['V'][:,[0,2,1]]*[1,-1,1]; N=p['N'][:,[0,2,1]]*[1,-1,1] if p['N'] is not None else None; uv=p['uv'] if p['uv'] is not None else np.zeros((len(V),2)); F=p['F']; uv=uv*[1,1]
        want=int(len(F)*tris/tot) if tot>tris else len(F)
        if want<len(F)*.95 and len(F)>200:
            _,fi,inv=np.unique(np.round(V*2e4).astype(int),axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); Fw=inv[F]; Fw=Fw[(Fw[:,0]!=Fw[:,1])&(Fw[:,1]!=Fw[:,2])&(Fw[:,0]!=Fw[:,2])]
            uv=uv[fi]; V=V[fi]; F=Fw
            V2,F2=fast_simplification.simplify(V.astype('f4'),F.astype('i4'),target_count=max(want,60),agg=4)
            from scipy.spatial import cKDTree
            _,ix=cKDTree(V).query(V2); out.append((mat,V2.astype(float),smoothn(V2.astype(float),F2),uv[ix],F2)); continue
        out.append((mat,V,N if N is not None else smoothn(V,F),uv,F))
    lo=np.min([o[1].min(0) for o in out],0); hi=np.max([o[1].max(0) for o in out],0); c=np.array([(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]])
    _k[name]=[(m,V-c,N,uv,F) for m,V,N,uv,F in out]; return _k[name]
def putk(b,parts,col={}):
    for m,V,N,uv,F in parts: b.add(m,V,F,N,uv,col.get(m,'#ffffff'))
def k_leathersofa(b): putk(b,khr('SheenWoodLeatherSofa',99999,[('Fringe','k_fringe'),('Frame_Fabric','k_ffab'),('Frame','k_frame'),('Paisley','k_paisley'),('Stripe','k_stripe'),('Brown','k_brown')]))
def k_glam(b,m='fab_sofa'): putk(b,khr('GlamVelvetSofa',4200,[('legs','black'),('fabric',m),('feet','brass')]))
def k_sheenchair(b,m='fab_a'): putk(b,khr('SheenChair',5200,[('fabric',m),('wood','wood'),('metal','brass')]))
def k_plant(b): putk(b,khr('DiffuseTransmissionPlant',9000,[('dirt','k_pot'),('pot','k_pot'),('leaves','k_leaf')],skip=('firefly',)))
def k_flowers(b): putk(b,khr('GlassVaseFlowers',5200,[('Flowers1','k_flower'),('Flowers2','k_flower'),('GlassAlpha','glassy')],skip=('GlassTransmission',)))
def k_lamp(b): putk(b,khr('LightsPunctualLamp',6000,[('','k_lamp')]))
def k_chess(b):
    putk(b,khr('ABeautifulGame',9000,[('Chessboard','k_board'),('White','k_cw'),('Black','k_cb')]))
_sc=None
def scan(b,name,x=0,y=0,z=0,r=0,sc=1,col=None):
    """scanned Poly Haven model prepared by models.py; col tints one material"""
    global _sc
    if _sc is None:
        d=np.load(os.environ.get('MODELS','models.npz')); _sc={}
        for k in d.files: n,i,m,a=k.split('.'); _sc.setdefault(n,{}).setdefault((int(i),m),{})[a]=d[k].astype(float if a!='F' else int)
    b.push(x,y,z,r,sc)
    for (i,m),p in _sc[name].items(): b.add(m,p['V'],p['F'],p['N'],p['U'],(col or {}).get(m,'#ffffff'))
    b.pop()
_so=None
def _soft0():
    global _so
    if _so is None: q=np.load(os.environ.get('SOFTS',os.path.join(os.path.dirname(os.environ.get('MODELS','models.npz')) or '.','softs.npz'))); _so={a:q[a] for a in q.files}; _so['n']=0
def soft(b,k,m,cx,cy,cz,w,d,h,rx=0,ry=0,rz=0,col='#ffffff',uvs=1.):
    """simulated cushion or pillow from softs.py, brought to size; every call takes the next variant and turns it"""
    _soft0()
    _so['n']+=1; i=_so['n']; n=f'{k}{i%3}'; V=_so[n+'.V'].astype(float); F=_so[n+'.F']; U=_so[n+'.U'].astype(float)
    if k=='pillow' and i%2: V=np.stack([-V[:,1],V[:,0],V[:,2]],1)      # a quarter turn
    e=np.ptp(V,0); V=(V-(V.max(0)+V.min(0))/2)/e*[w,d,h]; b.add(m,V@eul(rx,ry,rz).T+[cx,cy,cz],F,'s',U*[w,d]*uvs,col)
# ---------- seating
def legs(b,w,d,h,r=.018,mat=BLK,inset=.06,splay=0):
    for sx in(-1,1):
        for sy in(-1,1): b.rod(mat,(sx*(w/2-inset+splay),sy*(d/2-inset+splay),0),(sx*(w/2-inset),sy*(d/2-inset),h),r,8)
def sofa(b,w=2.6,d=.98,seats=3,m='fab_sofa',chaise=0,arms=(1,1),pil=('fab_a','fab_b')):
    b.box(m,-w/2,-d/2+.02,.12,w,d-.02,.2,r=.04,seg=2); b.box(m,-w/2,d/2-.22,.14,w,.22,.6,r=.07,seg=3)
    a=.2
    for i,sx in enumerate((-1,1)):
        if arms[i]: b.box(m,-w/2 if sx<0 else w/2-a,-d/2,.12,a,d,.34,r=.045,seg=3); soft(b,'seat',m,sx*(w/2-a/2),-.005,.50,a*1.06,d*1.0,.15)
    x0=-w/2+a*arms[0]; x1=w/2-a*arms[1]; cw=(x1-x0)/seats
    for i in range(seats):
        c=x0+cw*(i+.5); ex=chaise if chaise and i==seats-1 else 0
        soft(b,'seat',m,c,-.12-ex/2,.405,cw*1.005,d-.22+ex,.215); soft(b,'seat',m,c,d/2-.33,.66,cw*.985,.50,.235,rx=76)
        if ex: b.box(m,c-cw/2,-d/2-ex,.12,cw,ex+.05,.2,r=.04,seg=2)
    for i in range(len(pil)):
        sx=-1 if i%2==0 else 1; soft(b,'pillow',pil[i],sx*(w/2-a-.25-(i//2)*.3),d/2-.47,.73,.50,.50,.20,rx=64,rz=sx*-14)
    for sx in(-1,1):
        for sy in(-1,1): b.box(BLK,sx*(w/2-.12)-.03,sy*(d/2-.12)-.03,0,.06,.06,.13)
def armchair(b,m=None,swivel=True):
    """leather lounge chair, mid-century chair or an upholstered one in the given fabric"""
    if m=='leatherc': return scan(b,'armc',sc=.94)
    if m in(None,'fab_b'): return scan(b,'lounge',sc=.86)
    k_sheenchair(b,m)
def armchair_old(b,m='fab_a',swivel=True):
    pts=arc(0,0,.4,-20,200,18); t=.11
    o=np.array(pts); inn=np.array(arc(0,0,.29,-20,200,18)); hh=np.linspace(0,1,18); hh=.34+.3*np.sin(hh*math.pi)**.7
    prof=[]; k=9
    for j in range(k+1):
        a=j/k*math.pi*2; prof.append((.345+.06*math.cos(a),a))
    V=np.zeros((18,k*2+1,3))
    for i in range(18):
        a=math.radians(-20+220*i/17); H=hh[i]
        for j in range(k*2+1):
            q=j/(k*2)*2*math.pi; rr=.345+.065*np.sign(math.cos(q))*abs(math.cos(q))**.6; z=.2+H/2+ (H/2)*np.sign(math.sin(q))*abs(math.sin(q))**.35
            V[i,j]=[rr*math.cos(a),rr*math.sin(a),z]
    b.sheet(m,V[:,::-1]); 
    for i in(0,17):
        ring=V[i,:-1]; c=ring.mean(0); n=len(ring); P=np.r_[ring,[c]]; f=np.stack([np.arange(n),(np.arange(n)+1)%n,np.full(n,n)],-1); 
        a=math.radians(-20+220*i/17); T=np.array([-math.sin(a),math.cos(a),0])*(1 if i else -1); nn=np.cross(P[1]-P[0],c-P[0]); f=f if nn@T>0 else f[:,::-1]; b.add(m,P,f,np.tile(T,(n+1,1)))
    b.cushion(m,0,-.05,.36,.62,.66,.2,n=10,p=5); b.cushion('fab_b',0,.2,.56,.44,.34,.13,n=8,rx=70)
    b.cyl(BRASS,0,0,0,.26,.025,24,bev=.006); b.cyl(BRASS,0,0,.02,.03,.2,10)
def dchair(b,m='fab_c',wood='wood'):
    if wood=='teak': return scan(b,'chair')
    for sx in(-1,1):
        b.rod(wood,(sx*.23,-.24,0),(sx*.2,-.2,.44),.016); b.tube(wood,[(sx*.23,.27,0),(sx*.2,.22,.44),(sx*.21,.27,.82)],.016)
    b.cushion(m,0,-.01,.46,.48,.48,.09,n=8,p=6,crown=.2)
    t=np.linspace(-1,1,9); V=np.zeros((9,5,3))
    for i,a in enumerate(t):
        for j in range(5): V[i,j]=[a*.23,.25+.02*j/4-.05*a*a,.58+.27*j/4]
    b.sheet(m,V); b.sheet(m,(V+[0,.035,0])[::-1]); b.tube(m,[tuple(v+[0,.017,0]) for v in V[:,4]],.02,8); b.tube(m,[tuple(v+[0,.017,0]) for v in V[:,0]],.02,8)
def stool(b,m='fab_c',h=.66):
    b.cyl(BRASS,0,0,0,.2,.015,20,bev=.004); b.cyl(BRASS,0,0,.01,.022,h-.05,10); b.tube(BRASS,arc3(0,0,.22,.15,0,360,20),.009,6)
    b.lathe(m,0,0,h-.06,[(0,0),(.17,0),(.2,.02),(.205,.05),(.19,.085),(.12,.095),(0,.095)],20)
    V=np.zeros((13,4,3))
    for i,a in enumerate(np.radians(np.linspace(20,160,13))):
        for j in range(4): V[i,j]=[.2*math.cos(a),.2*math.sin(a),h+.03+.2*j/3*math.sin(a)**.5]
    b.sheet(m,V[::-1],two=True)
def arc3(cx,cy,z,r,a0,a1,n): return [(x,y,z) for x,y in arc(cx,cy,r,a0,a1,n)]
def bench(b,w=1.4,m='fab_a'): b.cushion(m,0,0,.42,w,.42,.14,n=10,p=8); legs(b,w,.4,.36,mat=BRASS)
def pouf(b,m='fab_b',r=.3): b.lathe(m,0,0,0,[(0,0),(r*.9,0),(r,.05),(r*1.03,.2),(r*.98,.34),(r*.7,.4),(0,.42)],24)
# ---------- tables
def coffee(b,r=.55,top='counter'):
    scan(b,'ctab',sc=max(.8,r/.62)); h=.49*max(.8,r/.62); bookz=CTZ(h); books(b,-.12,.14,bookz,3); scan(b,'bowl',.16,-.14,bookz,sc=.9); scan(b,'pears',.16,-.14,bookz+.02,sc=1.1)
def CTZ(h):
    p=[q['V'] for q in _sc['ctab'].values()]; V=np.concatenate(p)*(h/.49); c=V[(np.abs(V[:,0])<.2)&(np.abs(V[:,1])<.2)]; return float((c if len(c) else V)[:,2].max())+.002

def side(b,top='wood',r=.24,h=.5): b.cyl(top,0,0,h-.03,r,.03,28,bev=.006); b.cyl(BRASS,0,0,0,.014,h-.02,8); b.cyl(BRASS,0,0,0,r*.7,.012,24)
def dtable(b,w=2.8,d=1.1,top='wood',set_=True):
    b.poly(top,rrect(-w/2,-d/2,w,d,min(d*.48,.4),9),.71,.04)
    for sx in(-1,1): b.lathe(top,sx*w*.27,0,0,[(.3,0),(.3,.03),(.16,.12),(.13,.36),(.18,.6),(.28,.71)],28)
def placeset(b):
    b.cyl('ceramic',0,0,0,.14,.012,28,bev=.005,col='#f4f1ea'); b.cyl('ceramic',0,0,.012,.095,.014,24,bev=.005); 
    b.cushion('fab_b',-.21,0,.006,.1,.2,.012,n=4)
    for x in(.17,.2): b.box(BRASS,x,-.1,.001,.012,.2,.004)
    wineglass(b,.13,.2,0)
def wineglass(b,x,y,z,wine=True):
    b.lathe('glassy',x,y,z,[(.034,0),(.03,.003),(.004,.008),(.004,.09),(.02,.105),(.038,.14),(.036,.17),(.03,.2)],14)
    if wine: b.lathe('matte',x,y,z+.1,[(0,.002),(.017,.006),(.033,.03),(0,.031)],12,col='#4a0a16')
def desk(b,w=1.8,d=.8):
    b.box('wood',-w/2,-d/2,.71,w,d,.04,r=.006); b.box('leather',-.45,-d/2+.06,.75,.9,.42,.004,col='#2a211c')
    for sx in(-1,1): b.tube(BRASS,[(sx*(w/2-.08),-d/2+.06,0),(sx*(w/2-.08),-d/2+.06,.71),(sx*(w/2-.08),d/2-.06,.71),(sx*(w/2-.08),d/2-.06,0)],.014,8)
    b.box('wood',w/2-.55,-d/2+.1,.55,.42,d-.2,.16,r=.004)
    b.cbox('steel',0,.22,.75,.22,.18,.012,r=.004); b.cbox('steel',0,.27,.76,.04,.015,.2); b.cbox(BLK,0,.25,.93,.72,.025,.42,r=.008); b.quad('screen',(-.35,.236,.945),(.35,.236,.945),(.35,.236,1.335),(-.35,.236,1.335))
    b.box('steel',-.22,-.16,.754,.42,.13,.014,r=.004); b.box('ceramic',.27,-.14,.754,.06,.1,.02,r=.01); 
    books(b,-.72,.1,.75,4); mug(b,-.42,-.1,.75); tlamp(b.P(w/2-.2,.22,.75),.75); b.pop()
def ochair(b):
    for a in range(5): t=math.radians(a*72); b.rod(BLK,(0,0,.09),(.3*math.cos(t),.3*math.sin(t),.05),.016); b.sphere(BLK,.3*math.cos(t),.3*math.sin(t),.03,.03,8)
    b.cyl('chrome',0,0,.08,.025,.34,10); b.cushion('leather',0,-.02,.47,.52,.5,.1,n=8,p=6,col='#241c18')
    V=np.zeros((9,7,3))
    for i,a in enumerate(np.linspace(-1,1,9)):
        for j in range(7): h=j/6; V[i,j]=[a*.25*(1-.12*h*h),.24-.07*a*a+.1*h-.04*math.sin(h*3.1),.55+.72*h]
    b.sheet('leather',V[::-1],col='#241c18'); b.sheet('leather',V+[0,.03,0],col='#241c18')
    for sx in(-1,1): b.tube('chrome',[(sx*.26,.12,.44),(sx*.31,.1,.68),(sx*.31,-.16,.68)],.013,8)
# ---------- small things
PAL=['#8c3b2a','#1f3a4d','#d9c9a8','#3c4a3a','#b98a3e','#e8e2d6','#6b2b3b','#2b2b2e','#7d8f91','#c7562d','#f0ead9','#465b73']
def books(b,x,y,z,n=3):
    for i in range(n): w,d,h=rng.uniform(.2,.3),rng.uniform(.15,.21),rng.uniform(.018,.04); c=PAL[rng.integers(12)]; b.push(x,y,z,rng.uniform(-14,14)); b.box('matte',-w/2,-d/2,0,w,d,h,col=c); b.box('matte',-w/2+.004,-d/2-.001,.003,w-.002,d-.004,h-.006,col='#efe8d8'); b.pop(); z+=h
def bookrow(b,x0,x1,y,z,h=.28,d=.2,fill=.85):
    x=x0
    while x<x1-.02:
        if rng.random()>fill: x+=rng.uniform(.05,.25); continue
        w=rng.uniform(.018,.05); H=h*rng.uniform(.68,.98); D=d*rng.uniform(.75,1)
        if x+w>x1: break
        b.box('matte',x,y,z,w*.95,D,H,col=PAL[rng.integers(12)]); x+=w
def bowl(b,x,y,z,r=.13,m='ceramic',col='#c9b79a',fruit=True):
    scan(b,'bowl',x,y,z,r=rng.uniform(0,360),sc=r/.155)
    if fruit: scan(b,'pears',x,y,z+.02,sc=r/.12)

def mug(b,x,y,z,c='#ebe5da'): b.lathe('ceramic',x,y,z,[(0,0),(.035,0),(.038,.005),(.038,.09),(.034,.09),(.034,.02),(0,.02)],16,c)
def vase(b,x,y,z,h=.35,c='#d8cdbb',branches=True):
    n,H=[('v1',.40),('v2',.31),('v3',.41),('v4',.34)][rng.integers(4)]; scan(b,n,x,y,z,r=rng.uniform(0,360),sc=h/H,col={'m_'+n:c if c not in('#d8cdbb',) else '#ffffff'})
    if branches:
        for i in range(7):
            a=rng.uniform(0,6.3); L=h*rng.uniform(.9,1.5); p=[(x,y,z+h*.8)]
            for k in range(1,5): p.append((x+math.cos(a)*L*.12*k*k*.3,y+math.sin(a)*L*.12*k*k*.3,z+h+L*k/4))
            b.tube('matte',p,.0022,4,col='#5d4a32',cap=False)
            for k in range(4): t=rng.uniform(1.8,3.9); q=np.array(p[int(t)])*(1-t%1)+np.array(p[min(int(t)+1,4)])*(t%1); twig(b,q,L*.30,.85)
def twig(b,p,s,ao=1.):
    n=rng.normal(size=3); n/=np.linalg.norm(n); t=np.cross(n,rng.normal(size=3)); t/=np.linalg.norm(t); w=np.cross(n,t); p=np.array(p,float); U,W_=rng.integers(2)/2,rng.integers(2)/2
    b.add('m_tree',np.array([p-t*s-w*s,p+t*s-w*s,p+t*s+w*s,p-t*s+w*s]),[[0,1,2,3]],np.tile(n if n[2]>0 else -n,(4,1)),[(U+.004,W_+.496),(U+.496,W_+.496),(U+.496,W_+.004),(U+.004,W_+.004)],np.tile([ao]*3,(4,1)))

def leafq(b,q,s,c,m='matte'):
    d=rng.normal(size=3); d/=np.linalg.norm(d); u=np.cross(d,[.3,.1,1]); u/=np.linalg.norm(u); V=np.array([q,q+d*s*.6+u*s*.27,q+d*s*1.4+u*s*.24,q+d*s*2,q+d*s*1.4-u*s*.24,q+d*s*.6-u*s*.27]); F=np.array([[0,1,2,3],[0,3,4,5]]); n=np.cross(V[1]-V[0],V[2]-V[0]); n=n if n[2]>0 else -n
    b.add(m,np.r_[V,V],np.r_[F,F[:,::-1]+6],np.tile(n,(12,1)),None,c)
def bottle(b,x,y,z,c='#1c2e1a',h=.3): b.lathe('glossy',x,y,z,[(0,0),(.036,0),(.037,.01),(.037,h*.6),(.014,h*.76),(.014,h*.97),(0,h)],12,c); b.lathe('matte',x,y,z,[(.0375,h*.2),(.0375,h*.5)],12,col='#eee3c8')
def candle(b,x,y,z,h=.12): b.cyl('matte',x,y,z,.035,h,14,col='#f1e8d4'); b.sphere('emis',x,y,z+h+.012,.007,6,sz=2)
def tray(b): b.box('wood',-.22,-.15,0,.44,.3,.015,r=.006); mug(b,-.08,0,.015); mug(b,.07,.04,.015)
def rug(b,w,d,m='rug',round_=False):
    if round_: b.disc(m,0,0,.012,w/2,48); b.lathe(m,0,0,0,[(w/2,0),(w/2,.012)],48)
    else: b.box(m,-w/2,-d/2,.0,w,d,.014,r=.005)
def art(b,w,h,i,z=1.55,frame='black'):
    """wall art on back plane (+Y), i=0..15 atlas cell"""
    f=.025; b.box(frame,-w/2-f,-.035,z-h/2-f,w+2*f,.035,f); b.box(frame,-w/2-f,-.035,z+h/2,w+2*f,.035,f); b.box(frame,-w/2-f,-.035,z-h/2,f,.035,h); b.box(frame,w/2,-.035,z-h/2,f,.035,h)
    u,v=(i%4)/4,(3-i//4)/4; e=.002; b.quad('art',(-w/2,-.02,z-h/2),(w/2,-.02,z-h/2),(w/2,-.02,z+h/2),(-w/2,-.02,z+h/2),((u+e,v+e),(u+.25-e,v+e),(u+.25-e,v+.25-e),(u+e,v+.25-e)))
def mirror(b,w,h,z,frame=BRASS,round_=False):
    if round_: b.disc_v('mirror',0,-.02,z,w/2); b.tube(frame,[(w/2*math.cos(a),-.015,z+w/2*math.sin(a)) for a in np.linspace(0,2*math.pi,40,endpoint=False)],.012,8,closed=True); return
    M=b.stack[-1]; b.mirrors.append([*(M@[0,-.022,z,1])[:3],*(M[:3,:3]@[0,-1.,0])[:2],w,h])
    b.quad('mirror',(-w/2,-.02,z-h/2),(w/2,-.02,z-h/2),(w/2,-.02,z+h/2),(-w/2,-.02,z+h/2)); b.box(frame,-w/2-.012,-.025,z-h/2-.012,w+.024,.024,h+.024)
def disc_v(b,m,x,y,z,r,n=40,col='#ffffff'):
    t=np.linspace(0,2*math.pi,n,endpoint=False); V=np.r_[np.stack([x+r*np.cos(t),np.full(n,y),z+r*np.sin(t)],-1),[[x,y,z]]]; F=np.stack([np.arange(n),(np.arange(n)+1)%n,np.full(n,n)],-1); b.add(m,V,F,np.tile([0,-1.,0],(n+1,1)),None,col)
B.disc_v=lambda s,*a,**k:disc_v(s,*a,**k)
# ---------- lamps
def flamp(b,h=1.6):
    b.cyl(BLK,0,0,0,.15,.02,24,bev=.005); b.tube(BRASS,[(0,0,.02),(0,0,h-.15)],.01,8); b.lathe('emis',0,0,h-.28,[(.21,0),(.15,.3)],24); b.lathe('emis',0,0,h-.28,[(.148,.3),(.208,0)],24); b.light(0,0,h-.12,16,.1)
def arclamp(b):
    b.cyl('counter',0,0,0,.2,.06,24,bev=.01); a=np.radians(np.linspace(180,38,20)); b.tube(BRASS,[(1.0+1.0*math.cos(t),0,.6+1.45*math.sin(t)) for t in a],.012,8); b.tube(BRASS,[(0,0,.05),(0,0,.62)],.012,8)
    x,z=1.0+math.cos(a[-1]),.6+1.45*math.sin(a[-1]); b.lathe(BRASS,x,0,z-.14,[(.19,0),(.18,.06),(.1,.13),(.02,.15)],24); b.lathe('emis',x,0,z-.13,[(.17,.0),(.0,.03)],20); b.light(x,0,z-.18,16,.12)
def tlamp(b,s=1.):
    b.lathe('ceramic',0,0,0,[(0,0),(.06*s,0),(.085*s,.06*s),(.07*s,.16*s),(.02*s,.22*s),(.012*s,.26*s)],20,'#c8b79c'); b.lathe('emis',0,0,.24*s,[(.15*s,0),(.11*s,.19*s)],22); b.lathe('emis',0,0,.24*s,[(.108*s,.19*s),(.148*s,0)],22); b.light(0,0,.36*s,7,.07)
def pendant(b,z,drop=.9,r=.17,m=BRASS,pw=14):
    """origin at floor, ceiling height z"""
    b.rod(BLK,(0,0,z),(0,0,z-drop),.004,6); b.lathe(m,0,0,z-drop-r*.9,[(r,0),(r*.97,r*.35),(r*.6,r*.75),(.02,r*.9)],24); b.lathe('emis',0,0,z-drop-r*.86,[(0,.012),(r*.93,0)][::-1],20); b.light(0,0,z-drop-r-.02,pw,.12)
def globes(b,z,n=7,w=1.6,drop=1.):
    b.box(BRASS,-w/2,-.02,z-.03,w,.04,.03)
    for i in range(n): x=-w/2+.08+(w-.16)*i/(n-1); d=drop*(.75+.35*math.sin(i*2.1)); r=.06+.035*((i*5)%3)/2; b.rod(BRASS,(x,0,z),(x,0,z-d),.004,6); b.sphere('emis',x,0,z-d-r,r,16)
    b.light(0,0,z-drop-.35,26,.4)
def ringlamp(b,z,r=.7,drop=.8):
    for k,(R,dz) in enumerate(((r,0),(r*.65,.22))): b.tube('emis',arc3(0,0,z-drop+dz,R,0,360,49)[:-1],.014,8,closed=True); b.tube(BRASS,arc3(0,0,z-drop+dz+.016,R,0,360,49)[:-1],.014,8,closed=True)
    for a in(0,120,240): t=math.radians(a); b.rod(BLK,(r*math.cos(t),r*math.sin(t),z-drop),(0,0,z),.003,5)
    b.light(0,0,z-drop,30,.5)
def spot(b,x,y,z,pw=5): b.cyl('ceramic',x,y,z-.012,.045,.012,16); b.disc('emis',x,y,z-.0125,.032,16,up=-1); b.light(x,y,z-.05,pw,.05,(1,.8,.58),'s')
# ---------- storage / living
def tvwall(b,w=3.4,h=2.9,slats=True):
    if slats:
        n=int(w/.06)
        b.box(BLK,-w/2,-.02,0,w,.02,h)
        for i in range(n): b.box('wood',-w/2+i*.06+.008,-.05,0,.04,.035,h)
    b.box('counter',-w/2,-.45,.22,w,.4,.05,r=.004); b.box('cab',-w/2,-.44,.02,w,.39,.2,r=.004)
    b.box(BLK,-.83,-.1,.92,1.66,.04,.95,r=.006); b.quad('tv',(-.82,-.102,.93),(.82,-.102,.93),(.82,-.102,1.86),(-.82,-.102,1.86))
    vase(b,-w/2+.3,-.25,.27,.3); books(b,w/2-.35,-.25,.27,4); candle(b,w/2-.75,-.22,.27)
    b.light(0,-.3,.6,3,.2)
def shelf(b,w=2.4,h=2.7,d=.34,cols=3,rows=6,lit=True):
    b.box('wood',-w/2,-.02,0,w,.02,h)
    for i in range(cols+1): b.box('wood',-w/2+(w-.03)*i/cols,-d,0,.03,d-.02,h)
    for j in range(rows+1):
        z=(h-.03)*j/rows; b.box('wood',-w/2+.03,-d,z,w-.06,d-.02,.03)
        if j==rows: break
        for i in range(cols):
            x0=-w/2+(w-.03)*i/cols+.04; x1=-w/2+(w-.03)*(i+1)/cols-.01; zz=z+.03; H=(h-.03)/rows-.05
            if j==0: b.box('cab',x0-.008,-d-.0,zz,x1-x0+.016,.02,H+.02); b.box(BRASS,(x0+x1)/2-.06,-d-.012,zz+H-.06,.12,.012,.01); continue
            q=rng.random()
            if q<.62: bookrow(b,x0+.02,x1-.02,-d+.05,zz,H*.92,.2,.9)
            elif q<.78: vase(b,(x0+x1)/2,-d/2,zz,H*.6,['#d8cdbb','#36454f','#a5532f'][rng.integers(3)],False); 
            elif q<.9: books(b,(x0+x1)/2,-d/2,zz,4)
            elif q<.95: scan(b,'horse',(x0+x1)/2,-d/2,zz,rng.uniform(-40,40),1.1)
            elif H>.36: scan(b,'bust',(x0+x1)/2,-d/2,zz,rng.uniform(-25,25),min(.7,H*.9/.52))
            else: b.sphere(BRASS,(x0+x1)/2,-d/2,zz+.09,.09,16)
            if lit: b.box('emis',x0,-.035,zz+H+.008,x1-x0,.01,.008)
    if lit: b.light(0,-.5,1.8,6,.5)
def console(b,w=1.4): b.box('counter',-w/2,-.38,.8,w,.36,.035,r=.004); [b.tube(BRASS,[(s*(w/2-.08),-.33,0),(s*(w/2-.08),-.33,.8),(s*(w/2-.08),-.07,.8),(s*(w/2-.08),-.07,0)],.012) for s in(-1,1)]; vase(b,-.4,-.2,.835,.36); bowl(b,.2,-.2,.835,.12,BRASS,'#ffffff',False); tlamp(b.P(w/2-.2,-.2,.835)); b.pop()
def fireplace(b,w=2.6,h=3.2):
    b.box('counter',-w/2,-.35,0,w,.35,.5); b.box('counter',-w/2,-.35,1.0,w,.35,h-1.0); b.box('counter',-w/2,-.35,.5,.35,.35,.5); b.box('counter',w/2-.35,-.35,.5,.35,.35,.5); b.box(BLK,-w/2+.35,-.06,.5,w-.7,.05,.5); b.box(BLK,-w/2+.35,-.35,.49,w-.7,.3,.015)
    for i in range(34): x=rng.uniform(-w/2+.5,w/2-.5); H=rng.uniform(.08,.26); b.lathe('fire',x,-.2+rng.uniform(-.03,.03),.505,[(.02,0),(.028,H*.3),(.012,H*.7),(0,H)],6)
    b.light(0,-.45,.7,14,.3,(1,.5,.2))
def piano(b):
    o=[(-.75,-.75),(.75,-.75),(.75,.1)]+[(.75-.55*t-.12*math.sin(t*6.28),.1+.95*t) for t in np.linspace(.15,.9,8)]+arc(-.2,.95,.42,40,130,8)+[(-.75,.75)]
    b.poly('piano',o,.62,.3); 
    top=[(x,y) for x,y in o if y>-.4]; top=[(-.75,-.35),(.75,-.35)]+o[2:]
    T=triangulate(top); P=np.array(top); a=math.radians(38); L=np.c_[-.75+(P[:,0]+.75)*math.cos(a),P[:,1],.94+(P[:,0]+.75)*math.sin(a)]; n=np.array([-math.sin(a),0,math.cos(a)])
    b.add('piano',np.r_[L,L-n*.02],np.r_[T,T[:,::-1]+len(L)],np.r_[np.tile(n,(len(L),1)),np.tile(-n,(len(L),1))]); b.rod(BRASS,(.5,.2,.92),(.42,.2,1.82),.012); b.poly(BRASS,[(x*.93,y*.93+.02) for x,y in top],.921,0)
    b.box('piano',-.75,-.98,.6,1.5,.25,.05,r=.01); b.box('ceramic',-.65,-.95,.65,1.3,.15,.02); 
    for i in range(52):
        if i%7 in(0,1,3,4,5): b.box(BLK,-.65+(i+.7)*.025,-.9,.67,.013,.1,.012)
    b.box('piano',-.45,-.62,.92,.9,.02,.24)
    for x,y in((-.62,-.6),(.62,-.6),(-.2,1.0)): b.cyl('piano',x,y,0,.05,.62,14); b.cyl(BRASS,x,y,0,.035,.05,12)
    b.cushion('leather',0,-1.35,.48,.7,.36,.1,n=8,p=7,col='#18130f')
    for x in(-.28,.28):
        for y in(-1.47,-1.23): b.rod('piano',(x,y,0),(x,y,.44),.018)
def curtain(b,x0,x1,z0,z1,m='curtain',waves=None,amp=.045,bunch=1.):
    """along X, at y=0"""
    L=x1-x0; n=waves or max(3,int(L*bunch/.14)); xs=np.linspace(0,1,n*8+1); ph=rng.uniform(0,6); V=np.zeros((len(xs),7,3))
    for j in range(7):
        h=j/6; A=amp*(1-.35*h); V[:,j,0]=x0+L*xs+.012*np.sin(xs*n*3.1+ph); V[:,j,1]=A*np.sin(xs*n*2*math.pi)+.01*np.sin(xs*17+h*2+ph)*(1-h); V[:,j,2]=z0+(z1-z0)*h
    b.sheet(m,V)
# ---------- kitchen
def cabrun(b,w,upper=True,h=2.7,tall=0,sink=None,hob=None,d=.62,n=None):
    n=n or max(1,round(w/.6)); cw=w/n
    b.box(BLK,-w/2,-d+.08,0,w,d-.08,.1); b.box('cab',-w/2,-d+.022,.1,w,d-.022,.78)
    for i in range(n):
        x=-w/2+i*cw; dr=i%3==1
        for k in range(3 if dr else 1): H=.76/(3 if dr else 1); b.box('cab',x+.003,-d,.11+k*H,cw-.006,.022,H-.008,r=.003); b.box(BRASS,x+cw/2-.08,-d-.022,.11+(k+1)*H-.06,.16,.012,.012)
    b.box('counter',-w/2,-d-.015,.88,w,d+.015,.035,r=.004); b.box('counter',-w/2,-.02,.915,w,.02,.58)
    if upper:
        b.box('cab',-w/2,-.33,1.5,w,.33,h-1.5)
        for i in range(n): b.box('cab',-w/2+i*cw+.003,-.352,1.5,cw-.006,.022,h-1.505,r=.003)
        b.box('emis',-w/2+.05,-.3,1.49,w-.1,.02,.01); b.light(0,-.3,1.42,5,.6)
    if sink is not None: sinkb(b,sink,-d/2,.916)
    if hob is not None: hobb(b,hob,-d/2,.916)
def sinkb(b,x,y,z,w=.7,d=.42):
    b.box('steel',x-w/2,y-d/2,z-.0,w,d,.004); b.box(BLK,x-w/2+.02,y-d/2+.02,z+.004,w-.04,d-.04,.001); 
    b.tube(BRASS,[(x,y+d/2-.03,z),(x,y+d/2-.03,z+.3)]+[(x,y+d/2-.03-.09+.09*math.cos(a),z+.3+.09*math.sin(a)) for a in np.linspace(.3,3.0,8)]+[(x,y+d/2-.21,z+.24)],.012,10); b.rod(BRASS,(x+.02,y+d/2-.03,z+.06),(x+.08,y+d/2-.03,z+.09),.006)
def hobb(b,x,y,z):
    b.box('glossy',x-.4,y-.26,z,.8,.52,.006,col='#050506'); 
    for dx,dy in((-.2,-.11),(.2,-.11),(-.2,.12),(.2,.12)): b.tube('matte',arc3(x+dx,y+dy,z+.0065,.09,0,360,24),.0012,4,col='#777777')
    b.lathe('steel',x-.2,y+.12,z+.006,[(0,0),(.1,0),(.105,.01),(.105,.13),(.1,.13),(.1,.02),(0,.02)],24); b.rod(BLK,(x-.31,y+.12,z+.11),(x-.42,y+.12,z+.12),.01)
def tallunit(b,h=2.7,fridge=True):
    w=1.9 if fridge else 1.3; b.box('cab',-w/2,-.64,0,w,.64,h)
    if fridge:
        b.box('steel',-w/2+.03,-.665,.1,.46,.025,1.95,r=.004); b.box('steel',-w/2+.5,-.665,.1,.46,.025,1.95,r=.004); b.box('chrome',-w/2+.45,-.7,.8,.012,.012,.7); b.box('chrome',-w/2+.525,-.7,.8,.012,.012,.7); x=w/2-.62
    else: x=-w/2+.03
    for i,z in enumerate((.72,1.34)):
        b.box('glossy',x,-.665,z,.58,.025,.56,r=.004,col='#0a0a0b'); b.box('chrome',x+.05,-.7,z+.46,.48,.012,.014); b.box('screen2',x+.22,-.6665,z+.5,.14,.002,.035)
    b.box('cab',x,-.662,.1,.58,.022,.58,r=.003); b.box('cab',x,-.662,1.95,.58,.022,h-1.97,r=.003)
def island(b,w=2.8,d=1.1,stools=4,hob=True,m='fab_c'):
    b.box('counter',-w/2,-d/2,.0,.05,d,.93); b.box('counter',w/2-.05,-d/2,0,.05,d,.93); b.box('counter',-w/2,-d/2,.88,w,d,.05,r=.004); b.box('cab',-w/2+.05,-d/2+.32,.0,w-.1,d-.34,.88)
    n=round((w-.1)/.6); cw=(w-.1)/n
    for i in range(n): b.box('cab',-w/2+.05+i*cw+.003,d/2-.02,.1,cw-.006,.022,.76,r=.003); b.box(BRASS,-w/2+.05+i*cw+cw/2-.08,d/2+.003,.78,.16,.015,.012)
    if hob: hobb(b,w*.18,.18,.93)
    else: sinkb(b,w*.18,.2,.93)
    bowl(b,-w*.3,.1,.93,.17); board(b,-.1,.22,.93)
    for i in range(stools): stool(b.P(-w/2+w*(i+.5)/stools,-d/2-.02,0,180),m); b.pop()
def board(b,x,y,z): b.box('oakp',x-.2,y-.13,z,.4,.26,.02,r=.008); b.lathe('matte',x-.05,y,z+.02,[(0,0),(.05,.01),(.06,.03),(.04,.06),(0,.07)],10,col='#b87a3a'); b.box('steel',x+.08,y-.1,z+.021,.02,.2,.003); b.sphere('matte',x+.12,y+.04,z+.045,.028,10,col='#b3261b')
def jamon(b):
    """jamon iberico on its stand"""
    b.box('oakp',-.22,-.1,0,.44,.2,.025,r=.008); b.rod('steel',(.17,0,.025),(.17,0,.3),.008); b.rod('steel',(-.15,0,.02),(-.15,0,.12),.006)
    P=[(-.2,0,.12),(-.12,0,.14),(-.02,0,.18),(.06,0,.23),(.14,0,.29),(.22,0,.34),(.27,0,.37)]; b.tube('glossy',P,[.02,.08,.1,.075,.04,.024,.014],14,col='#7a3420'); b.sphere('matte',-.07,0,.215,.055,12,col='#c4584a',sz=.45); b.sphere(BLK,.285,0,.38,.02,8)
def coffee_m(b): b.box('steel',-.16,-.2,0,.32,.4,.36,r=.02,seg=2); b.box(BLK,-.12,-.26,.0,.24,.1,.03); b.box(BLK,-.03,-.24,.18,.06,.08,.05); mug(b,0,-.2,.03); b.box(BLK,-.12,-.201,.26,.24,.004,.06)
# ---------- bedroom
def bed(b,w=1.9,m='fab_a',head=1.15,wide=0,duvet='#f3efe7',throw='fab_b'):
    L=2.1; hw=w+.1+wide; b.box(m,-w/2-.05,-L/2,.1,w+.1,L,.24,r=.04,seg=2)
    n=max(4,round(hw/.32)); 
    for i in range(n): b.cushion(m,-hw/2+hw*(i+.5)/n,L/2+.05,.1+head/2,hw/n,head,.13,n=6,p=8,rx=90,crown=.3)
    b.box('linen',-w/2,-L/2+.03,.33,w,L-.05,.22,r=.07,seg=3,col='#f7f4ee')
    # duvet and throw fell over this bed in a cloth simulation (softs.py)
    _soft0(); q=int(rng.integers(2)); kx=(w+.1)/2.0
    for n_,m_,c_,o1,o0 in((f'duvet{q}','linen',duvet,.022,-.004),(f'throw{q}',throw,'#ffffff',.012,.002)):
        V=_so[n_+'.V'].astype(float)*[kx,1,1]; F=_so[n_+'.F']; N=smoothn(V,F); V[:,2]=np.maximum(V[:,2]+.565,.035); U=_so[n_+'.U'].astype(float); A=V+N*o1; I=V+N*o0; b.add(m_,A,F,'s',U,c_); b.add(m_,I,F[:,::-1],'s',U,c_)
        E=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1); D_=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]; _,fi,ct=np.unique(E,axis=0,return_index=True,return_counts=True); e=D_[fi[ct==1]]; k=len(e); P=np.r_[A[e[:,0]],A[e[:,1]],I[e[:,1]],I[e[:,0]]]; j=np.arange(k); b.add(m_,P,np.stack([j+3*k,j+2*k,j+k,j],1),None,None,c_)
    for sx in(-1,1):
        soft(b,'pillow','linen',sx*w*.245,L/2-.22,.77,w*.47,.55,.24,rx=50,rz=sx*2,col='#f7f4ee'); soft(b,'pillow',m,sx*w*.225,L/2-.43,.765,w*.40,.48,.20,rx=58,rz=sx*5)
    soft(b,'pillow',throw,0,L/2-.60,.725,.58,.34,.17,rx=60)
def nightstand(b,w=.55): b.box('wood',-w/2,-.42,.12,w,.4,.4,r=.008); b.box(BRASS,-.07,-.432,.36,.14,.012,.012); legs(b.P(0,-.22),w,.38,.12,mat=BRASS); b.pop(); tlamp(b.P(.08,-.2,.52)); b.pop(); books(b,-.12,-.24,.52,2)
CL=['#2b3340','#8f8a80','#c9bda9','#5b2f2a','#e9e4da','#394537','#a7793f','#1d1d20','#6d7f93','#b9a7a0']
def wardrobe(b,w,h=2.6,open_=True,d=.6):
    b.box('wood',-w/2,-.02,0,w,.02,h); n=max(2,round(w/.9)); cw=w/n
    for i in range(n+1): b.box('wood',-w/2+(w-.025)*i/n,-d,0,.025,d-.02,h)
    b.box('wood',-w/2,-d,h-.03,w,d,.03); b.box('wood',-w/2,-d,0,w,d,.08)
    for i in range(n):
        x0=-w/2+(w-.025)*i/n+.03; x1=x0+cw-.05; xm=(x0+x1)/2; b.box('emis',x0,-d+.03,h-.045,x1-x0,.015,.012)
        if i%3!=2:
            b.box('wood',x0,-d+.02,h-.45,x1-x0,d-.04,.022); b.rod('chrome',(x0,-d/2,h-.52),(x1,-d/2,h-.52),.012); x=x0+.05
            while x<x1-.04:
                c=CL[rng.integers(10)]; L=rng.uniform(.7,1.1); V=np.zeros((7,5,3))
                for a in range(7):
                    for k in range(5): t=a/6*2-1; V[a,k]=[x+.012*math.sin(k*2+a*1.5),-d/2+t*(.21 if k<4 else .16)*(1+.04*k%2),h-.56-L*(1-k/4)-abs(t)*(.05 if k==4 else 0)]
                b.sheet('cloth',V,col=c); b.sheet('cloth',(V+[.028,0,0])[::-1],col=c); b.tube('cloth',[tuple(v+[.014,0,0]) for v in V[:,4]],.016,6,col=c); x+=rng.uniform(.045,.085)
            for k in range(2): b.box('cab',x0,-d+.015,.1+k*.24,x1-x0,.02,.23); b.box(BRASS,xm-.08,-d+.003,.21+k*.24,.16,.012,.01)
        else:
            for k in range(6):
                z=.1+k*.4; b.box('wood',x0,-d+.02,z-.02,x1-x0,d-.04,.02)
                for q in range(3):
                    xx=x0+.13+q*(x1-x0-.26)/2; 
                    if k<2: shoe(b,xx,-d/2,z)
                    else:
                        for t in range(rng.integers(2,5)): b.box('cloth',xx-.11,-d+.12,z+t*.045,.22,.3,.042,r=.015,col=CL[rng.integers(10)])
    b.light(0,-d-.1,h-.3,7,.6)
def shoe(b,x,y,z,c=None):
    c=c or ['#1c1a19','#7b4a2c','#e9e5dc','#26324a'][rng.integers(4)]
    for s in(-.05,.05): b.cushion('leather',x+s,y-.02,z+.035,.085,.27,.07,n=6,p=3,col=c); b.cushion('leather',x+s,y+.06,z+.06,.075,.12,.09,n=6,p=3,col=c)
def kidbed(b): 
    b.box('oakp',-.5,-1,.08,1,2,.2,r=.02); b.box('oakp',-.5,.96,.08,1,.05,.8,r=.02); b.box('linen',-.46,-.96,.26,.92,1.9,.18,r=.06,seg=2,col='#f5f1e8'); b.cushion('linen',0,.68,.5,.62,.42,.14,n=8,col='#fbf8f2'); b.box('fab_b',-.49,-.98,.3,.98,1.3,.18,r=.06,seg=2); teddy(b.P(.2,.35,.48,-20)); b.pop()
def teddy(b,c='#a87b4d'):
    b.sphere('cloth',0,0,.1,.1,12,c); b.sphere('cloth',0,-.01,.25,.08,12,c)
    for s in(-1,1): b.sphere('cloth',s*.06,0,.32,.028,8,c); b.sphere('cloth',s*.1,-.04,.13,.04,8,c); b.sphere('cloth',s*.07,-.1,.04,.045,8,c); b.sphere(BLK,s*.028,-.083,.27,.009,6)
    b.sphere('cloth',0,-.08,.235,.03,8,'#d9b88d')
def toys(b):
    for i in range(9): c=['#d9534f','#f0ad4e','#3f88c5','#5aa469','#efe6d0'][i%5]; b.push(rng.uniform(-.6,.6),rng.uniform(-.4,.4),0,rng.uniform(0,90)); b.box('matte',-.04,-.04,0,.08,.08,.08,r=.008,col=c); b.pop()
    b.push(.1,0,0,30); b.box('matte',-.2,-.05,.04,.4,.1,.07,r=.02,col='#c0392b'); b.box('matte',-.15,-.045,.11,.12,.09,.09,r=.02,col='#26425c'); [b.tube(BLK,[(x,-.06,.035),(x,.06,.035)],.035,12) for x in(-.13,.0,.13)]; b.pop()
def teepee(b):
    for a in(45,135,225,315): t=math.radians(a); b.rod('oakp',(.75*math.cos(t),.75*math.sin(t),0),(-.13*math.cos(t),-.13*math.sin(t),1.75),.013)
    p=[(.72*math.cos(math.radians(a)),.72*math.sin(math.radians(a)),0) for a in(45,135,225,315)]; tp=[(x*.05,y*.05,1.5) for x,y,_ in p]
    for i in(0,1,2): b.sheet('cloth',np.array([[p[i],tp[i]],[p[(i+1)%4],tp[(i+1)%4]]]),col='#efe6d6',two=True)
    b.sheet('cloth',np.array([[p[3],tp[3]],[(p[3][0]*.6+p[0][0]*.4,p[3][1],0),tp[0]]]),col='#efe6d6',two=True); b.cushion('fab_b',0,0,.05,.9,.9,.1)
# ---------- bathroom
def vanity(b,w=1.6,basins=2,mir=True):
    b.box('wood',-w/2,-.52,.42,w,.5,.4,r=.006); b.box('counter',-w/2-.01,-.54,.82,w+.02,.54,.03,r=.004); b.box(BLK,-w/2+.01,-.523,.61,w-.02,.004,.008)
    for i in range(basins):
        x=-w/2+w*(i+.5)/basins; b.lathe('ceramic',x,-.28,.85,[(0,.02),(.12,.02),(.17,.05),(.2,.12),(.206,.12),(.2,.05),(.14,0),(0,0)][::-1],32); b.lathe('ceramic',x,-.28,.85,[(.205,.12),(.16,.05),(.1,.022),(0,.018)][::-1],32)
        b.tube(BRASS,[(x,-.05,.85),(x,-.05,1.12),(x,-.08,1.14),(x,-.2,1.14),(x,-.2,1.11)],.011,8); b.rod(BRASS,(x+.09,-.05,.85),(x+.09,-.05,.92),.012)
    if mir: mirror(b,w,1.05,1.65); b.box('emis',-w/2-.012,-.018,2.2,w+.024,.012,.02); b.light(0,-.3,2.1,11,.5,(1,.84,.66))
    b.lathe('ceramic',w/2-.12,-.12,.85,[(0,0),(.03,0),(.032,.12),(.012,.14),(.012,.17),(0,.17)],12,'#3a3632'); towel(b.P(-w/2+.16,-.25,.85)); b.pop()
def display(b,w=2.6,h=2.6,d=.36,rows=5):
    """shop shelf: bags, folded knitwear and boxes"""
    b.box('wood',-w/2,-.02,0,w,.02,h); [b.box('wood',x,-d,0,.03,d-.02,h) for x in(-w/2,w/2-.03)]; cs=['#7a4a2a','#1d1d20','#a8321f','#c9a878','#3e4a3c']
    for j in range(rows+1):
        z=(h-.03)*j/rows; b.box('wood',-w/2+.03,-d,z,w-.06,d-.02,.03)
        if j==rows: break
        b.box('emis',-w/2+.05,-.035,z+(h-.03)/rows-.012,w-.1,.01,.008); n=4
        for i in range(n):
            x=-w/2+w*(i+.5)/n; z0=z+.03; k=(i+j)%3; c=cs[(i*2+j)%5]
            if k==0: b.box('leather',x-.16,-.28,z0,.32,.17,.22,r=.035,seg=2,col=c); b.tube('leather',[(x+.1*math.cos(t),-.195,z0+.2+.11*math.sin(t)) for t in np.linspace(0,math.pi,11)],.009,6)
            elif k==1: b.push(x,-.17,z0,0); [b.box('cloth',-.14,-.13,q*.05,.28,.26,.048,r=.02,seg=2,col=cs[(q+i)%5]) for q in range(3)]; b.pop()
            else: b.box('matte',x-.15,-.29,z0,.3,.22,.13,r=.004,col='#d8cdbb'); b.box('leather',x-.06,-.25,z0+.13,.12,.14,.06,r=.02,seg=2,col=c)
def towel(b,n=2,c='#e9e2d5'):
    for i in range(n): b.box('cloth',-.12,-.16,i*.055,.24,.32,.053,r=.024,seg=2,col=c)
def toilet(b,bidet=False):
    b.box('stone2',-.42,-.014,0,.84,.014,1.22); b.box('counter',-.42,-.03,1.22,.84,.03,.02)
    if not bidet: b.box('ceramic',-.13,-.02,.98,.26,.012,.16,r=.004); b.box('ceramic',-.1,-.026,1.0,.09,.01,.12); 
    sh=lambda s,y0: [(s*.18*math.copysign(abs(math.cos(a))**.8,math.cos(a)),y0+(-.29 if math.sin(a)<0 else .24)*abs(math.sin(a))**.9*s) for a in np.linspace(0,2*math.pi,29)[:-1]]
    q=np.linspace(0,2*math.pi,37)[::-1]
    def ring(sx,sy,z,y0=-.29): return [(sx*.18*math.copysign(abs(math.cos(a))**.8,math.cos(a)),y0+(-.29 if math.sin(a)<0 else .24)*abs(math.sin(a))**.9*sy,z) for a in q]
    prof=[(.02,.02,.115),(.45,.5,.118),(.62,.74,.135),(.74,.84,.175),(.84,.90,.23),(.93,.95,.29),(.985,.985,.345),(1,1,.375),(.995,.995,.387),(.97,.97,.391)]
    b.sheet('ceramic',np.array([ring(*r_) for r_ in prof])); b.poly('ceramic',sh(.975,-.29),.3905,0)
    if not bidet:
        lid=[(.99,.99,.393),(1.02,1.02,.396),(1.025,1.025,.41),(1.01,1.01,.422),(.96,.96,.429),(.6,.6,.432),(.02,.02,.433)]
        b.sheet('ceramic',np.array([ring(*r_) for r_ in lid]))
    else: b.poly('black',[(x*.7,y*.7-.09) for x,y in sh(1,-.29)],.3905,0); b.tube(BRASS,[(0,-.08,.39),(0,-.08,.48),(0,-.16,.49)],.01)
def shower(b,w=1.6,d=1.1,glass_=True):
    """niche with back wall +Y; glass on front"""
    b.box('stone2',-w/2,-d,.0,w,d,.03); b.box('stone2',-w/2,-.014,.03,w,.014,2.5); b.box(BLK,-.3,-.12,.031,.6,.05,.004)
    b.tube(BRASS,[(0,-.03,1.0),(0,-.03,2.2),(0,-.42,2.2)],.012); b.cyl(BRASS,0,-.42,2.17,.15,.012,28); b.cyl(BRASS,.0,-.05,1.05,.03,.02,12); b.rod(BRASS,(-.16,-.05,1.05),(.16,-.05,1.05),.018); b.tube('chrome',[(.12,-.05,1.05),(.25,-.1,.8),(.27,-.07,1.4)],.006)
    if glass_: pane(b,-w/2,-d,w*.62,2.1); b.box(BRASS,-w/2,-d-.012,2.1,w*.62,.024,.02)
def pane(b,x,y,w,h,z=.02,m='glassy'):
    b.add(m,[(x,y,z),(x+w,y,z),(x+w,y,z+h),(x,y,z+h)],[[0,1,2,3]]); b.add(m,[(x,y+.01,z),(x+w,y+.01,z),(x+w,y+.01,z+h),(x,y+.01,z+h)],[[3,2,1,0]])
def tub(b,L=1.75,w=.8):
    ts=np.linspace(0,2*math.pi,41)[:-1]; el=lambda s,k:[(s*L/2*math.copysign(abs(math.cos(a))**.75,math.cos(a))*k,w/2*k*math.copysign(abs(math.sin(a))**.75,math.sin(a))) for a in ts]
    prof=[(.78,0),(.84,.04),(.9,.25),(1.0,.56),(1.0,.58),(.955,.58),(.86,.3),(.72,.14),(0.01,.12)]; V=np.array([[(x,y,z) for x,y in el(1,k)+[el(1,k)[0]]] for k,z in prof]); b.sheet('ceramic',V.transpose(1,0,2))
    b.poly('water2',el(1,.9),.42,0); b.tube(BRASS,[(L/2+.12,0,0),(L/2+.12,0,.95),(L/2+.06,0,1.0),(L/2-.12,0,1.0),(L/2-.12,0,.95)],.014,10); b.box('oakp',-.3,-w/2-.03,.585,.16,w+.06,.02,r=.006); candle(b,-.22,.1,.605,.07); wineglass(b,-.22,-.12,.605)
# ---------- utility, gym, garage
def washer(b,n=2):
    for i in range(n):
        x=(i-(n-1)/2)*.64; b.box('ceramic',x-.3,-.6,.02,.6,.58,.84,r=.012); b.tube('chrome',[(x+.19*math.cos(a),-.605,.42+.19*math.sin(a)) for a in np.linspace(0,2*math.pi,33)[:-1]],.022,8,closed=True); b.disc_v('glossy',x,-.603,.42,.17,col='#101418'); b.box(BLK,x-.26,-.603,.74,.52,.004,.07)
    b.box('counter',-n*.32,-.62,.87,n*.64,.62,.03); b.lathe('rattan',.1,-.3,.9,[(0,0),(.17,0),(.2,.25),(.19,.25),(.16,.02),(0,.02)],20); towel(b.P(-.3,-.3,.9),4); b.pop()
def treadmill(b):
    b.box(BLK,-.42,-.95,.06,.84,1.8,.12,r=.03); b.box('rubber',-.28,-.9,.181,.56,1.55,.006); 
    for s in(-1,1): b.rod('steel',(s*.38,.6,.15),(s*.38,.8,1.25),.03); b.rod(BLK,(s*.38,.78,1.12),(s*.38,.15,1.02),.022)
    b.push(0,.8,1.2); b.box(BLK,-.42,-.03,0,.84,.06,.42,r=.02); b.quad('screen',(-.34,-.032,.05),(.34,-.032,.05),(.34,-.032,.38),(-.34,-.032,.38)); b.pop()
def bike(b):
    b.cbox(BLK,0,-.5,0,.5,.08,.06,r=.02); b.cbox(BLK,0,.5,0,.5,.08,.06,r=.02); b.rod(BLK,(0,-.5,.05),(0,.5,.05),.03); b.push(0,.35,.42); b.tube('steel',[(-.03,.24*math.cos(a),.24*math.sin(a)) for a in np.linspace(0,6.283,28)[:-1]],.035,8,closed=True); b.pop(); b.rod(BLK,(0,.4,.05),(0,.2,1.0),.03); b.rod(BLK,(0,-.3,.05),(0,-.2,.9),.03); b.cushion('leather',0,-.25,.95,.2,.28,.08,n=6,col='#111111'); b.tube(BLK,[(-.22,.35,1.1),(-.2,.2,1.08),(.2,.2,1.08),(.22,.35,1.1)],.015); b.rod(BLK,(0,-.05,.35),(0,.3,.42),.05); b.cbox(BLK,0,.3,1.12,.4,.04,.26,r=.01); b.quad('screen',(-.18,.279,1.14),(.18,.279,1.14),(.18,.279,1.36),(-.18,.279,1.36))
def dumbbells(b,w=2.2):
    for z in(.35,.75): b.box(BLK,-w/2,-.4,z,w,.35,.03); 
    for s in(-1,1): b.box(BLK,s*w/2-.03,-.42,0,.06,.4,1.0)
    for z in(.42,.82):
        for i in range(8):
            x=-w/2+.18+i*(w-.36)/7; r=.045+.004*i; b.rod('chrome',(x,-.34,z),(x,-.1,z),.013)
            for y in(-.35,-.13): b.tube('rubber',[(x,y,z),(x,y+.07,z)],r,8)
def bench_press(b):
    b.cushion('leather',0,-.3,.45,.3,1.3,.1,n=8,p=8,col='#141414'); b.rod(BLK,(0,-.8,.0),(0,-.8,.42),.03); b.rod(BLK,(0,.2,0),(0,.2,.42),.03)
    for s in(-1,1): b.rod(BLK,(s*.5,.35,0),(s*.5,.35,1.2),.035); b.rod(BLK,(s*.5,0,.03),(s*.5,.6,.03),.03)
    b.rod('chrome',(-1.05,.3,1.0),(1.05,.3,1.0),.014)
    for s in(-1,1):
        for k,r in((.8,.22),(.86,.22),(.92,.17)): b.tube('rubber',[(s*k,.3,1.0),(s*(k+.045),.3,1.0)],r,24)
def winewall(b,w=3,h=2.6):
    b.box('wood',-w/2,-.03,0,w,.03,h); nx,nz=int(w/.13),int((h-.2)/.13)
    for i in range(0,nx+1,3): b.box('wood',-w/2+i*.13-.01,-.32,0,.02,.3,h)
    for k in range(nz+1): b.box('wood',-w/2,-.32,.1+k*.13-.012,w,.3,.012) if k%2==0 else None
    for i in range(nx):
        for k in range(nz):
            if rng.random()<.72: x=-w/2+(i+.5)*.13; z=.1+k*.13+.04+(.0 if k%2==0 else .0); c=['#14210f','#1a0d0c','#22301a'][rng.integers(3)]; b.tube('glossy',[(x,-.12,z),(x,-.23,z),(x,-.27,z),(x,-.34,z)],[.037,.037,.014,.014],6,col=c,cap=False); b.tube('matte',[(x,-.33,z),(x,-.352,z)],.0155,6,col=['#7c1420','#b38a3a','#1b1b1b'][rng.integers(3)])
    b.box('emis',-w/2,-.31,h-.02,w,.02,.012); b.light(0,-.6,h-.4,8,.6)
def plant(b,h=1.6,kind=0,pot='#d9d2c5',keep=None):
    """keep: free distance to the walls west, south, east, north; leaves that would reach through are bent along the wall"""
    if keep is None: return _plant(b,h,kind,pot)
    add=b.add; T=b.stack[-1].copy(); I=np.linalg.inv(T)
    def soft_(d,k): a=.45*k; return np.where(d>a,a+(k-a)*(1-np.exp(-(d-a)/(k-a))),d)
    def bent(m,V,*a,**q):
        M=b.stack[-1]; X=np.asarray(V,float); X=X@M[:3,:3].T+M[:3,3]-T[:3,3]
        for ax in(0,1): X[:,ax]=np.where(X[:,ax]<0,-soft_(-X[:,ax],keep[ax]),soft_(X[:,ax],keep[ax+2]))
        X=(X+T[:3,3]-M[:3,3])@np.linalg.inv(M[:3,:3]).T; return add(m,X,*a,**q)
    b.add=bent
    try: return _plant(b,h,kind,pot)
    finally: del b.add
def _plant(b,h=1.6,kind=0,pot='#d9d2c5'):
    """big indoor plants: 0 fiddle fig, 1 olive tree, 2 palm"""
    R=.2; b.lathe('ceramic',0,0,0,[(0,0),(R*.75,0),(R*.95,.08),(R,.3),(R*1.02,.36),(R*.93,.36),(R*.9,.32)],24,pot); b.disc('matte',0,0,.33,R*.9,20,col='#2e2318')
    if kind==0:
        if h>1.75: scan(b,'pach',z=.33,sc=(h-.33)/1.9,r=rng.uniform(0,360))
        else: scan(b,'pach2',z=.33,sc=(h-.33)/1.15,r=rng.uniform(0,360))
        return
    if kind==1:
        q=rng.uniform(-.06,.06,(3,2)); T=[(0,0,.3),(*q[0],.3+h*.2),(*q[1],.3+h*.42)]; b.tube('m_pachbark',T,[.032,.026,.02],8,cap=False); C=np.array([0,0,h*.80]); R_=np.array([h*.20,h*.20,h*.25])
        for i in range(9):
            u=rng.normal(size=3); u/=np.linalg.norm(u); u[2]=abs(u[2])*.9-.2; e=C+u*R_*.8; b.tube('m_pachbark',[T[2],(np.array(T[2])+e)/2+[0,0,.05],e],[.012,.008,.003],5,cap=False)
        for i in range(95): u=rng.normal(size=3); u/=np.linalg.norm(u); k=rng.uniform(.45,1.); twig(b,C+u*R_*k,h*.062,.45+.5*k)
        return
    if kind==2:
        for i in range(15):
            a=i*2.4; el=rng.uniform(.5,1.35); L=h*rng.uniform(.6,.85); P=[]
            for k in range(8): t=k/7; P.append((math.cos(a)*L*t*math.cos(el*(1-t*.55)),math.sin(a)*L*t*math.cos(el*(1-t*.55)),.33+L*math.sin(el)*t*1.25-L*.55*t*t))
            b.tube('matte',P,np.linspace(.008,.002,8),5,col='#58703a',cap=False); P=np.array(P); sd=np.array([-math.sin(a),math.cos(a),0])
            for k in range(30):
                t=.16+.82*k/29; i0=min(int(t*7),6); q=P[i0]+(P[i0+1]-P[i0])*(t*7-i0); T=P[i0+1]-P[i0]; T/=np.linalg.norm(T); l=.32*math.sin(math.pi*(t*.85+.12))+.05
                for s in(-1,1): d=(sd*s+T*.7+np.array([0,0,-.25])); d/=np.linalg.norm(d); w=T*.0085; V=np.array([q-w*.5,q+d*l*.45+w,q+d*l*1.1+[0,0,-.09],q+d*l*.45-w*1.1]); n=np.cross(V[1]-V[0],V[2]-V[0]); n*=np.sign(n[2]+1e-9); b.add('foliage',np.r_[V,V],np.r_[[[0,1,2,3]],[[7,6,5,4]]],np.tile(n,(8,1)),None,['#4d6b2f','#5f7f3a','#43602b'][k%3])
        return
    st=[(0,0,.3)]; 
    for k in range(6): st.append((st[-1][0]+rng.uniform(-.04,.04),st[-1][1]+rng.uniform(-.04,.04),.3+(h-.3)*(k+1)/6*(.6 if kind==1 else .92)))
    b.tube('matte',st,np.linspace(.024,.01,7),8,col='#6d5a45' if kind==0 else '#7a6d5e'); T=np.array(st)
    if kind==0:
        for k in range(38):
            t=.3+.7*k/37; q=T[min(int(t*6),5)]; q=np.array([q[0],q[1],.3+(h-.35)*t]); a=k*2.4; L=rng.uniform(.2,.3); d=np.array([math.cos(a),math.sin(a),rng.uniform(.1,.7)]); d/=np.linalg.norm(d); bigleaf(b,q,d,L,L*.62,['#33502a','#3f6132','#2c4624'][k%3])
    else:
        for k in range(330):
            u=rng.normal(size=3); u/=np.linalg.norm(u); q=T[-1]+u*[.42,.42,.36]*h/1.8*rng.uniform(.4,1)+[0,0,.22]; leafq(b,q,.04,['#74805a','#88936c','#5f6b48'][k%3],'foliage')
        for k in range(8): a=k*.785; b.rod('matte',T[-2],T[-1]+np.array([math.cos(a)*.25,math.sin(a)*.25,rng.uniform(.05,.4)]),.006,5,col='#7a6d5e')
def bigleaf(b,q,d,L,W_,c):
    sd=np.cross(d,[0,0,1.]); sd/=np.linalg.norm(sd)+1e-9; up=np.cross(sd,d); V=np.zeros((5,3,3))
    for i in range(5):
        t=i/4; w=W_/2*math.sin(math.pi*min(t*.9+.08,1))**.8
        for j in(0,1,2): s=j-1; V[i,j]=q+d*(L*t+.04)+sd*s*w+up*(abs(s)*.03-.12*t*t*L*2)
    b.sheet('foliage',V,col=c,two=True)
def lounger(b,m='fab_c'):
    b.box('teak',-.36,-1,.22,.72,2,.05,r=.01); legs(b,.72,1.9,.22,.025,'teak'); b.cushion(m,0,-.32,.32,.66,1.3,.1,n=8,p=8,wr=.003); b.cushion(m,0,.62,.52,.66,.78,.1,n=8,p=8,rx=32,wr=.003); b.cushion('fab_b',0,.78,.72,.44,.24,.1,n=6,rx=32)
def parasol(b,r=1.5,h=2.5,c='#ece4d4'):
    b.cyl('stone2',0,0,0,.28,.08,24,bev=.01); b.rod('teak',(0,0,.05),(0,0,h+.05),.025); n=8; t=np.linspace(0,2*math.pi,n+1)
    V=np.array([[(r*k*math.cos(a),r*k*math.sin(a),h-.42*k*k-.0) for a in t] for k in(0.02,.35,.7,1)]); b.sheet('cloth',V,col=c,two=True)
    for a in t[:-1]: b.rod('teak',(0,0,h-.02),(r*.98*math.cos(a),r*.98*math.sin(a),h-.42),.01,5)
def outsofa(b,w=2.4,m='fab_c'):
    b.box('teak',-w/2,-.45,.1,w,.9,.1,r=.01); b.box('teak',-w/2,.38,.2,w,.07,.45,r=.01); n=round(w/.8)
    for i in range(n): x=-w/2+w*(i+.5)/n; soft(b,'seat',m,x,-.06,.30,w/n*.99,.82,.19); soft(b,'seat',m,x,.25,.56,w/n*.95,.46,.18,rx=76)
    soft(b,'pillow','fab_b',-w/2+.32,.10,.62,.46,.46,.18,rx=64,rz=14)
def planter(b,w,d=.4,h=.5,m='stone2',kind='box'):
    b.box(m,-w/2,-d/2,0,w,d,h,r=.01); hedge(b,w-.08,d-.06,h-.02,.45,kind)
def hedge(b,w,d,z,h,kind='box'):
    n=int(w*d*620+50*w)
    P=rng.uniform(-1,1,(n,3)); 
    if kind=='lav': cs=['#6f7f5a','#7d6fa8','#8d7fba']
    else: cs=['#3e5a2c','#4f7038','#5f8143']
    for k,p in enumerate(P): q=np.array([p[0]*w/2,p[1]*d/2,z+h*(p[2]*.5+.5)*(1-.25*p[1]**2)*(.8+.2*math.sin(p[0]*w*3))]); leafq(b,q,.055,cs[k%3],'foliage')
def firepit(b): b.lathe('stone2',0,0,0,[(.55,0),(.6,.35),(.6,.4),(.4,.4),(.38,.3),(0,.3)],32); [b.lathe('fire',rng.uniform(-.25,.25),rng.uniform(-.25,.25),.3,[(.03,0),(.045,.1),(.02,.25),(0,.38)],7) for i in range(14)]; b.light(0,0,.7,18,.3,(1,.5,.2))
