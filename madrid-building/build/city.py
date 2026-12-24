"""Madrid around Plaza de la Independencia. World frame: x east, y north, origin = centre of the Puerta de Alcala."""
import sys, os; from prev import *; import cars,carbody
OUT=sys.argv[1]; R=np.random.default_rng(11); INST={}; FACES=[]
BX,BY=22.,23.
def inst(k,x,y,z=0,r=0,s=1,c=None): INST.setdefault(k,[]).append([round(float(v),3) for v in(x,y,z,r,s)]+([c] if c else []))
MOD={}
def mod(name):
    b=Bucket(); MOD[name]=b; return b
W=3.1; OV=0 if 'strips' in sys.argv else .012
# ------------------------------------------------------------------ facade modules (x 0..W, y=0 is wall plane, front -Y)
def window(b,w,h,z,st,door=True,shut=False):
    x0=(W-w)/2; d=.22
    # wall with hole
    o=OV; 
    for a in((-o,-o,x0+o,3.4+2*o),(x0+w,-o,x0+o,3.4+2*o),(x0,-o,w,z+o),(x0,z+h,w,3.4-z-h+o)):   # a hair of overlap, or light shows between the storeys
        if a[3]>.03 and a[2]>.03: b.add('fwall',[(a[0],0,a[1]),(a[0]+a[2],0,a[1]),(a[0]+a[2],0,a[1]+a[3]),(a[0],0,a[1]+a[3])],[[0,1,2,3]])
    b.add('fwall',[(x0,0,z),(x0,d,z),(x0,d,z+h),(x0,0,z+h)],[[0,1,2,3]]); b.add('fwall',[(x0+w,0,z),(x0+w,0,z+h),(x0+w,d,z+h),(x0+w,d,z)],[[0,1,2,3]]); b.add('fwall',[(x0,0,z+h),(x0,d,z+h),(x0+w,d,z+h),(x0+w,0,z+h)],[[0,1,2,3]]); b.add('fstone',[(x0,0,z),(x0+w,0,z),(x0+w,d,z),(x0,d,z)],[[0,1,2,3]])
    b.quad('fglass',(x0,d,z),(x0+w,d,z),(x0+w,d,z+h),(x0,d,z+h)); fc={0:'#e9e4d8',1:'#f2efe8',2:'#c9cac8',3:'#dcd8ce'}[st]; e=.06
    for q in((x0,z,e,h),(x0+w-e,z,e,h),(x0,z+h-e,w,e),(x0,z,w,e),(x0+w/2-e/2,z,e,h),(x0,z+h*.74,w,e*.8)): b.add('fframe',[(q[0],d-.03,q[1]),(q[0]+q[2],d-.03,q[1]),(q[0]+q[2],d-.03,q[1]+q[3]),(q[0],d-.03,q[1]+q[3])],[[0,1,2,3]],col=fc)
def surround(b,w,h,z,c='fstone',t=.17,ped=False):
    x0=(W-w)/2; b.box(c,x0-t,-.06,z,t,.06,h); b.box(c,x0+w,-.06,z,t,.06,h); b.box(c,x0-t-.05,-.10,z+h,w+2*t+.1,.10,.24); 
    if ped: b.box(c,x0-t-.12,-.2,z+h+.24,w+2*t+.24,.2,.09)
def balc(b,x,w,d,z=0,solid=False):
    b.box('fstone',x,-d,z-.14,w,d,.14); b.box('fstone',x+.1,-d*.6,z-.3,.14,d*.6,.17); b.box('fstone',x+w-.24,-d*.6,z-.3,.14,d*.6,.17); h=1.0
    f=lambda a,c,l:b.quad('iron',(*a,z),(*c,z),(*c,z+h),(*a,z+h),((0,0),(l/1.6,0),(l/1.6,1),(0,1)))
    f((x+.03,-d+.03),(x+w-.03,-d+.03),w); f((x+.03,0),(x+.03,-d+.03),d); f((x+w-.03,-d+.03),(x+w-.03,0),d)
    for q in((x,-d,w,.05),(x,-d,.05,d),(x+w-.05,-d,.05,d)): b.box('ironb',q[0],q[1],z+h,q[2],q[3],.035)
def toldo(b,x,w,z,c='#3f6b43',o=.95):
    b.add('awnc',[(x,-.02,z),(x+w,-.02,z),(x+w,-o,z-.75),(x,-o,z-.75)],[[3,2,1,0]],col=c); b.add('awnc',[(x,-o,z-.75),(x+w,-o,z-.75),(x+w,-o,z-.95),(x,-o,z-.95)],[[0,1,2,3],[3,2,1,0]],col=c); b.add('awnc',[(x,-.02,z),(x+w,-.02,z),(x+w,-o,z-.75),(x,-o,z-.75)],[[0,1,2,3]],col=c)
def loggia(b,awn=None):
    """recessed terrace of the sixties and seventies: solid parapet, rail, sliding door in the shade"""
    x0,x1,h,dp=.14,W-.14,2.78,1.35; o=OV
    for a in((-o,-o,x0+o,3.4+2*o),(x1,-o,W-x1+o,3.4+2*o),(x0,h,x1-x0,3.4-h+o)): b.add('fwall',[(a[0],0,a[1]),(a[0]+a[2],0,a[1]),(a[0]+a[2],0,a[1]+a[3]),(a[0],0,a[1]+a[3])],[[0,1,2,3]])
    b.add('fwall',[(x0,0,0),(x0,dp,0),(x0,dp,h),(x0,0,h)],[[0,1,2,3]]); b.add('fwall',[(x1,0,0),(x1,0,h),(x1,dp,h),(x1,dp,0)],[[0,1,2,3]]); b.add('fwallc',[(x0,0,h),(x0,dp,h),(x1,dp,h),(x1,0,h)],[[0,1,2,3]],None,None,'#cfc8bb'); b.add('fstone',[(x0,0,.02),(x1,0,.02),(x1,dp,.02),(x0,dp,.02)],[[0,1,2,3]])
    b.add('fwall',[(x0,dp,0),(x0+.45,dp,0),(x0+.45,dp,h),(x0,dp,h)],[[0,1,2,3]]); b.add('fwall',[(x0+.45,dp,2.3),(x1,dp,2.3),(x1,dp,h),(x0+.45,dp,h)],[[0,1,2,3]]); b.quad('fglass',(x0+.45,dp,.02),(x1,dp,.02),(x1,dp,2.3),(x0+.45,dp,2.3))
    for q in((x0+.45,.02,.06,2.28),(x1-.06,.02,.06,2.28),((x0+.45+x1)/2-.03,.02,.06,2.28),(x0+.45,2.24,x1-x0-.45,.06)): b.add('fframe',[(q[0],dp-.03,q[1]),(q[0]+q[2],dp-.03,q[1]),(q[0]+q[2],dp-.03,q[1]+q[3]),(q[0],dp-.03,q[1]+q[3])],[[0,1,2,3]],col='#d9d9d6')
    b.box('fstone',x0-.05,-.13,-.22,x1-x0+.1,.13,.92); b.box('ironb',x0,-.09,.86,x1-x0,.05,.05); [b.box('ironb',x,-.08,.70,.03,.03,.16) for x in(x0+.05,W/2,x1-.08)]
    if awn: toldo(b,x0,x1-x0,2.74,awn,.8)
for st in range(6):
    for v in((0,1) if st!=4 else (0,1,2)):
        b=mod(f'F{st}{v}')
        if st==0:
            window(b,1.25,2.55,.08,0); surround(b,1.25,2.55,.08,ped=v==0); balc(b,.55,2.0,.55 if v==0 else .3); b.box('fstone',0,-.05,3.24,W,.05,.16)
        if st==1:
            if v==0: window(b,1.2,2.4,.1,1); surround(b,1.2,2.4,.1,t=.2); balc(b,.6,1.9,.5); 
            else:   # mirador: white glazed bay
                window(b,2.2,2.6,.1,1); b.box('fstone',.3,-.85,-.16,2.5,.85,.22); b.box('fframe',.3,-.85,2.95,2.5,.85,.3,col='#f2efe8')
                for q in(((.36,-.8),(2.74,-.8)),((.36,0),(.36,-.8)),((2.74,-.8),(2.74,0))):
                    (x0,y0),(x1,y1)=q; b.quad('fglass',(x0,y0,.75),(x1,y1,.75),(x1,y1,2.95),(x0,y0,2.95)); b.quad('fframe',(x0,y0,.05),(x1,y1,.05),(x1,y1,.75),(x0,y0,.75),col='#f2efe8')
                for x in(.33,.9,1.5,2.1,2.7): b.box('fframe',x,-.84,.05,.07,.06,2.9,col='#f2efe8')
                b.box('fframe',.33,-.84,2.2,2.44,.06,.06,col='#f2efe8')
            b.box('fstone',0,-.06,3.22,W,.06,.18)
        if st==2:
            window(b,2.0,1.5,.95,2); b.box('fstone',.45,-.08,.87,2.2,.08,.08)
            if v==1: toldo(b,.45,2.2,2.75); 
        if st==3:
            window(b,1.35,2.6,.05,3); surround(b,1.35,2.6,.05,t=.14); balc(b,0,W,.6); b.box('fstone',-.12,-.14,0,.24,.14,3.4)
        if st==4:
            if v==1: window(b,1.55,1.45,.92,2); b.box('fstone',.7,-.06,.84,1.7,.06,.08)
            else: loggia(b,[None,None,'#35573d'][v])
        if st==5:                                       # ashlar front with giant pilasters
            window(b,1.3,2.35 if v==0 else 2.05,.42,3); surround(b,1.3,2.35 if v==0 else 2.05,.42,t=.2,ped=v==0); b.box('fstone',-.24,-.2,0,.48,.2,3.4); b.box('fstone',.55,-.12,.26,2.0,.12,.16)
            if v==0: [b.box('fstone',.72+k*.205,-.1,0,.09,.08,.27) for k in range(9)]
            else: b.box('fstone',0,-.26,3.12,W,.26,.12)
    # ground floor
    for v in(0,1):
        b=mod(f'G{st}{v}'); H=4.8
        if v==0:  # shop
            b.box('fstone',0,-.08,0,.3,.3,H); b.box('fstone',W-.3,-.08,0,.3,.3,H); b.quad('shop',(.3,.18,.45),(W-.3,.18,.45),(W-.3,.18,3.5),(.3,.18,3.5)); b.box('ironb',.3,.05,0,W-.6,.16,.45); b.box('ironb',.3,.02,3.5,W-.6,.2,.55); b.box('fstone',.3,-.02,4.05,W-.6,.2,.75); b.box('ironb',W/2-.03,.12,.45,.06,.08,3.05)
            if st in(0,3): toldo(b,.3,W-.6,3.5,['#e8dfca','#7c1f26','#25392f','#1d2b45','#35573d','#4a1d20'][st],1.25)
        else:
            b.box('fstone',0,-.08,0,W,.3,H) if False else None
            x0=(W-1.7)/2
            for a in((0,0,x0,H),(x0+1.7,0,x0,H),(x0,3.4,1.7,H-3.4)): b.add('fstone',[(a[0],-.04,a[1]),(a[0]+a[2],-.04,a[1]),(a[0]+a[2],-.04,a[1]+a[3]),(a[0],-.04,a[1]+a[3])],[[0,1,2,3]])
            b.add('fdoor',[(x0,.25,0),(x0+1.7,.25,0),(x0+1.7,.25,2.7),(x0,.25,2.7)],[[0,1,2,3]]); b.quad('fglass',(x0,.25,2.7),(x0+1.7,.25,2.7),(x0+1.7,.25,3.4),(x0,.25,3.4)); b.add('fstone',[(x0,-.04,0),(x0,.25,0),(x0,.25,3.4),(x0,-.04,3.4)],[[0,1,2,3]]); b.add('fstone',[(x0+1.7,-.04,0),(x0+1.7,-.04,3.4),(x0+1.7,.25,3.4),(x0+1.7,.25,0)],[[0,1,2,3]])
            for z in(.6,1.2,1.8,2.4,3.0,3.6,4.2): b.box('fstone',.02,-.075,z,x0-.06,.04,.52) if z<4 else None; b.box('fstone',x0+1.74,-.075,z,x0-.06,.04,.52) if z<4 else None
        b.box('fstone',0,-.22,H-.24,W,.22,.24)
    b=mod(f'T{st}'); b.add('fwall',[(0,0,0),(W,0,0),(W,0,.7),(0,0,.7)],[[0,1,2,3]]); b.box('fstone',0,-.35,.35,W,.36,.16); b.box('fstone',0,-.6,.51,W,.62,.14)
    for k in range(5): b.box('fstone',.12+k*W/5,-.5,.2,.2,.5,.3)
# ------------------------------------------------------------------ block generator
STY=[('#e2cfa6','#d9b98c','#e8dcc0','#cfa98a','#e6d3b8'),('#b5735b','#bb7e62','#a76a56','#be8a6c'),('#b98068','#c08c74','#a87058','#d2c2a4'),('#eae5da','#dcd6cc','#e8dfcf','#d3cdc4')]
static=Bucket()
def facade_near(p0,p1,fl,st,col):
    p0,p1=np.array(p0),np.array(p1); L=np.linalg.norm(p1-p0); n=max(1,round(L/W)); sc=L/(n*W); d=(p1-p0)/L; r=math.degrees(math.atan2(d[1],d[0])); dv=R.integers(1,max(2,n-1)) if n>2 else 0; pat=R.integers(3)
    for i in range(n):
        q=p0+d*(L*i/n); FACES.append((f'G{st}{1 if i==dv else 0}',q[0],q[1],0,r,sc,col))
        for f in range(fl):
            v=0
            if st==1: v=1 if (i%3==1 and 0<f+1<fl) else 0
            elif st==0: v=0 if f in(0,1) else 1
            elif st==2: v=int(R.random()<.22)
            elif st==4: v=1 if (i+pat)%3==2 else (2 if R.random()<.22 else 0)
            elif st==5: v=0 if f<max(1,fl-2) else 1
            FACES.append((f'F{st}{v}',q[0],q[1],4.8+3.4*f,r,sc,col))
        FACES.append((f'T{st}',q[0],q[1],4.8+3.4*fl,r,sc,col))
if len(sys.argv)>2 and sys.argv[2]=='strips':   # render facade strips for far buildings
    st=int(sys.argv[3]); b=Bucket(); fr=[]
    for i in range(4):
        fl=[(f'G{st}{int(i==2)}',0)]+[(f'F{st}{(1 if i%3==1 else 0) if st==1 else (0 if f<2 else 1) if st==0 else int((i*7+f*3)%5<1) if st==2 else (1 if i==3 else 2 if (i*5+f*3)%7==1 else 0) if st==4 else int(f>3) if st==5 else 0}',4.8+3.4*f) for f in range(6)]+[(f'T{st}',25.2)]
        for nme,z in fl:
            b.push(i*W,0,z)
            for (m,_),v in MOD[nme].p.items():
                for a in v: b.add(m,a[0],a[4],a[1],a[2],a[3])
            b.pop()
    BASE.update(fwall=('#ffffff',.9,0),fstone=('#e2d8c4',.9,0),fframe=('#ffffff',.6,0),ironb=('#141516',.5,0),iron=('#141516',.5,0),fglass=('#1b2126',.1,0),fwallc=('#ffffff',.9,0),shop=('#20262b',.1,0),fdoor=('#3b2a1e',.6,0),awnc=('#ffffff',.9,0))
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    for (m,_),(V,N,uv,c,F,l) in b.merged().items():
        me=tomesh(m,V,N,uv,c,F); ul=me.uv_layers.new(name='u'); ul.data.foreach_set('uv',uv[F.ravel()].astype('f').ravel()); mt=mat(m); me.materials.append(mt); s.collection.objects.link(bpy.data.objects.new(m,me))
        if m=='iron': nt=mt.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(sys.argv[4]+'/iron.webp'); nt.links.new(t.outputs['Alpha'],nt.nodes['Principled BSDF'].inputs['Alpha'])
    C=bpy.data.cameras.new('c'); C.type='ORTHO'; C.ortho_scale=25.9; o=bpy.data.objects.new('c',C); o.location=(6.2,-20,12.95); o.rotation_euler=(math.pi/2,0,0); s.collection.objects.link(o); s.camera=o
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.05
    s.render.engine='CYCLES'; s.cycles.samples=24; s.cycles.use_denoising=True; s.render.resolution_x,s.render.resolution_y=512,1069; s.view_settings.view_transform='Standard'; s.render.filepath=f'{OUT}/_strip{st}.png'; bpy.ops.render.render(write_still=True)
    for ob in s.objects:
        if ob.type=='MESH': 
            gl=ob.name in('fglass','shop'); m=bpy.data.materials.new('e'); m.use_nodes=True; n=m.node_tree.nodes; n.clear(); oo=n.new('ShaderNodeOutputMaterial'); e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,1,1,1) if gl else (0,0,0,1)
            if ob.name=='iron': ob.hide_render=True
            m.node_tree.links.new(e.outputs[0],oo.inputs[0]); ob.data.materials.clear(); ob.data.materials.append(m)
    s.cycles.samples=4; s.render.filepath=f'{OUT}/_mask{st}.png'; bpy.ops.render.render(write_still=True)
    from PIL import Image; a=Image.open(f'{OUT}/_strip{st}.png').convert('RGB').resize((512,1024),Image.LANCZOS); m=Image.open(f'{OUT}/_mask{st}.png').convert('L').resize((512,1024),Image.LANCZOS); a.save(f'{OUT}/fac{st}.webp',quality=86); m.save(f'{OUT}/fac{st}_m.webp',quality=80); sys.exit()
# ------------------------------------------------------------------ the real blocks (realcity.py): outlines, patios and heights of Madrid
import pickle,shapely; from shapely.geometry import Polygon,Point,LineString,box as sbox
RC=pickle.load(open(os.environ['REAL'],'rb')); EXT=RC['ext']; SB={}
def sb(x,y,far): return SB.setdefault(('far' if far else 'city')+str(int(x>0)+2*int(y>0)),Bucket())
HT=25.9
def rows(f,top=True):
    """how a facade of f upper storeys is cut from the 25.9 m strip: few tall pieces instead of one per storey"""
    o=[(0,4.8+3.4*min(f,6),0,4.8+3.4*min(f,6))]; k=6
    while k<f: n=min(6,f-k); o.append((4.8+3.4*k,4.8+3.4*(k+n),4.8,4.8+3.4*n)); k+=n
    return o+([(4.8+3.4*f,5.5+3.4*f,25.2,25.9)] if top else [])
def wall(b,p0,p1,R_,st,col,z0=0.):
    p0,p1=np.array(p0),np.array(p1); L=float(np.linalg.norm(p1-p0)); 
    if L<1.7: b.add('fwallc',[(*p0,z0),(*p1,z0),(*p1,z0+R_[-1][1]),(*p0,z0+R_[-1][1])],[[0,1,2,3]],None,None,col); return
    n=max(1,round(L/W)); u=n/4; o=R.integers(4)/4; N=np.array([(p1-p0)[1],-(p1-p0)[0],0])/L; V=[];F=[];U=[]
    for a,b_,va,vb in R_: k=len(V); V+=[(*p0,a+z0),(*p1,a+z0),(*p1,b_+z0),(*p0,b_+z0)]; U+=[(o,va/HT),(o+u,va/HT),(o+u,vb/HT),(o,vb/HT)]; F.append((k,k+1,k+2,k+3))
    b.add(f'fac{st}',V,F,np.tile(N,(len(V),1)),np.array(U),col)
def blank(b,p0,p1,z0,z1,col):
    if z1-z0>.15: b.add('fwallc',[(*p0,z0),(*p1,z0),(*p1,z1),(*p0,z1)],[[0,1,2,3]],None,None,col)
def patio(b,p0,p1,H,col): L=math.dist(p0,p1); b.add('patio',[(*p0,0),(*p1,0),(*p1,H),(*p0,H)],[[0,1,2,3]],None,[(0,0),(max(1,round(L/3.1))/2,0),(max(1,round(L/3.1))/2,H/6.8),(0,H/6.8)],col)
def tris(P):
    T=np.array([np.array(t.exterior.coords)[:3] for t in shapely.get_parts(shapely.constrained_delaunay_triangles(P))]).reshape(-1,3,2)
    if len(T): s=(T[:,1,0]-T[:,0,0])*(T[:,2,1]-T[:,0,1])-(T[:,1,1]-T[:,0,1])*(T[:,2,0]-T[:,0,0]); T[s<0]=T[s<0][:,::-1]; T=T[np.abs(s)>1e-3]
    return T
def flat(b,m,P,z,col='#ffffff'):
    T=tris(P)
    if len(T) and m=='rooftile': b.add(m,np.c_[T.reshape(-1,2),np.full(len(T)*3,z)],np.arange(len(T)*3).reshape(-1,3),None,T.reshape(-1,2)/3.2,col); return
    if len(T): V=np.c_[T.reshape(-1,2),np.full(len(T)*3,z)]; _,i,inv=np.unique(np.round(V*500).astype(int),axis=0,return_index=True,return_inverse=True); b.add(m,V[i],inv.ravel().reshape(-1,3),np.tile([0,0,1.],(len(i),1)),None,col)
TILE=['#d9d6d0','#c8bfb6','#e6ddd2','#bdb4ad','#cfd0cc','#d8c6b8','#b3aaa2']
def tiled(b,P,H,w=6.2,sl=.40,ov=.42):
    """tiled roof: rises from every edge, also from the patios, to a flat ridge or roof terrace"""
    e=P.buffer(ov,join_style='mitre',mitre_limit=2.) if ov else P; d=w; I=None
    for _ in range(12):
        I=e.buffer(-d,join_style='mitre',mitre_limit=2.)
        if I.area>.8: break
        d*=.8
    col=TILE[R.integers(len(TILE))]; ring=e.difference(I)
    if ring.geom_type not in('Polygon','MultiPolygon'): return H
    T=tris(ring)
    if not len(T): return H
    P_=T.reshape(-1,2); dd=shapely.distance(shapely.points(P_),e.boundary); z=np.where(dd<.02,0,np.minimum(dd,d))*sl+H; V=np.c_[P_,z]; n=np.cross(V[1::3]-V[0::3],V[2::3]-V[0::3]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; g=-n[:,:2]; k=np.linalg.norm(g,axis=1); g=np.where(k[:,None]>1e-3,g/np.maximum(k,1e-9)[:,None],[0,1.]); g3=np.repeat(g,3,0); uv=np.c_[P_[:,0]*g3[:,1]-P_[:,1]*g3[:,0],(P_*g3).sum(1)*math.hypot(1,sl)]/3.2
    b.add('rooftile',V,np.arange(len(V)).reshape(-1,3),np.repeat(n,3,0),uv,col); top=H+d*sl
    if I.area>.8: flat(b,'roofflat' if I.area>14 else 'rooftile',I,top,['#c3a08c','#b9b2a6','#cdbfae'][R.integers(3)] if I.area>14 else col)
    return top
def terrace(b,P,H,col,near=True):
    """flat roof behind a parapet"""
    if not near: flat(b,'roofflat',P,H-.02,['#b98d78','#b3aea4','#c9bba8','#a9a49c'][R.integers(4)]); return
    I=P.buffer(-.28,join_style='mitre'); flat(b,'roofflat',P,H-.55,['#b98d78','#b3aea4','#c9bba8','#a9a49c'][R.integers(4)]); 
    if I.is_empty: return
    flat(b,'fstone',P.difference(I),H)
    for q in shapely.get_parts(I):
        if q.geom_type=='Polygon':
            for r_ in(q.exterior,*q.interiors): c=np.array(r_.coords); c=c if r_.is_ccw==(r_ is q.exterior) else c[::-1]; b.ribbon('fwallc',c,H-.55,.55,col,flip=True)
def inside(P,n,m=1.4):
    I=P.buffer(-m); o=[]; 
    if I.is_empty: return o
    x0,y0,x1,y1=I.bounds; shapely.prepare(I)
    for _ in range(40):
        x,y=R.uniform(x0,x1),R.uniform(y0,y1)
        if shapely.contains_xy(I,x,y): o.append((x,y))
        if len(o)>=n: break
    return o
def clutter(b,P,z,near):
    """what stands on Madrid's roofs: brick chimneys, aerials, cooling units, lift houses"""
    a=P.area; c=np.array(P.exterior.coords); e=np.diff(c,axis=0); i=np.argmax(np.hypot(*e.T)); an=math.degrees(math.atan2(e[i,1],e[i,0]))
    if not near:
        for x,y in inside(P,int(a>160)+int(a>420)): b.push(x,y,z-1.2,an); w_,d_,h_=(3.4,2.6,3.6) if R.random()<.4 else (.9,.6,2.9); V=[(-w_/2,-d_/2),(w_/2,-d_/2),(w_/2,d_/2),(-w_/2,d_/2)]; [b.add('fwallc',[(*p,0),(*q,0),(*q,h_),(*p,h_)],[[0,1,2,3]],None,None,'#c9b49c') for p,q in zip(V,V[1:]+V[:1])]; b.add('fwallc',[(*p,h_) for p in V],[[0,1,2,3]],None,None,'#b5a08a'); b.pop()
        return
    for x,y in inside(P,int(min(6,1+a/90))): b.push(x,y,z-1.2,an); b.box('fwallc',-.45,-.3,0,.9,.6,2.4+R.random()*.8,col=['#b98a68','#d8cbb6','#a9684f'][R.integers(3)]); b.pop()
    if not near: return
    for x,y in inside(P,int(R.integers(0,3))): b.box('ironb',x,y,z,.05,.05,4.6); [b.box('ironb',x-.6,y,z+3.1+k*.4,1.2,.03,.03) for k in range(4)]
    for x,y in inside(P,int(R.integers(0,4)),1.8): b.push(x,y,z-.4,an); b.box('acbox',-.5,-.35,0,1.,.7,1.3); b.pop()
STY+=[('#a5674f','#b2785e','#d6cab5','#c7b498','#9c6a55'),('#ded8cb','#d6cfbf','#e6dfd0','#cfc8b9')]
def style(f,area,n,x,y):
    if any(k in n for k in('Banco','Ministerio','Biblioteca','Palacio','Museo','Casino','Bolsa','Ayuntamiento','Real ','Instituto','Embajada')) or area>2600 and R.random()<.7: return 5
    old=math.hypot(x+150,y-100)<1100 or x<0; p=[.36,.17,.05,.24,.10,.08] if old else [.20,.17,.14,.13,.32,.04]
    if f>8: p=[.0,.0,.3,.1,.6,.0]
    return int(R.choice(6,p=p))
for q in RC['b']['B']:                                 # from 450 m on small light wells cannot be seen
    P=q['p']; k=.7 if math.hypot(P.centroid.x,P.centroid.y)<800 else 1.2; P=Polygon(P.exterior,[h for h in P.interiors if Polygon(h).area>(90 if k<1 else 170)]).simplify(k); q['p']=P if P.is_valid and P.geom_type=='Polygon' and P.area>5 else q['p']
AB=RC['b']['A']+RC['b']['B']; PO=[q['p'] for q in AB]; 
for q in AB: q['up']=max(1,min(q['f'],22)-1) if q['f']>1 else 0; q['H']=(4.8+3.4*q['up']+.7 if q['f']>1 else 4.4)+round(float(R.uniform(-.28,.28)),2)
TR=shapely.STRtree(PO); sq=sbox(-EXT,-EXT,EXT,EXT); allb=RC['allb']; cw=RC['cw']
_fr=sq.difference(allb.buffer(.3)).buffer(-1.); STREET=shapely.union_all([q for q in shapely.get_parts(_fr) if q.intersects(cw)]).buffer(1.); shapely.prepare(STREET)
def is_near(x,y,nx,ny):
    if math.hypot(x,y)<112 or math.hypot(x-37,y-34)<66: return True
    return abs(y)<25.5 and abs(x)<215 and ny*y<0 or abs(x)<19.5 and abs(y)<205 and nx*x<0
def build(i,q):
    P,H,f,up=q['p'],q['H'],q['f'],q['up']; c=P.centroid; x,y=c.x,c.y; d=math.hypot(x,y); near=i<len(RC['b']['A']); b=sb(x,y,not near); st=style(f,P.area,q['n'],x,y); col=STY[st][R.integers(len(STY[st]))]; pc=col if R.random()<.35 else ['#d9cfbd','#cdbfa8','#c2a78e','#b98f78'][R.integers(4)]
    for ri,r_ in enumerate([P.exterior,*P.interiors]):
        C=np.array(r_.coords); C=C if r_.is_ccw==(ri==0) else C[::-1]
        for p0,p1 in zip(C[:-1],C[1:]):
            L=math.dist(p0,p1)
            if L<.05: continue
            t=(p1-p0)/L; n=np.array([t[1],-t[0]])
            if ri: patio(b,p0,p1,H,pc) if up else blank(b,p0,p1,0,H,pc); continue
            iv=[]                                       # who stands against this wall, from where to where, how high
            if L>.6:
                s=LineString([p0+t*.15+n*.5,p1-t*.15+n*.5])
                for j in TR.query(s,'intersects'):
                    if j==i: continue
                    for g in shapely.get_parts(s.intersection(PO[j])):
                        if g.geom_type=='LineString' and g.length>.3: a=[(np.array(k)-p0)@t for k in(g.coords[0],g.coords[-1])]; iv.append((max(0,min(a)-.2),min(L,max(a)+.2),AB[j]['H']))
            cut=sorted({0.,L,*[v for a in iv for v in a[:2]]}); seg=[]
            for a,b_ in zip(cut,cut[1:]):
                if b_-a<.05: continue
                hn=max([v[2] for v in iv if v[0]<=(a+b_)/2<=v[1]],default=0); k=hn if hn else 0
                if seg and seg[-1][2]==k: seg[-1][1]=b_
                else: seg.append([a,b_,k])
            for a,b_,hn in seg:
                q0,q1=p0+t*a,p0+t*b_; m=(q0+q1)/2
                if hn: blank(b,q0,q1,hn-.3,H,pc) if near or H-hn>1.2 else None; continue
                if not up: blank(b,q0,q1,0,H,pc); continue
                o=m+n*2.; street=not near or shapely.contains_xy(STREET,o[0],o[1])
                if not street: patio(b,q0,q1,H,pc); continue
                if near and b_-a>1.8 and is_near(*m,*n): facade_near(q0,q1,up,st,col); blank(b,q0,q1,5.5+3.4*up,H,col)
                else: R_=rows(up); k=H-R_[-1][1]; R_[-1]=(R_[-1][0],H,*R_[-1][2:]); wall(b,q0,q1,R_,st,col)
    if not up: tiled(b,P,H,3.) if P.area>30 and R.random()<.6 else flat(b,'roofflat',P,H,'#b5a594'); return
    top=H; Q=P; atic=P.area>130 and R.random()<(.75 if st in(2,4) else .38 if st!=5 else .2)
    if atic:                                            # set-back top storey with its terrace
        I=P.buffer(-2.7,join_style='mitre'); I=max(shapely.get_parts(I),key=lambda k:k.area) if not I.is_empty else I
        if I.area>55 and I.geom_type=='Polygon':
            terrace(b,P,H,col,near); I=I.simplify(.3) if near else I.simplify(1.1)
            for ri,r_ in enumerate([I.exterior,*I.interiors]):
                C=np.array(r_.coords); C=C if r_.is_ccw==(ri==0) else C[::-1]
                for p0,p1 in zip(C[:-1],C[1:]): wall(b,p0,p1,[(0,3.1,8.2,11.6)],[0,0,2,0,2,0][st],'#e6dfd0' if st in(0,3,5) else col,H-.5)
            Q=I; top=H+2.6
        else: atic=False
    if st in(2,4) or st==5 and R.random()<.5 or R.random()<.10: 
        terrace(b,Q,top+(.25 if atic else 0),col,near); z=top-.3
        if near and Q.area>70:
            for x_,y_ in inside(Q,1,2.6): C=np.array(Q.exterior.coords); e=np.diff(C,axis=0); k=np.argmax(np.hypot(*e.T)); b.push(x_,y_,top-.5,math.degrees(math.atan2(e[k,1],e[k,0]))); b.box('fwallc',-2.1,-1.6,0,4.2,3.2,2.9,col=pc); b.box('fstone',-2.25,-1.75,2.9,4.5,3.5,.14); b.pop()
        clutter(b,Q,top,near)
    else: z=tiled(b,Q,top+(.02 if atic else -.02)); clutter(b,Q,z,near)
_nt=lambda:sum(len(a[4]) for b in SB.values() for v in b.p.values() for a in v)
for i,q in enumerate(AB):
    build(i,q)
    if i==len(RC['b']['A'])-1: _t0=_nt()
_t1=_nt()
# beyond: whole blocks with the right streets, courts and heights
def massing(q,far):
    P=q['p']; f=max(1,q['f']); c=P.centroid; b=sb(c.x,c.y,True); k=1.
    if math.hypot(c.x,c.y)>3300: k=.8
    up=max(1,min(f,12)-1); H=(5.5+3.4*up)*k; st=int(R.choice(6,p=[.24,.16,.18,.16,.24,.02])); col=STY[st][R.integers(len(STY[st]))]
    P=Polygon(P.exterior,[k for k in P.interiors if Polygon(k).area>(320 if not far else 900)])
    for ri,r_ in enumerate([P.exterior,*P.interiors]):
        C=np.array(r_.coords); C=C if r_.is_ccw==(ri==0) else C[::-1]
        for p0,p1 in zip(C[:-1],C[1:]):
            if far and ri: blank(b,p0,p1,0,H,col); continue
            L=math.dist(p0,p1); n=max(1,round(L/W/(1 if not far else 1.6))); b.add(f'fac{st}',[(*p0,0),(*p1,0),(*p1,H),(*p0,H)],[[0,1,2,3]],None,[(0,0),(n/4,0),(n/4,(4.8+3.4*min(up,6))/HT),(0,(4.8+3.4*min(up,6))/HT)],col)
    if R.random()<(.62 if not far else .5): (tiled(b,P,H,9.,.30,0) if not far else flat(b,'rooftile',P,H,TILE[R.integers(len(TILE))]))
    else: flat(b,'roofflat',P,H,['#b98d78','#b3aea4','#c9bba8','#a9a49c'][R.integers(4)])
TOWERS=[q for q in RC['b']['C'] if q.get('tower')]
for q in RC['b']['C']:
    if not q.get('tower'): massing(q,False)
_t2=_nt()
for q in RC['b']['D']: q['p']=(lambda P:P if P.is_valid and P.geom_type=='Polygon' and P.area>50 else q['p'])(q['p'].simplify(9)); massing(q,True)
print('triangles: individual',_t0,'to 1350 m',_t1-_t0,'blocks to 2500 m',_t2-_t1,'beyond',_nt()-_t2)
# ------------------------------------------------------------------ ground
G=Bucket(); RING=31.; ISL=21.; CIB=RC['cib']; cwj=cw.buffer(.45); shapely.prepare(cwj); shapely.prepare(cw); bb=allb.buffer(1.7); shapely.prepare(bb)
def road(x0,y0,x1,y1): G.add('asphalt',[(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)],[[0,1,2,3]],None,None)
def orient(p): a=np.array(p); s=np.sum(a[:,0]*np.roll(a[:,1],-1)-np.roll(a[:,0],-1)*a[:,1]); return p if s>0 else p[::-1]
def slab(P,m,z,h,kerb='kerb',mi=.4):
    for q in shapely.get_parts(P):
        if q.geom_type!='Polygon' or q.area<mi: continue
        flat(G,m,q,z+h)
        for i,r_ in enumerate((q.exterior,*q.interiors)):
            if kerb: C=np.array(r_.coords); C=C if r_.is_ccw==(i==0) else C[::-1]; G.ribbon(kerb,C,z,h)
def pave(pts,z=.16): slab(Polygon(pts),'paving',0,z)
# a grid, not one huge quad: depth stays exact near the building. Nothing lies under our own floor plan (22..52, 23..45, round corner).
_gx=[-EXT,-400,-160,-60,-10,22.3,25,31,51.7,90,170,400,EXT]; _gy=[-EXT,-400,-160,-60,-10,23.3,26,32,44.7,90,170,400,EXT]
for _i in range(len(_gx)-1):
    for _j in range(len(_gy)-1):
        a,b,c,d=_gx[_i],_gy[_j],_gx[_i+1],_gy[_j+1]
        if 22<a<51 and 23<b<44 and not(a<25 and b<32 or a<31 and b<26): continue
        road(a,b,c,d)
import plan
fpw=[(BX+x,BY+y) for x,y in plan.fp(-.04)[:-1]]+[(BX-.04,BY+22)]
slab(RC['pave'].simplify(.06).difference(Polygon(fpw).buffer(0)),'paving',0,.16)
grass=RC['grass'].simplify(.07).buffer(0); slab(RC['sand'].simplify(.07).buffer(0),'sand',0,.15); slab(grass,'grass',.15,.03,None,3.); GRASS=[]
for q in shapely.get_parts(grass.intersection(sbox(0,-190,240,0))): 
    if q.geom_type=='Polygon' and q.area>25: GRASS.append([tuple(p) for p in q.simplify(.3).exterior.coords[:-1]])
G.poly('kerb',orient([(29.4,-23.85),(428,-23.85),(428,-24.05),(30.05,-24.05)]),.24,0)
own=[(BX+30.6,BY+1.2),(BX+38,BY+1.2),(BX+38,BY+31),(BX+.5,BY+31),(BX+.5,BY+22.8),(BX+30.6,BY+22.8)]; G.poly('grass',own,.17,.02); GRASS.append(own)
for q in shapely.get_parts(RC['lake']):
    if q.geom_type=='Polygon' and q.area>60 and q.distance(Point(*CIB))>30: q=q.simplify(.3); flat(G,'lake',q.buffer(.3),.10); slab(q.buffer(1.1,join_style='mitre').difference(q),'granite',.0,.34)
# a ring round the city: under the building this huge plane would win against the lobby floor, its depth is too coarse up close
_f=[-6500,-3000,-1400,-EXT+4,0,EXT-4,1400,3000,6500]
for a,c in zip(_f[:-1],_f[1:]):
    for b,d in zip(_f[:-1],_f[1:]):
        if a>=-EXT and c<=EXT and b>=-EXT and d<=EXT: continue
        G.add('farground',[(a,b,-.25),(c,b,-.25),(c,d,-.25),(a,d,-.25)],[[0,1,2,3]],None,None)
for q in RC['fgreen']: flat(G,'fargrass',q.difference(sq) if q.intersects(sq) else q,-.05 if math.hypot(q.centroid.x,q.centroid.y)<1600 else 1.)
# ------------------------------------------------------------------ markings
M=Bucket(); zz=.012
def mk(x0,y0,x1,y1): M.add('mark',[(x0,y0,zz),(x1,y0,zz),(x1,y1,zz),(x0,y1,zz)],[[0,1,2,3]],None,None)
for sg in(1,-1):
    for x in np.arange(44,EXT-6,6): 
        if sg<0 and abs(x-374)<46: continue
        for y in(-6.7,-3.4,3.4,6.7): mk(*sorted((sg*x,sg*(x+2.6)))[:1],y-.06,sorted((sg*x,sg*(x+2.6)))[1],y+.06)
    mk(*( (42,-.16,EXT,-.06) if sg>0 else (-326,-.16,-42,-.06))); mk(*((42,.06,EXT,.16) if sg>0 else (-326,.06,-42,.16)))
    for y in np.arange(44,EXT-6,6):
        for x in(-4,4): a,c=sorted((sg*y,sg*(y+2.6))); mk(x-.06,a,x+.06,c)
    a,c=sorted((sg*42,sg*EXT)); mk(-.16,a,-.06,c); mk(.06,a,.16,c)
def zebra(cx,cy,w,ax):
    n=int(w/1.0)
    for i in range(n):
        t=-w/2+.25+i*1.0
        if ax=='x': mk(cx-2,cy+t,cx+2,cy+t+.5)
        else: mk(cx+t,cy-2,cx+t+.5,cy+2)
for sg in(1,-1): zebra(sg*37,0,20,'x'); zebra(0,sg*38,16,'y'); a=sg*40.2; mk(a-.2,(0 if sg<0 else -10),a+.2,(10 if sg<0 else 0)) if False else None
for r in(24.3,27.6):
    for k in range(0,72,2): a=np.radians(np.linspace(k*5,k*5+4.2,4)); V=[(r_*math.cos(t),r_*math.sin(t),zz) for r_ in(r-.06,r+.06) for t in a]; M.add('mark',V,[(i+4,i+5,i+1,i) for i in range(3)],np.tile([0,0,1.],(8,1)),None)
# plaza island: lawn rings, flower beds and granite apron
isl=arc(0,0,ISL,0,360,73)[:-1]; pave(isl); G.poly('grass',arc(0,0,ISL-1.2,0,360,65)[:-1],.18,0,holes=[orient([(-6.5,-19.6),(6.5,-19.6),(6.5,19.6),(-6.5,19.6)])[::-1]] if False else []); G.box('granite',-6.2,-19.4,.1,12.4,38.8,.16)
for a in range(0,360,10):
    if abs(((a+90)%180)-90)<200:
        for k in range(2): x,y=(ISL-2.2)*math.cos(math.radians(a+k*5)),(ISL-2.2)*math.sin(math.radians(a+k*5)); inst('flower',x,y,.18,a,1,['#c8324a','#e0a52e','#f1ede4'][a//10%3])
# ------------------------------------------------------------------ Puerta de Alcala (long axis N-S, faces E/W)
_g=np.load(os.environ.get('GATE_LIT',OUT+'/gate_lit.npz')); P=Bucket(); P.push(0,0,.42,90)      # from gate.py shade
for m in sorted({k[:-2] for k in _g}): P.add(m,_g[m+'.V'],_g[m+'.F'],_g[m+'.N'],_g[m+'.U'],_g[m+'.C'].astype(float))
P.pop(); LM=Bucket(); LM.p.update({k:v[:] for k,v in P.p.items()})
# ------------------------------------------------------------------ skyline landmarks
def tower(x,y,w,d,h,m='towerglass',c='#ffffff',r=0,crown=0):
    LM.push(x,y,0,r); V=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
    for a,b_ in zip(V,V[1:]+V[:1]): L=math.dist(a,b_); LM.add(m,[(*a,0),(*b_,0),(*b_,h),(*a,h)],[[0,1,2,3]],None,[(0,0),(L/12.4,0),(L/12.4,h/20.4),(0,h/20.4)],c)
    LM.box('fwallc',-w/2,-d/2,h,w,d,1.5+crown,col='#8d9296'); LM.pop()
def cib(x,y,w,d,h,st=5,c='#f4f0e6'):
    V=[(x,y),(x+w,y),(x+w,y+d),(x,y+d)]; f=max(1,round((h-5.5)/3.4)); R_=rows(f); k=h/R_[-1][1]
    for a,b_ in zip(V,V[1:]+V[:1]): wall(LM,a,b_,[(q[0]*k,q[1]*k,*q[2:]) for q in R_],st,c)
    LM.box('limestone',x-.45,y-.45,h,w+.9,d+.9,1.1)
def pinn(x,y,z,s=1): LM.lathe('limestone',x,y,z,[(.9*s,0),(.9*s,1.5*s),(.5*s,2*s),(.6*s,3*s),(.1*s,6*s),(0,7*s)],6)
def archw(x,y,z,w,h,m='fglassd',n=8):
    """dark arched opening on a front that faces -y"""
    P=[(x-w/2,z),(x+w/2,z)]+[(x+w/2*math.cos(a),z+h-w/2+w/2*math.sin(a)) for a in np.linspace(0,math.pi,n)]; LM.add(m,[(a,y,b_) for a,b_ in P],[(0,k,k+1) for k in range(1,len(P)-1)],np.tile([0,-1.,0],(len(P),1)),None)
def dome(x,y,z,r,drum,m='slate',c='#ffffff',st='limestone'):
    LM.lathe(st,x,y,z,[(r*1.02,0),(r*1.02,drum*.9),(r*1.1,drum*.92),(r*1.1,drum)],20,col=c); LM.lathe(m,x,y,z+drum,[(r*math.cos(a),r*1.08*math.sin(a)) for a in np.linspace(0,1.36,8)],20); t=z+drum+r*1.055; LM.lathe(st,x,y,t,[(r*.2,0),(r*.2,r*.32),(r*.24,r*.34),(r*.05,r*.6),(.04,r*.95)],8,col=c)
    for a in np.linspace(0,2*math.pi,9)[:-1]: LM.push(x,y,z,math.degrees(a)); archw(0,-r*1.03,drum*.15,r*.32,drum*.68,n=5); LM.pop()
# Palacio de Cibeles: white, two wings, a cluster of towers, dozens of pinnacles. Its front looks at the fountain
LM.push(-279,-93,0,225.6)
cib(-15,-6,30,22,33); cib(-27,14,54,44,25); [archw(x,-6.12,1.2,6.2,15,n=10) for x in(-8.6,0,8.6)]; [archw(x,-6.12,19.5,3.0,8.5) for x in(-10,-5,0,5,10)]
for sd in(1,-1):
    cib(sd*19.5-4.6,-9,9.2,9.2,43); [archw(sd*19.5+k,-9.12,33,1.7,7.5) for k in(-2.4,0,2.4)]; pinn(sd*19.5,-4.4,44,1.9); [pinn(sd*19.5+a,-4.4+b_,44,.8) for a in(-4,4) for b_ in(-4,4)]
    LM.push(sd*24,-4,0,-sd*24); w0=0 if sd>0 else -46; cib(w0,0,46,14,22.5); [pinn(w0+3+k*5.7,.4,23.5,.5) for k in range(8)]; [archw(w0+5+k*7.2,-.12,1.,4.2,9.5) for k in range(6)]; tx=(46 if sd>0 else -46); cib(tx-4.4,-1.6,8.8,8.8,31); [pinn(tx+a,2.8+b_,32,.75) for a in(-3.8,3.8) for b_ in(-3.8,3.8)]; pinn(tx,2.8,32,1.5); LM.pop()
LM.lathe('limestone',0,8,30,[(9,0),(9,17),(9.8,17.4),(9.8,18.6),(7.2,18.8),(7,27),(7.7,27.3),(7.7,28.3),(4.6,28.6),(4.2,35),(4.9,35.3),(4.6,36.2),(1.6,38.5),(1.2,41),(.25,42.5),(.12,47)],8,smooth=False)
for a in np.linspace(0,2*math.pi,9)[:-1]:
    a+=math.pi/8; pinn(9.2*math.cos(a),8+9.2*math.sin(a),48.4,.85); pinn(7*math.cos(a),8+7*math.sin(a),58,.65); pinn(4.2*math.cos(a),8+4.2*math.sin(a),66,.4); LM.push(0,8,0,math.degrees(a)+22.5); archw(0,-8.45,33,3.2,11); archw(0,-6.75,49.5,2.5,7); LM.pop()
for x in np.linspace(-13,13,7): pinn(x,-5.4,34,.6)
LM.pop()
# San Manuel y San Benito: white stone, big dome, slender bell tower
LM.push(232,46,0,0); cib(-13,-16,26,34,13,5,'#efeadf'); [LM.box('limestone',x-3,y-3,0,6,6,16.5) for x in(-10.5,10.5) for y in(-6,13)]; [LM.lathe('copper',x,y,16.5,[(3.4,0),(2.2,2),(.2,3.2)],8) for x in(-10.5,10.5) for y in(-6,13)]; dome(0,3,13,9.3,7.5,'copper'); archw(0,-16.15,0,5.6,9.6); LM.box('limestone',-17.5,-17.5,0,6.4,6.4,30); [archw(-14.3+k,-17.65,21,1.3,6.5) for k in(-1.6,0,1.6)]; LM.lathe('limestone',-14.3,-14.3,30,[(3.5,0),(3.5,1),(2.8,1),(2.8,7),(3.3,7.2),(3.3,7.8)],8,smooth=False); LM.lathe('copper',-14.3,-14.3,37.8,[(3.2,0),(1.6,3.2),(.1,7.5)],8); LM.pop()
# Metropolis
LM.push(-751,-36,0,0); cib(-14,-12,28,30,30); LM.lathe('fstonew',10,-6,0,[(9,0),(9,30),(9.6,30.3),(9.6,31.5),(8.6,31.6),(8.4,38),(9,38.3),(9,39)],24); LM.lathe('slate',10,-6,39,[(8.4,0),(8.2,2),(7.2,5),(5,8.4),(2.6,10.4),(2.2,11)],24); LM.lathe('gold',10,-6,50,[(2.3,0),(2.3,.5),(1.4,.8),(1.3,3),(1.6,3.2),(.6,4.2)],12)
[LM.tube('gold',[(10+8.3*math.cos(a),-6+8.3*math.sin(a),39),(10+7.1*math.cos(a),-6+7.1*math.sin(a),44),(10+2.7*math.cos(a),-6+2.7*math.sin(a),49.4)],.18,4) for a in np.linspace(0,6.283,13)[:-1]]; LM.cushion('bronzest',10,-6,56,1.4,1.4,3.2,n=8,p=2.4); [LM.cushion('bronzest',10+s_*1.9,-5.6,57.2,3.2,.5,1.6,n=8,p=2.6,ry=-s_*28) for s_ in(-1,1)]; LM.sphere('bronzest',10,-6,58.1,.55,10); LM.pop()
# Telefonica on Gran Via: stepped cream tower with the clock
LM.push(*RC['xy']['telefonica'],0,-12); cib(-17,-15,34,30,52,5,'#dccfb8'); cib(-10,-10,20,20,72,5,'#dccfb8'); cib(-5.5,-5.5,11,11,82,5,'#dccfb8'); LM.lathe('fstonew',0,0,83,[(4,0),(3.4,3),(1,6),(.3,10)],8); LM.pop()
# Torre de Valencia behind the park: brown concrete, three wings
LM.push(812,-41,0,18); [(LM.push(0,0,0,a),cib(-9,3,18,19,h,4,'#94765e'),LM.pop()) for a,h in((0,92),(120,84),(240,88))]; cib(-6,-6,12,12,97,2,'#94765e'); LM.pop()
# Torres de Colon: two hung towers under one roof
LM.push(-240,663,0,8)
for x in(-15.5,15.5): tower(-240+x*math.cos(math.radians(8)),663+x*math.sin(math.radians(8)),22,24,88,'towerglass','#9c8168',8)
tower(-240,663,56,26,16,'towerglass','#c3cdd2',8); LM.pop()
# north: towers with their real outlines. Colour by name
def tower_poly(q):
    k=q.get('k',1.); n=q['n']; tint=[('Picasso','#e4e7e6'),('Europa','#6f7d86'),('BBVA','#8d5a3c'),('Cristal','#a9bfcb'),('Moeve','#c3cbd0'),('PwC','#8fa6b4'),('Emperador','#b9c4c8'),('Caleido','#d7dde0'),('Mahou','#8b98a0'),('Madrid','')]; c=next((c for a,c in tint if a in n),None); glass=bool(c) and k<=1. or 'Torre' in n and 'Madrid' not in n and 'Praga' not in n
    brick=['#b58a70','#c9b79c','#a87a62','#d6cab5','#bfa78c'][R.integers(5)]
    for P,z0,z1 in(q['parts'] or [(q['p'],0,(4.8+3.4*(q['f']-1)+.7) if q['f']*3.4>30 else q['f']*3.4)]):
        for P in shapely.get_parts(P.simplify(.8)):
            if P.geom_type!='Polygon' or z1-z0<1.5: continue
            C=np.array(shapely.geometry.polygon.orient(P).exterior.coords)
            for a,b_ in zip(C[:-1],C[1:]):
                L=math.dist(a,b_)
                if glass: LM.add('towerglass',[(*a,z0),(*b_,z0),(*b_,z1),(*a,z1)],[[0,1,2,3]],None,[(0,0),(L/12.4/k,0),(L/12.4/k,(z1-z0)/20.4/k),(0,(z1-z0)/20.4/k)],c or '#a9b4ba')
                else: f=max(1,round((z1-z0)/3.4/k)); R_=rows(f); m=(z1-z0)/R_[-1][1]; wall(LM,a,b_,[(v[0]*m,v[1]*m,*v[2:]) for v in R_],5 if 'España' in n else 4 if R.random()<2 and 'Madrid' not in n else 0,'#c08f74' if 'España' in n else '#dcd2c2' if 'Madrid' in n else brick,z0)
            flat(LM,'roofflat',P,z1,'#a9a49c')
for q in TOWERS: tower_poly(q)
for name,s_ in(('Puerta de Europa Oeste',1),('Puerta de Europa Este',-1)):   # leaning KIO towers
    q=RC['lm'][name][0]['poly'].centroid; h=92; k=s_*25; V=np.array([[-15,-15],[15,-15],[15,15],[-15,15]],float)
    for i in range(4): a,b_=V[i],V[(i+1)%4]; LM.add('towerglass',[(q.x+a[0],q.y+a[1],0),(q.x+b_[0],q.y+b_[1],0),(q.x+b_[0]+k,q.y+b_[1],h),(q.x+a[0]+k,q.y+a[1],h)],[[0,1,2,3]],None,[(0,0),(3,0),(3,5.6),(0,5.6)],'#5f666b')
    LM.add('roofflat',[(q.x+a[0]+k,q.y+a[1],h) for a in V],[[0,1,2,3]])
# Torrespana, the television tower
LM.lathe('concretew',2075,-169,0,[(7,0),(5,10),(4.4,110),(4.4,114),(12,122),(13,124),(13,130),(11,131),(11,136),(8,138),(3,140),(3,176),(1.4,177),(1.2,205),(.5,206),(.3,231)],20); LM.lathe('fglassd',2075,-169,124.5,[(13.1,0),(13.1,4)],20)
# old town skyline in the west: cathedral, San Francisco el Grande
x,y=RC['xy']['almudena']; cib(x-16,y-48,32,96,30,5,'#d9d2c4'); dome(x,y,28,10.5,14,'slate','#d9d2c4'); [(cib(x+s_*13-4,y-54,8,8,52,5,'#d9d2c4'),LM.lathe('slate',x+s_*13,y-50,53,[(5,0),(3.4,4),(2.4,5),(2.4,9),(.2,17)],8)) for s_ in(-1,1)]
x,y=RC['xy']['sanfrancisco']; cib(x-24,y-24,48,48,22,0,'#d8c2a2'); dome(x,y,22,17,10,'slate','#d8c2a2')
# monument to Alfonso XII on the shore of the Retiro lake
def monument():
    x,y=RC['xy']['monumento']; e=RC['est']; c=e.centroid; mn=e.minimum_rotated_rectangle; C=np.array(mn.exterior.coords); d=np.diff(C,axis=0)[:2]; l=np.hypot(*d.T); s_=d[np.argmin(l)]/l.min(); s_=s_ if s_@[x-c.x,y-c.y]>0 else -s_; q=np.array([c.x,c.y])+s_*(l.min()/2-4); LM.push(q[0],q[1],0,math.degrees(math.atan2(s_[1],s_[0]))-90)
    t=np.linspace(0,math.pi,30); [LM.lathe('limestone',36*math.cos(a)*sc,24*math.sin(a)*sc,1.6,[(.7,0),(.5,.5),(.42,6.4),(.65,7)],7) for a in t for sc in(1,.9)]; LM.tube('limestone',[(34.4*math.cos(a),22.9*math.sin(a),9.3) for a in t],2.1,4); LM.lathe('limestone',0,6,0,[(16,0),(16,.6),(14,.6),(14,1.2),(12,1.2),(12,1.8),(0,1.8)],28); LM.box('limestone',-5,1,1.8,10,10,5); LM.box('limestone',-3,3,6.8,6,6,15); LM.box('limestone',-3.6,2.4,21.8,7.2,7.2,.8); LM.box('limestone',-1.4,4.4,22.6,2.8,3.4,1.6); LM.cushion('bronzest',0,6,26.0,4.6,1.5,2.0,n=8,p=2.6,rz=90); LM.cushion('bronzest',0,6,27.6,1.1,1.0,2.0,n=8,p=2.6)
    [LM.cushion('bronzest',s__*7.6,2,3.4,2.6,2.0,2.8,n=6,p=2.6) for s__ in(-1,1)]; LM.pop()
monument()
# Cibeles fountain in its roundabout
pave(arc(CIB[0],CIB[1],14,0,360,48)[:-1]); LM.push(CIB[0],CIB[1],.1,180); LM.lathe('limestone',0,0,0,[(10,0),(10,.9),(9.4,.9),(9.2,.55),(0,.55)],36); LM.lathe('lake',0,0,.62,[(9.3,0),(0,.01)],24); LM.cushion('limestone',0,0,1.6,4.6,3.2,2.6,n=8,p=3,wr=.06); LM.box('limestone',-1.6,-1,2.2,3.0,2,1.0,r=.2); LM.cushion('limestone',-.2,0,4.1,1.3,1.1,2.2,n=8,p=2.4); LM.sphere('limestone',-.1,0,5.5,.42,10); [(LM.cushion('limestone',3.6,y,1.9,2.6,.9,1.2,n=8,p=2.6),LM.cushion('limestone',4.9,y,2.5,.8,.7,1.0,n=6,p=2.4)) for y in(-.9,.9)]; LM.pop()
# mountains (Sierra de Guadarrama), ring segment N-W
n=160; an=np.linspace(math.radians(70),math.radians(200),n); hh=np.zeros(n)
for k,a in((3,1),(7,.6),(15,.35),(31,.2),(63,.1)): hh+=a*np.sin(an*k*1.7+k)
hh=(hh-hh.min())/(hh.max()-hh.min()); hh=(120+300*hh**1.3)*np.sin(np.linspace(0,math.pi,n))**.5; V=np.zeros((n,5,3))
for j,(r_,k) in enumerate(((5600,0),(5750,.45),(5900,.78),(6050,1),(6200,.9))): V[:,j,0]=r_*np.cos(an); V[:,j,1]=r_*np.sin(an); V[:,j,2]=hh*k+40*np.sin(an*90+j*2)*(k*.4)
LM.sheet('sierra',V)
# ------------------------------------------------------------------ street furniture + trees
b=mod('lamp'); b.lathe('ironb',0,0,0,[(.22,0),(.22,.3),(.14,.5),(.1,.9),(.075,1.2),(.06,4.2),(.09,4.3),(.05,4.5)],12); b.tube('ironb',[(-.75,0,4.55),(-.4,0,4.42),(0,0,4.5),(.4,0,4.42),(.75,0,4.55)],.03,6)
for x,z in((-.75,4.55),(.75,4.55),(0,4.95)): b.lathe('lampglass',x,0,z+.08,[(.09,0),(.17,.4),(.17,.42)],6,smooth=False); b.lathe('ironb',x,0,z+.5,[(.21,0),(.08,.14),(.02,.26)],6); b.lathe('ironb',x,0,z,[(.03,-.06),(.1,.08)],6)
b=mod('bench'); [b.box('teakc',-.9,-.05+i*.11,.44,1.8,.09,.03) for i in range(4)]; [b.box('teakc',-.9,.40+i*.02,.55+i*.13,1.8,.03,.1) for i in range(3)]; [b.box('ironb',x,-.05,0,.05,.5,.44) for x in(-.75,.7)]; [b.box('ironb',x,.42,.4,.05,.04,.5) for x in(-.75,.7)]
b=mod('traffic'); b.cyl('ironb',0,0,0,.06,3.0,10); b.box('ironb',-.16,-.24,2.2,.32,.24,.95,r=.05); [b.disc if False else b.tube(m,[(0,-.24,z),(0,-.265,z)],.1,14) for m,z in(('tl_r',2.98),('tl_a',2.68),('tl_g',2.38))]
b=mod('bollard'); b.lathe('ironb',0,0,0,[(.09,0),(.08,.7),(.1,.74),(.07,.85),(0,.9)],10)
b=mod('bin'); b.cyl('fdoor',0,0,.25,.2,.7,14); b.cyl('ironb',0,0,0,.05,.3,8)
b=mod('flower'); 
TAU=2*math.pi; _q=np.random.default_rng(77)
for i in range(64):                                    # small open blossoms: five petals round a darker heart, each looking its own way
    a=_q.uniform(0,TAU); r_=1.02*math.sqrt(_q.random()); c0=np.array([r_*math.cos(a),r_*math.sin(a),.24-.16*r_*r_+_q.uniform(-.03,.07)]); n=np.array([.45*math.cos(a)*r_,.45*math.sin(a)*r_,1.])+_q.normal(size=3)*.28; n/=np.linalg.norm(n); u=np.cross(n,[0,1,.1]); u/=np.linalg.norm(u); w=np.cross(n,u); s=_q.uniform(.034,.055); t=np.arange(10)*TAU/10; k=np.where(np.arange(10)%2,.62,1.); V=np.vstack([c0,[c0+(u*math.cos(x)+w*math.sin(x))*s*m+n*s*.35*m for x,m in zip(t,k)]]); b.add('petal',V,[[0,1+q,1+(q+1)%10] for q in range(10)],np.tile(n,(11,1)),None,np.vstack([[.45]*3]+[[_q.uniform(.8,1.05)]*3]*10))
b.lathe('leafy',0,0,-.05,[(1.1,0),(.9,.18),(0,.26)],10)
b=mod('metro'); b.cyl('ironb',0,0,0,.06,3.4,10); b.push(0,-.05,3.1); b.add('metrosign',[(-.75,0,0),(0,0,-.5),(.75,0,0),(0,0,.5)],[[0,1,2,3]],None,[(0,.5),(.5,0),(1,.5),(.5,1)]); b.add('metrosign',[(-.75,.03,0),(0,.03,-.5),(.75,.03,0),(0,.03,.5)],[[3,2,1,0]],None,[(1,.5),(.5,0),(0,.5),(.5,1)]); b.pop(); [b.box('fstone',x,0 if False else .6,0,.2,4.4,1.0) for x in(-1.6,1.4)]; b.box('fstone',-1.6,4.8,0,3.2,.2,1.0); b.add('blackhole',[(-1.4,.6,.02),(1.4,.6,.02),(1.4,4.8,.02),(-1.4,4.8,.02)],[[0,1,2,3]])
b=mod('cafe'); import furn as FU; FU.scan(b,'table')
for a in(20,140,260): t=math.radians(a); FU.scan(b,'chair',.68*math.cos(t),.68*math.sin(t),0,a-90)
b=mod('umbrella'); b.cyl('fstone',0,0,0,.25,.08,12); b.cyl('teakc',0,0,0,.025,2.5,6); t=np.linspace(0,2*math.pi,9); b.sheet('awnc',np.array([[(1.6*k*math.cos(a),1.6*k*math.sin(a),2.6-.45*k) for a in t] for k in(.02,.5,1)]),two=True,col='#f0e8d8')
b=mod('busstop'); b.box('ironb',-2,.6,0,.06,.06,2.4); b.box('ironb',1.94,.6,0,.06,.06,2.4); b.box('fglassd',-2,.62,.3,4,.02,1.9); b.box('ironb',-2.1,-.7,2.4,4.2,1.5,.08); b.box('teakc',-1.4,.2,.45,2.2,.35,.04); b.box('fframe',1.96,-.5,.4,.08,1.1,1.8,col='#9db4bd')
def tree(name,h,cr,ch,n,trunk=.17,flat=1.,seed=0,far=False,card=.33):
    """plane tree: forked trunk, limbs, branch tips carrying scanned leaf clusters (2x2 atlas)"""
    b=mod(name); q=np.random.default_rng(seed); lite=far and card>.5; mid_=not far and n<500; zt=h-ch; ax=np.array([cr,cr,ch*.5*flat]); C=np.array([0,0,zt+ch*.52]); tips=[]
    b.tube('bark',[(0,0,-.1),(0,0,.12),(.02,.02,zt*.5),(.07,-.05,zt*1.02),(.1,0,zt+ch*.35)],[trunk*1.7,trunk*1.18,trunk,trunk*.86,trunk*.4],4 if lite else 6 if far or mid_ else 10,cap=False,col='#cfc6b8')
    m=5 if far else 9
    for i in range(m):
        a=i*2.39996+q.uniform(-.3,.3); el=q.uniform(-.55,.95) if i<m-2 else q.uniform(.8,1.); e=C+ax*np.array([math.cos(a)*math.sqrt(1-min(el*el,.96)),math.sin(a)*math.sqrt(1-min(el*el,.96)),el])*q.uniform(.6,.82); s0=np.array([.08,-.02,zt*q.uniform(.82,1.)+ch*.22*(i/m)]); mid=(s0+e)/2+[0,0,.05*cr+.25]; lite or (b.tube('bark',[s0,mid,e],[trunk*.55,trunk*.3,trunk*.1],4 if mid_ else 3,cap=False,col='#7d7468') if far or mid_ else b.tube('bark',[s0,mid*.6+s0*.4,mid,e],[trunk*.55,trunk*.42,trunk*.3,trunk*.1],6,cap=False,col='#7d7468')); tips.append((e,q.uniform(.40,.58)))
        if not far:
            for k in range(3): u=q.normal(size=3); u/=np.linalg.norm(u); u[2]=abs(u[2])*.7; e2=e+u*ax*.32; mid_ or b.tube('bark',[mid+(e-mid)*q.uniform(.1,.6),e2],[trunk*.16,trunk*.04],4,cap=False,col='#6d655a')
    tips.append((C+[0,0,ch*.12],.62)); tips+=[(np.array([cr*.42*math.cos(a+seed),cr*.42*math.sin(a+seed),zt+ch*.13]),.40) for a in((0,2.1,4.2) if not far else (0,3.1))]
    for i in range(n):
        c,rr=tips[i%len(tips)]; u=q.normal(size=3); u/=np.linalg.norm(u); p=c+u*np.array([cr,cr,ch*.42*flat])*rr*q.uniform(.55,1.); e=(p-C)/ax; l=np.linalg.norm(e); 
        if l>1.08: p=C+(p-C)*1.08/l; e=(p-C)/ax; l=1.08
        nn=e/(l+1e-6); nn=nn*.6+u*.55+[0,0,.22]; nn/=np.linalg.norm(nn); t=np.cross(nn,q.normal(size=3)); t/=np.linalg.norm(t); f=nn+q.normal(size=3)*.45; f/=np.linalg.norm(f); t=np.cross(f,t); t/=np.linalg.norm(t); w=np.cross(f,t); s=q.uniform(.8,1.2)*(cr*card if not far else cr*.42)
        ao=np.clip(.22+.60*l**1.6+.24*(p[2]-C[2])/ch,.16,1.); U,W_=(q.integers(2)/2,q.integers(2)/2) if q.random()>.0 else (0,0); V=np.array([p-t*s-w*s,p+t*s-w*s,p+t*s+w*s,p-t*s+w*s]); V[:,2]-=.10*s; g=[(U+.004,W_+.496),(U+.496,W_+.496),(U+.496,W_+.004),(U+.004,W_+.004)]
        k=np.tile(np.array([ao*q.uniform(.86,1.12)]*3),(4,1)); vn=nn+0*V; vn=nn*1.+ (V-p)/s*.35; vn/=np.linalg.norm(vn,axis=1,keepdims=True); b.add('leaves',V,[[0,1,2,3]],vn,g,k)
tree('tree0',11.5,3.9,7.4,1500,.19,seed=1,card=.20); tree('tree1',9.6,3.3,6.2,1250,.16,seed=2,card=.20); tree('tree2',7.0,2.3,4.4,900,.11,seed=3,card=.21);   # the f versions stand further away
tree('tree0f',11.5,3.9,7.4,420,.19,seed=1); tree('tree1f',9.6,3.3,6.2,340,.16,seed=2); tree('tree2f',7.0,2.3,4.4,220,.11,seed=3); tree('tree3',12,5.2,7.8,120,.24,seed=4,far=True); tree('tree4',11,4.6,4.2,90,.22,flat=.8,seed=5,far=True)
# loose shrubs under the park trees
for kk in(0,1,2):
    b=mod(f'shrub{kk}'); q=np.random.default_rng(60+kk); hs=(1.5,1.0,2.1)[kk]; ws=(1.3,1.1,1.5)[kk]
    for i in range((90,70,110)[kk]):
        u=q.normal(size=3); u[2]=abs(u[2]); u/=np.linalg.norm(u); lo=.55+.45*q.random(); p=u*[ws,ws,hs]*lo+[0,0,.05]; nn=u*.7+q.normal(size=3)*.3+[0,0,.25]; nn/=np.linalg.norm(nn); t=np.cross(nn,q.normal(size=3)); t/=np.linalg.norm(t); w=np.cross(nn,t); s_=q.uniform(.26,.42); U,W_=q.integers(2)/2,q.integers(2)/2; V=np.array([p-t*s_-w*s_,p+t*s_-w*s_,p+t*s_+w*s_,p-t*s_+w*s_]); a=np.clip(.25+.75*p[2]/hs*lo,.16,1.)*q.uniform(.85,1.12); b.add('leaves',V,[[0,1,2,3]],np.tile(nn,(4,1)),[(U+.004,W_+.496),(U+.496,W_+.496),(U+.496,W_+.004),(U+.004,W_+.004)],np.full((4,3),a))
# mid and far trees: a few big cards, or just a crown
tree('tree5',10.5,3.9,6.8,40,.2,seed=6,far=True,card=.6); tree('tree6',12,4.8,7.6,46,.22,seed=7,far=True,card=.6)
b=mod('blob'); q=np.random.default_rng(8); _t=np.linspace(0,2*math.pi,6); b.sheet('crown',np.array([[(rr*math.cos(a)*(1+.18*math.sin(a*3+zz)),rr*math.sin(a)*(1+.18*math.cos(a*2+zz)),zz) for a in _t[::-1]] for rr,zz in((1.6,1.6),(4.1,4.0),(4.1,7.0),(2.5,9.3),(.2,9.9))]))
b=mod('verja'); [b.box('ironb',.12+k*.158,-.012,.45,.024,.024,2.0) for k in range(18)]; [b.box('ironb',0,-.02,z,3.0,.04,.05) for z in(.55,2.2)]; b.box('granite2',0,-.16,0,3.0,.32,.46); b.box('granite2',-.22,-.22,0,.44,.44,2.75); b.box('granite2',-.3,-.3,2.75,.6,.6,.16); b.lathe('granite2',0,0,2.91,[(.2,0),(.24,.16),(.0,.4)],8)
# clipped box hedge, three metres of it
b=mod('hedge'); q=np.random.default_rng(31); b.box('leafy',-1.5,-.24,0,3.0,.48,.62,r=.08)
for i in range(330):
    f=q.integers(5); u=q.uniform(-1.5,1.5); p,nn=((u,-.27,q.uniform(.05,.72)),(0,-1,.25)) if f<2 else ((u,.27,q.uniform(.05,.72)),(0,1,.25)) if f<4 else ((u,q.uniform(-.25,.25),.70),(0,0,1.)); nn=np.array(nn,float)+q.normal(size=3)*.35; nn/=np.linalg.norm(nn); t=np.cross(nn,q.normal(size=3)); t/=np.linalg.norm(t); w=np.cross(nn,t); s_=q.uniform(.10,.17); p=np.array(p); U,W_=q.integers(2)/2,q.integers(2)/2*0+.5; V=np.array([p-t*s_-w*s_,p+t*s_-w*s_,p+t*s_+w*s_,p-t*s_+w*s_]); a=np.clip(.35+.75*p[2]/.7,.2,1.)*q.uniform(.85,1.1); b.add('leaves',V,[[0,1,2,3]],np.tile(nn,(4,1)),[(U+.004,W_+.496-.5*0),(U+.496,W_+.496),(U+.496,W_+.004),(U+.004,W_+.004)],np.full((4,3),a))
for x in np.arange(33,150,3.0): inst('hedge',x+1.5,-25.1,.16,0,1)
def okp(x,y): return not shapely.contains_xy(cwj,x,y) and not shapely.contains_xy(bb,x,y)
def free(x,y): return not shapely.contains_xy(cwj,x,y)
def T(x,y,ks=(0,1),z=.16,s=None):
    if not okp(x,y): return
    d=math.hypot(x-14,y-10); small=2 in ks; ks=ks if d<(300 if small else 230) else (3,3,4) if d<420 and not small else (5,6); s=(s or 1)*(.74 if small and d>=300 else 1)
    inst(f'tree{R.choice(ks)}',x,y,z,R.uniform(0,360),(s or 1)*R.uniform(.88,1.12),['#ffffff','#e6efcf','#f3e9c4','#dfe8d4'][R.integers(4)])
for x in np.arange(56,EXT-20,9.5): T(x,12.4); T(x+4.5,18.2) if x>112 else None
for x in np.arange(40,EXT-20,9.5): T(x,-12.6); T(x+4,-18.8)
for x in np.arange(-40,-EXT+20,-9.5): T(x,12.4); T(x,-12.4)
for y in np.arange(52,EXT-20,9.5): T(10.4,y+4); T(-10.6,y)
for y in np.arange(-44,-EXT+20,-9.5): T(10.6,y); T(-10.6,y)
T(33.5,12.4,(2,),s=.95); T(45,12.4,(2,),s=.95); T(10.5,43,(2,),s=.95)
for y in(9,14): [inst('tree2',BX+34.5,BY+y0,.16,R.uniform(0,360),R.uniform(.88,1.12),'#ffffff') for y0 in(4,11,18,25)] if y==9 else [inst('tree2',BX+x0,BY+27,.16,R.uniform(0,360),R.uniform(.88,1.12),'#e6efcf') for x0 in(6,14,22,29)]
for x,y in((57.5,30),(57.5,38.5),(57.5,47),(50,58),(41.5,60),(33,60),(24.5,58)): T(x,y,(1,2),s=.9)
for x,y in((50,51.5),(30,53)): inst('cafe',x,y,.16,R.uniform(0,90)); inst('umbrella',x,y,.16); inst('cafe',x+3.4,y+.8,.16,R.uniform(0,90))
for x,y,r_ in((57.4,34.2,90),(57.4,42.8,90),(45.8,59.6,180),(37.3,60.6,180)): inst('bench',x,y,.16,r_)
for x,y in((60,27),(59.5,51),(29,61.5),(46,62)): inst('lamp',x,y,.16,0)
for x,y in RC['park']: T(x,y,(0,3,1) if math.hypot(x,y)<140 else (3,3,4),.17)
for x,y in RC['street']: T(x,y,(1,2),.16,.86)
for x,y in RC['blvd']: T(x,y,(0,3),.0,1.15)
TI=['#ffffff','#dfe8d4','#e6d9a8','#cfe0c0','#c4d2b0']
for k,(x,y) in enumerate(RC['fart']):                  # parks and avenues further out
    if k%2==0 or math.hypot(x,y)<1500: INST.setdefault('blob',[]).append([round(x),round(y),0,int(R.integers(360)),round(float(R.uniform(.8,1.35)),2),TI[R.integers(5)]])
RS=np.random.default_rng(77); pgr=RC['grass'].buffer(-1.2); shapely.prepare(pgr)
for _ in range(260):     # in groups, away from the paths
    x,y=RS.uniform(26,260),RS.uniform(-260,-27)
    if x<62 and y>-44: continue
    for _ in range(RS.integers(2,6)):
        u,v=x+RS.normal()*2.2,y+RS.normal()*2.2
        if shapely.contains_xy(pgr,u,v): inst(f'shrub{RS.integers(3)}',u,v,.16,RS.uniform(0,360),RS.uniform(.7,1.25),['#ffffff','#dfe8d4','#e6d9a8','#cfe0c0'][RS.integers(4)])
# the iron fence round the Retiro
def fence(x,y,a): inst('verja',x,y,.16,a)
for x in np.arange(33,420,3.0): fence(x,-24.35,0) if not any(abs(x+1.5-g)<4.5 for g in(66,168,300)) else None
for y in np.arange(-36,-420,-3.0): fence(21.7,y,-90) if not any(abs(y-1.5-g)<4.5 for g in(-80,-215,-330)) else None
for sg in(1,-1):
    for x in np.arange(48,600,19): [inst('lamp',a,b_,.16,0) for a,b_ in((sg*x+4.7,10.9),(sg*x,-10.9)) if free(a,b_)]
    for y in np.arange(48,600,21): [inst('lamp',a,b_,.16,90) for a,b_ in((8.9,sg*y),(-8.9,sg*y)) if free(a,b_)]
for a in(35,55,125,145,215,235,305,325): inst('lamp',32.2*math.cos(math.radians(a)),32.2*math.sin(math.radians(a)),.16,a)
for a in range(20,75,4): x,y=31.9*math.cos(math.radians(a)),31.9*math.sin(math.radians(a)); inst('bollard',x,y,.16)
for x,y,r in((36,13,180),(60,13,180),(-46,13,180),(-46,-13.2,0),(46,-14,0),(70,-14,0),(12.6,50,90),(-12.4,-50,-90),(100,13,180)): inst('bench',x,y,.16,r)
for x,y in((40.5,11.3),(-34,-11.3),(9.2,42.5),(-9.2,-42),(80,11.3)): inst('bin',x,y,.16)
for x,y,r in((34.4,10.7,90),(-34.4,-10.7,-90),(-8.7,35.2,0),(8.7,-35.2,180),(39.8,-10.6,-90),(-39.8,10.6,90)): inst('traffic',x,y,.16,r)
inst('metro',-15,-26.8 if False else -30,.16,40); inst('metro',62,14,.16,90); inst('busstop',86,11.8,.16,180); inst('busstop',-86,-11.8,.16,0)
for x,y in((28.6,16.0),(25.4,17.8),(22.6,20.3),(18.9,24.4),(17.3,28.0),(15.6,31.6),(31.8,17.6),(15.4,35.4)): inst('cafe',x,y,.16,R.uniform(0,90)); inst('umbrella',x,y,.16) if R.random()<.75 else None
for x,y in((-28,18),(-24,20),(-32,15.5),(-28,-16.5),(-24,-20)): inst('cafe',x,y,.16,R.uniform(0,90)); inst('umbrella',x,y,.16)
# parked cars: along Serrano and Alfonso XII and in the real side streets
kn=['sedan','hatch','suv','van','mini']; CC=['#e9e9e6','#1a1c1f','#6d7276','#b9bdc1','#7c1a1e','#1f3557','#3a4238','#d8d4c8']
def park(x,y,a): inst('P'+kn[R.choice(5,p=[.24,.30,.26,.05,.15])],x,y,0,a+(180 if R.random()<.12 else 0),1,CC[R.choice(8,p=[.24,.18,.15,.15,.05,.09,.04,.10])])
for y in list(np.arange(60,560,5.9))+list(np.arange(-60,-560,-5.9)):
    for x,a in((7.05,90),(-7.05,-90)):
        if R.random()<.62 and all(not shapely.contains_xy(cw,x+math.copysign(2.4,x),y+k) for k in(-4,0,4)): park(x,y,a)
for x,y,a in RC['spots']: park(x,y,a)
# ------------------------------------------------------------------ vehicles: three levels each (near, across the street, from above)
for i_,k in enumerate(kn+['taxi']):
    for l_,pre in enumerate(('C','LC','MC')): b=mod(pre+k); carbody.car(b,'sedan' if k=='taxi' else k,taxi=k=='taxi',lod=l_,style=i_)
b=mod('Cbus'); cars.bus(b); b=mod('Cmoto'); cars.moto(b)
import fast_simplification
for k in('Cbus','Cmoto'):
    o=mod('L'+k); 
    for (m,lm),(V,N,uv,c,F,l) in MOD[k].merged().items():
        if m in('chrome','plate','busled'): continue
        _,fi,inv=np.unique(np.round(V*5e3).astype(int),axis=0,return_index=True,return_inverse=True); Fw=inv.ravel()[F]; Fw=Fw[(Fw[:,0]!=Fw[:,1])&(Fw[:,1]!=Fw[:,2])&(Fw[:,0]!=Fw[:,2])]; v2,f2=(V[fi],Fw) if len(Fw)<40 else fast_simplification.simplify(V[fi].astype("f4"),Fw.astype("i4"),target_count=max(24,int(len(Fw)*(.07 if m in("alloy","rubber") else .16))),agg=5)
        if len(f2): v2=v2.astype(float); o.add(m,v2,f2,smoothn(v2,f2) if m!='carglass' else 's')
if __name__=='__main__':
    for n,x,y,z,r,sc,c in FACES: INST.setdefault(n,[]).append([round(x,2),round(y,2),round(z,2),round(r,2),round(sc,3),c])
    _in=cw.buffer(-.25); shapely.prepare(_in)
    for k in('cafe','umbrella','bench','bin','bollard','lamp','busstop','metro','traffic','verja'): INST[k]=[q for q in INST[k] if not shapely.contains_xy(_in,q[0],q[1])]      # nothing stands on a carriageway
    pr=[]
    for grp,bk in(('ground',G),('ground',M),*SB.items(),('lm',LM)):
        for q in bucket_prims(bk):
            q['name']=f"{grp}|{q['mat']}"
            if q['mat'] in('fwallc','ironb','acbox','roofflat','paving','sand','grass','fargrass','farground','lake') or grp[:3] in('cit','far') and q['mat']=='fstone': q['uv']=None      # city.js takes these from the map position
            elif grp[:3] in('cit','far'):               # 16 bit: 0..1 stands for 0..32, city.js multiplies again
                q['uv']=None if q['mat']=='rooftile' else q['uv']/32
            pr.append(q)
    for n,bk in MOD.items():
        for q in bucket_prims(bk): q['name']=f"{n}|{q['mat']}"; q['uv']=None if n[-4:]=='Cbus' and q['mat']=='carglass' else q['uv']; pr.append(q)      # glass without uv is the bus saloon
    write_glb(f'{OUT}/city.glb',pr); INST['_grass']=[[[round(float(a),2),round(float(c_),2)] for a,c_ in q] for q in GRASS+[[p_ for p_ in arc(0,0,ISL-3.0,0,360,49)[:-1]]]]; INST['_walk']=RC['walkers'][1:]; json.dump(INST,open(f'{OUT}/city.json','w'),separators=(',',':'))
    tr={n:sum(len(a[4]) for v in b.p.values() for a in v) for n,b in MOD.items()}; print({k:(len(INST.get(k,[])),v) for k,v in tr.items() if INST.get(k) or 'C' in k})
    for n,b in [*SB.items(),('ground',G),('lm',LM)]: print(n,{m:sum(len(a[4]) for a in v) for (m,_),v in b.p.items()})
    print('MB',os.path.getsize(f'{OUT}/city.glb')/1e6,len(FACES))
