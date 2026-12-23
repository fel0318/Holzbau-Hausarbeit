"""Soft goods from a cloth simulation (Blender): pillows, seat and back cushions, duvet and throw. usage: softs.py <out.npz>
Unit pieces, scaled by furn.py. Two or three variants each, so no two look the same."""
import bpy,bmesh,sys,math,numpy as np
OUT=sys.argv[1]; D={}
def sim(V,F,frames,pressure=0,stiff=(8,8,.4),mass=.3,shrink=0.,pin=None,coll=(),grav=1.,seed=0,sew=None,smooth=1,self_=False):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.gravity=(0,0,-9.81*grav)
    me=bpy.data.meshes.new('c'); me.from_pydata([tuple(v) for v in V],sew or [],[tuple(int(i) for i in f) for f in F]); o=bpy.data.objects.new('c',me); sc.collection.objects.link(o)
    m=o.modifiers.new('cl','CLOTH'); s=m.settings; s.quality=8; s.mass=mass; s.tension_stiffness=s.compression_stiffness=stiff[0]; s.shear_stiffness=stiff[1]; s.bending_stiffness=stiff[2]; s.air_damping=2.; s.shrink_min=shrink; s.tension_damping=s.compression_damping=12
    if pressure: s.use_pressure=True; s.uniform_pressure_force=pressure
    if sew: s.use_sewing_springs=True; s.sewing_force_max=30
    if pin is not None: g=o.vertex_groups.new(name='p'); [g.add([int(i)],float(w),'REPLACE') for i,w in pin]; s.vertex_group_mass='p'; s.pin_stiffness=.6
    m.collision_settings.use_collision=True; m.collision_settings.distance_min=.008; m.collision_settings.use_self_collision=self_; m.collision_settings.self_distance_min=.006
    for v,f in coll:
        c=bpy.data.meshes.new('k'); c.from_pydata([tuple(q) for q in v],[],[tuple(int(i) for i in q) for q in f]); k=bpy.data.objects.new('k',c); sc.collection.objects.link(k); k.modifiers.new('k','COLLISION'); k.collision.thickness_outer=.012; k.collision.cloth_friction=12
    m.point_cache.frame_end=frames
    for fr in range(1,frames+1): sc.frame_set(fr)
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P=np.empty(len(e.vertices)*3); e.vertices.foreach_get('co',P); return P.reshape(-1,3)
def boxgrid(w,d,h,n,k):
    bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=n,y_segments=n,size=.5); V=np.array([v.co[:] for v in bm.verts]); F=[[v.index for v in f.verts] for f in bm.faces]; bm.free(); return V,F
def cube(w,d,h,r,n):
    """box with n x n faces on top and bottom, k rows on the sides, rounded"""
    k=max(3,int(n*h/w)+2); g=lambda a:np.linspace(-1,1,a+1); P={};V=[];F=[]
    def idx(p):
        q=tuple(np.round(p,5)); 
        if q not in P: P[q]=len(V); V.append(p)
        return P[q]
    for ax,(a,b,na,nb) in enumerate(((1,2,n,k),(0,2,n,k),(0,1,n,n))):
        for s in(-1,1):
            A,B=g(na),g(nb)
            for i in range(na):
                for j in range(nb):
                    f=[]
                    for u,v in((A[i],B[j]),(A[i+1],B[j]),(A[i+1],B[j+1]),(A[i],B[j+1])): p=np.zeros(3); p[ax]=s; p[a]=u; p[b]=v; f.append(idx(p))
                    F.append(f if (s>0)==(ax!=1) else f[::-1])
    V=np.array(V)*[w/2,d/2,h/2]; I=np.clip(V,-np.array([w/2-r,d/2-r,h/2-r]),np.array([w/2-r,d/2-r,h/2-r])); L=V-I; l=np.linalg.norm(L,axis=1,keepdims=True); V=I+np.where(l>0,L/np.maximum(l,1e-9)*np.minimum(l,r),0); return V,F
def put(k,V,F,uv):
    F=np.array(F); T=np.r_[F[:,[0,1,2]],F[:,[0,2,3]]]; D[k+'.V']=V.astype('f4'); D[k+'.F']=T.astype('i4'); D[k+'.U']=np.asarray(uv,'f4'); print(k,len(V),len(T),np.ptp(V,0).round(3),flush=True)
which=sys.argv[2:] 
R=np.random.default_rng(5)
if 'pillow' in which:       # two squares of cloth sewn along the edge, then filled
    for q in range(3):
        n=17; u=np.linspace(-.5,.5,n+1); X,Y=np.meshgrid(u,u,indexing='ij'); e=(np.abs(X)>.499)|(np.abs(Y)>.499); idx=-np.ones((2,n+1,n+1),int); V=[]
        for s in(0,1):
            for i in range(n+1):
                for j in range(n+1):
                    if s and e[i,j]: idx[1,i,j]=idx[0,i,j]; continue
                    idx[s,i,j]=len(V); V.append((X[i,j],Y[i,j],(.012 if s else -.012)*(not e[i,j])+R.normal()*.003))
        F=[]; 
        for s in(0,1):
            for i in range(n):
                for j in range(n): f=[idx[s,i,j],idx[s,i+1,j],idx[s,i+1,j+1],idx[s,i,j+1]]; F.append(f if s else f[::-1])
        V=np.array(V); P=sim(V,F,42,pressure=[1.5,1.9,1.2][q],stiff=(16,7,.2),mass=.25,shrink=-.02,grav=0); P=(P-P.mean(0))/np.ptp(P,0)[:2].mean(); put(f'pillow{q}',P,F,V[:,:2])
if 'seat' in which:
    for q in range(3):
        V,F=cube(1.,.95,.26,.05,14); V=V+R.normal(size=V.shape)*.0015; pl=np.array([(-1,-1,-.14),(1,-1,-.14),(1,1,-.14),(-1,1,-.14)],float); P=sim(V,F,36,pressure=[3.2,2.6,3.8][q],stiff=(25,12,.6),mass=.4,shrink=-.05,grav=.6,coll=[(pl,[[0,1,2,3]])]); c=(P.max(0)+P.min(0))/2; put(f'seat{q}',(P-c)/np.ptp(P,0),F,V[:,:2]+V[:,2:]*[.7,.7])
if 'bed' in which:       # duvet falls over the mattress and hangs down three sides, then the throw falls over the duvet
    grid=lambda x,y,z:(np.stack([*np.meshgrid(x,y,indexing='ij'),z],-1).reshape(-1,3))
    def quads(nx,ny): I=np.arange((nx+1)*(ny+1)).reshape(nx+1,ny+1); return np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4),I
    B,Bf=cube(2.03,2.16,.46,.06,16); B=B+[0,0,-.245]       # mattress and frame, top at -.015
    for q in range(2):
        nx,ny=46,40; x=np.linspace(-1.38,1.38,nx+1); y=np.linspace(-1.44,.62,ny+1); X,Y=np.meshgrid(x,y,indexing='ij'); V=grid(x,y,.06+.012*np.sin(X*7+q)*np.cos(Y*5)+R.normal(size=X.shape)*.004); F,I=quads(nx,ny)
        P=sim(V,F.tolist(),55,stiff=(12,6,2.2),mass=.5,shrink=-.03,pin=[(i,1.) for i in np.r_[I[6:-6,-1],I[6:-6,-2]]],coll=[(B,Bf)]); put(f'duvet{q}',P,F,V[:,:2])
        fn=np.zeros_like(P); a,b_,c=P[F[:,0]],P[F[:,1]],P[F[:,2]]; n=np.cross(b_-a,c-a); [np.add.at(fn,F[:,k],n) for k in range(4)]; fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-9
        nx,ny=50,16; x=np.linspace(-1.30,1.30,nx+1); y=np.linspace(-.33,.33,ny+1)-.52; X,Y=np.meshgrid(x,y,indexing='ij'); V=grid(x,y,.17+.012*np.sin(Y*26+X*1.5)); V[:,1]+=.03*np.sin(V[:,0]*3+q); G,_=quads(nx,ny)
        T=sim(V,G.tolist(),60,stiff=(10,5,.5),mass=.3,coll=[(P+fn*.022,F.tolist())]); put(f'throw{q}',T,G,V[:,:2]-[0,-.52])
np.savez_compressed(OUT,**D)
