"""Small numpy modelling kit. Z up, metres. A Mesh bucket collects parts per material."""
import bpy, numpy as np, json, struct, math
rng=np.random.default_rng(7)

def hexc(c):
    """sRGB hex / tuple -> linear rgb"""
    if isinstance(c,str):
        c=c.lstrip('#'); c=[int(c[i:i+2],16)/255 for i in (0,2,4)]
        return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)
    return tuple(c)

class Bucket:
    def __init__(s): s.p={}; s.charts=[]; s.stack=[np.eye(4)]
    # --- transforms
    def push(s,x=0,y=0,z=0,r=0,sc=1):
        c,n=math.cos(math.radians(r)),math.sin(math.radians(r))
        m=np.eye(4); m[:2,:2]=[[c,-n],[n,c]]; m[:3,:3]*=sc; m[:3,3]=[x,y,z]
        s.stack.append(s.stack[-1]@m); return s
    def pop(s): s.stack.pop()
    def __enter__(s): return s
    def __exit__(s,*a): s.pop()
    def add(s,mat,V,F,N=None,uv=None,col='#ffffff',uvs=1.,lm=None):
        V=np.asarray(V,float); F=np.asarray(F,int)
        if len(F)==0: return
        if F.shape[1]==4: F=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])
        if N is None:  # flat
            V=V[F].reshape(-1,3); 
            if uv is not None: uv=np.asarray(uv)[F].reshape(-1,2)
            if lm is not None: lm=np.asarray(lm)[F].reshape(-1,2)
            if not isinstance(col,(str,tuple)): col=np.asarray(col)[F].reshape(-1,3)
            F=np.arange(len(V)).reshape(-1,3)
            n=np.cross(V[1::3]-V[0::3],V[2::3]-V[0::3]); N=np.repeat(n,3,0)
        elif isinstance(N,str): N=smoothn(V,F)
        N=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
        if uv is None: uv=boxuv(V,N)*uvs
        M=s.stack[-1]; V=V@M[:3,:3].T+M[:3,3]; N=N@M[:3,:3].T; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
        c=np.tile(hexc(col),(len(V),1)) if isinstance(col,(str,tuple)) else np.asarray(col,float)
        s.p.setdefault((mat,lm is not None),[]).append((V,N,np.asarray(uv,float),c,F,lm))
    def merged(s):
        out={}
        for k,L in s.p.items():
            o=0; Fs=[]
            for a in L: Fs.append(a[4]+o); o+=len(a[0])
            out[k]=[np.concatenate([a[i] for a in L]) for i in range(4)]+[np.concatenate(Fs),np.concatenate([a[5] for a in L]) if k[1] else None]
        return out
    # --- primitives
    def box(s,mat,x,y,z,w,d,h,r=0,seg=1,col='#ffffff',uvs=1.,uvrot=False):
        """box with min corner x,y,z, size w,d,h and rounded edges of radius r"""
        c=np.array([x+w/2,y+d/2,z+h/2]); H=np.array([w,d,h])/2; r=min(r,H.min()*.98)
        if r<=0:
            V,F,uv=[],[],[]
            for ax in range(3):
                for sg in (-1,1):
                    a,b=(ax+1)%3,(ax+2)%3; q=np.zeros((4,3)); q[:,ax]=sg*H[ax]
                    q[:,a]=np.array([-1,1,1,-1])*H[a]; q[:,b]=np.array([-1,-1,1,1])*H[b]*sg
                    F.append(np.arange(4)+len(V)*4); V.append(q+c)
            V=np.concatenate(V); s.add(mat,V,np.array(F),None,None if not uvrot else boxuv(V,np.repeat(np.concatenate([[[-1,0,0]],[[1,0,0]],[[0,-1,0]],[[0,1,0]],[[0,0,-1]],[[0,0,1]]]),4,0).astype(float))[:,::-1]*uvs,col,uvs); return
        t=np.linspace(0,1,seg+1)
        Vs,Ns,Fs=[],[],[]; o=0
        for ax in range(3):
            for sg in (-1,1):
                a,b=(ax+1)%3,(ax+2)%3
                def g(h): e=r*np.tan((1-t)*math.pi/4); lo=-(h-r)-e; return np.concatenate([lo,-lo[::-1]])
                A,B=np.meshgrid(g(H[a]),g(H[b]),indexing='ij'); P=np.zeros((A.size,3)); P[:,ax]=sg*H[ax]; P[:,a]=A.ravel(); P[:,b]=B.ravel()
                In=np.clip(P,-(H-r),H-r); D=P-In; D[:,ax]=sg*r; D/=np.linalg.norm(D,axis=1,keepdims=True)
                m=2*(seg+1); I=np.arange(m*m).reshape(m,m); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4)
                if sg<0: q=q[:,::-1]
                Vs.append(In+D*r+c); Ns.append(D); Fs.append(q+o); o+=len(P)
        V=np.concatenate(Vs);N=np.concatenate(Ns); uv=boxuv(V,N)*uvs
        s.add(mat,V,np.concatenate(Fs),N,uv[:,::-1] if uvrot else uv,col)
    def cbox(s,mat,cx,cy,z,w,d,h,**k): s.box(mat,cx-w/2,cy-d/2,z,w,d,h,**k)
    def lathe(s,mat,cx,cy,z,prof,n=20,col='#ffffff',uvs=1.,smooth=True,arc=360):
        """prof: list of (radius,height) bottom->top (outside)"""
        P=np.array(prof,float); th=np.linspace(0,math.radians(arc),n+1); R,T=np.meshgrid(P[:,0],th,indexing='ij'); Z=np.meshgrid(P[:,1],th,indexing='ij')[0]
        V=np.stack([cx+R*np.cos(T),cy+R*np.sin(T),z+Z],-1).reshape(-1,3); m=len(P); I=np.arange(m*(n+1)).reshape(m,n+1)
        F=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4)
        d=np.gradient(P,axis=0) if m>2 else np.repeat([P[1]-P[0]],m,0)
        nr,nz=d[:,1],-d[:,0]; Nn=np.stack([nr[:,None]*np.cos(th),nr[:,None]*np.sin(th),np.repeat(nz[:,None],n+1,1)],-1).reshape(-1,3)
        L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); uv=np.stack([(T*max(P[:,0].max(),.01)).ravel(),np.repeat(L,n+1)],-1)*uvs
        if smooth: s.add(mat,V,F,Nn,uv,col)
        else: s.add(mat,V,F,None,uv,col)
    def cyl(s,mat,cx,cy,z,r,h,n=20,col='#ffffff',bev=0,**k):
        b=min(bev,h/2,r)
        if b: prof=[(0,0),(r-b,0),(r-b,0),(r-.3*b,.3*b),(r,b),(r,b),(r,h-b),(r,h-b),(r-.3*b,h-.3*b),(r-b,h),(r-b,h),(0,h)]
        else:
            s.lathe(mat,cx,cy,z,[(r,0),(r,h)],n,col,**k); s.disc(mat,cx,cy,z+h,r,n,col); s.disc(mat,cx,cy,z,r,n,col,-1); return
        s.lathe(mat,cx,cy,z,prof,n,col,**k)
    def disc(s,mat,cx,cy,z,r,n=24,col='#ffffff',up=1):
        t=np.linspace(0,2*math.pi,n,endpoint=False); V=np.stack([cx+r*np.cos(t),cy+r*np.sin(t),np.full(n,z)],-1); V=np.concatenate([V,[[cx,cy,z]]])
        F=np.stack([np.arange(n),(np.arange(n)+1)%n,np.full(n,n)],-1); F=F if up>0 else F[:,::-1]
        s.add(mat,V,F,np.tile([0,0,float(up)],(n+1,1)),None,col)
    def tube(s,mat,pts,r,n=8,col='#ffffff',closed=False,cap=True):
        P=np.array(pts,float); m=len(P); R=np.broadcast_to(np.asarray(r,float),(m,))
        T=np.gradient(P,axis=0) if not closed else np.roll(P,-1,0)-np.roll(P,1,0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9
        u=np.array([0,0,1.]) if abs(T[0][2])<.9 else np.array([1.,0,0]); Vs=[];Ns=[]
        th=np.linspace(0,2*math.pi,n+1)
        for i in range(m):
            a=np.cross(T[i],u); a/=np.linalg.norm(a)+1e-9; b=np.cross(a,T[i]); u=b
            d=np.cos(th)[:,None]*a+np.sin(th)[:,None]*b; Vs.append(P[i]+d*R[i]); Ns.append(d)
        V=np.concatenate(Vs);N=np.concatenate(Ns); k=m if closed else m-1; i=np.arange(k)[:,None]; j=np.arange(n)[None]; i2=(i+1)%m; w=n+1
        F=np.stack([i*w+j,i2*w+j,i2*w+j+1,i*w+j+1],-1).reshape(-1,4)
        s.add(mat,V,F,N,None,col)
        if cap and not closed:
            for e,sg in ((0,-1),(m-1,1)):
                Vc=np.concatenate([Vs[e][:-1],[P[e]]]); f=np.stack([np.arange(n),(np.arange(n)+1)%n,np.full(n,n)],-1)
                nn=np.cross(Vc[f[0][1]]-Vc[f[0][0]],Vc[n]-Vc[f[0][0]]); f=f if nn@T[e]*sg>0 else f[:,::-1]; s.add(mat,Vc,f,np.tile(T[e]*sg,(n+1,1)),None,col)
    def rod(s,mat,a,b,r,n=8,col='#ffffff'): s.tube(mat,[a,b],r,n,col)
    def sphere(s,mat,cx,cy,cz,r,n=16,col='#ffffff',sz=1.,squash=None):
        t=np.linspace(-math.pi/2,math.pi/2,n//2+1); s.lathe(mat,cx,cy,cz,[(max(r*math.cos(a),0),r*sz*math.sin(a)) for a in t],n,col)
    def poly(s,mat,pts,z,h=0,col='#ffffff',uvs=1.,sides=True,bottom=True,holes=()):
        """extruded polygon (ccw)"""
        T=triangulate(pts,holes); P=np.concatenate([np.array(pts,float)]+[np.array(q,float) for q in holes]); n=len(P)
        s.add(mat,np.c_[P,np.full(n,z+h)],T,np.tile([0,0,1.],(n,1)),None,col,uvs)
        if h:
            if bottom: s.add(mat,np.c_[P,np.full(n,z)],T[:,::-1],np.tile([0,0,-1.],(n,1)),None,col,uvs)
            if sides:
                for q in [pts,*holes]:
                    q=np.array(q,float); s.ribbon(mat,np.r_[q,q[:1]],z,h,col,uvs)
    def ribbon(s,mat,P,z,h,col='#ffffff',uvs=1.,flip=False,smooth=False,nz=1):
        """vertical wall along polyline; outward = right-hand side of travel (ccw loop -> outward)"""
        P=np.array(P,float); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); n=len(P)
        zz=np.linspace(z,z+h,nz+1); V=np.concatenate([np.c_[P,np.full(n,q)] for q in zz]); uv=np.concatenate([np.c_[L,np.full(n,q)] for q in zz])*uvs
        I=np.arange(n*(nz+1)).reshape(nz+1,n); F=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4)
        if flip: F=F[:,::-1]
        s.add(mat,V,F,'s' if smooth else None,uv,col)
    def cushion(s,mat,cx,cy,cz,w,d,h,n=10,col='#ffffff',p=4.,crown=.35,wr=.006,rx=0,ry=0,rz=0,uvs=1.):
        """soft pillow: superellipse outline, crowned faces, slight wrinkles"""
        u=np.linspace(-1,1,n+1); u=np.sign(u)*(1-(1-np.abs(u))**1.5); A,B=np.meshgrid(u,u,indexing='ij')
        e=np.maximum(np.abs(A),np.abs(B)); th=(1-e**p)**(1/2.2)*(1-crown)+crown*(1-A**2)*(1-B**2)
        X=A*w/2*(1-.03*(1-np.abs(B))*(np.abs(A)>.98)); Y=B*d/2; ph=rng.uniform(0,6,4)
        w1=wr*(np.sin(A*9+ph[0]+B*4)+np.sin(B*11+ph[1]-A*3))*(1-e**6)
        T=np.stack([X,Y,h/2*th+w1],-1).reshape(-1,3); Bt=np.stack([X,Y,-h/2*th],-1).reshape(-1,3); m=n+1
        I=np.arange(m*m).reshape(m,m); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4)
        V=np.concatenate([T,Bt]); F=np.concatenate([q,q[:,::-1]+m*m]); key=np.round(V*1e4).astype(int)
        N=smoothn(V,F); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); acc=np.zeros((inv.max()+1,3)); np.add.at(acc,inv,N); N=acc[inv]
        uv=np.concatenate([np.stack([X,Y],-1).reshape(-1,2)]*2)*uvs
        R=eul(rx,ry,rz); s.add(mat,V@R.T+[cx,cy,cz],F,N@R.T,uv,col)
    def sheet(s,mat,V,uv=None,col='#ffffff',two=False,uvs=1.):
        """grid (m,n,3) smooth"""
        m,n=V.shape[:2]; I=np.arange(m*n).reshape(m,n); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); W=V.reshape(-1,3)
        if uv is None:
            du=np.concatenate([np.zeros((1,n)),np.cumsum(np.linalg.norm(np.diff(V,axis=0),axis=2),0)]); dv=np.concatenate([np.zeros((m,1)),np.cumsum(np.linalg.norm(np.diff(V,axis=1),axis=2),1)],1); uv=np.stack([du,dv],-1)
        s.add(mat,W,q,smoothn(W,q),uv.reshape(-1,2)*uvs,col)
        if two: s.add(mat,W,q[:,::-1],-smoothn(W,q),uv.reshape(-1,2)*uvs,col)
    def quad(s,mat,a,b,c,d,uv=((0,0),(1,0),(1,1),(0,1)),col='#ffffff'):
        s.add(mat,np.array([a,b,c,d],float),np.array([[0,1,2,3]]),None,np.array(uv,float),col)

def eul(rx,ry,rz):
    rx,ry,rz=[math.radians(a) for a in (rx,ry,rz)]; c,s=math.cos,math.sin
    X=np.array([[1,0,0],[0,c(rx),-s(rx)],[0,s(rx),c(rx)]]);Y=np.array([[c(ry),0,s(ry)],[0,1,0],[-s(ry),0,c(ry)]]);Z=np.array([[c(rz),-s(rz),0],[s(rz),c(rz),0],[0,0,1]]); return Z@Y@X
def smoothn(V,F):
    if F.shape[1]==4: F=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V)
    for i in range(3): np.add.at(N,F[:,i],n)
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
def boxuv(V,N):
    a=np.abs(N); k=np.argmax(a+[.001,0,.002],1); uv=np.empty((len(V),2))
    uv[k==0]=V[k==0][:,[1,2]]; uv[k==1]=V[k==1][:,[0,2]]; uv[k==2]=V[k==2][:,[0,1]]; return uv
def triangulate(pts,holes=()):
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    L=[[Vector((p[0],p[1],0)) for p in q] for q in [pts,*holes]]; T=np.array(tessellate_polygon(L),int); P=np.concatenate([np.array(q,float) for q in [pts,*holes]])
    a=P[T[:,1]]-P[T[:,0]]; b=P[T[:,2]]-P[T[:,0]]; f=a[:,0]*b[:,1]-a[:,1]*b[:,0]<0; T[f]=T[f][:,::-1]; return T
def arc(cx,cy,r,a0,a1,n=16):
    t=np.radians(np.linspace(a0,a1,n)); return [(cx+r*math.cos(a),cy+r*math.sin(a)) for a in t]
def rrect(x,y,w,d,r,n=5):
    return arc(x+r,y+r,r,180,270,n)+arc(x+w-r,y+r,r,270,360,n)+arc(x+w-r,y+d-r,r,0,90,n)+arc(x+r,y+d-r,r,90,180,n)

def write_glb(path,prims,extras=None,images=()):
    """prims: list of dict(name,mat,V,N,uv,F, optional uv1,col,day,lamp,custom{}). Converts Z-up -> Y-up."""
    bin_=bytearray(); bvs=[];accs=[];nodes=[];meshes=[];mats=[];mi={}
    def acc(a,ct,ty,norm=False,mm=False,tgt=34962,stride=None):
        while len(bin_)%4: bin_.append(0)
        o=len(bin_); b=a.tobytes(); bin_.extend(b); bv=dict(buffer=0,byteOffset=o,byteLength=len(b),target=tgt)
        bvs.append(bv); d=dict(bufferView=len(bvs)-1,componentType=ct,count=len(a),type=ty)
        if norm: d['normalized']=True
        if mm: d['min']=[float(x) for x in a.min(0)]; d['max']=[float(x) for x in a.max(0)]
        accs.append(d); return len(accs)-1
    for p in prims:
        V=p['V'][:,[0,2,1]]*[1,1,-1]; N=p['N'][:,[0,2,1]]*[1,1,-1]
        A=dict(POSITION=acc(V.astype('<f4'),5126,'VEC3',mm=True),NORMAL=acc(N.astype('<f4'),5126,'VEC3'))
        if p.get('uv') is not None: A['TEXCOORD_0']=acc(p['uv'].astype('<f4'),5126,'VEC2')
        if p.get('uv1') is not None: A['TEXCOORD_1']=acc(p['uv1'].astype('<f4'),5126,'VEC2')
        def c8(c): c=np.clip(c,0,1); c=np.c_[c,np.ones(len(c))] if c.shape[1]==3 else c; return np.round(c*255).astype('u1')
        if p.get('col') is not None and (p['col']<.999).any(): A['COLOR_0']=acc(c8(p['col']),5121,'VEC4',True)
        for k,v in p.get('custom',{}).items(): A[k]=acc(c8(v),5121,'VEC4',True)
        ix=acc(p['F'].astype('<u4').ravel(),5125,'SCALAR',tgt=34963)
        if p['mat'] not in mi: mi[p['mat']]=len(mats); mats.append(dict(name=p['mat']))
        meshes.append(dict(name=p['name'],primitives=[dict(attributes=A,indices=ix,material=mi[p['mat']])])); nodes.append(dict(mesh=len(meshes)-1,name=p['name']))
    j=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(nodes))),extras=extras or {})],nodes=nodes,meshes=meshes,materials=mats,accessors=accs,bufferViews=bvs,buffers=[dict(byteLength=len(bin_))])
    js=json.dumps(j,separators=(',',':')).encode(); js+=b' '*(-len(js)%4); bin_+=b'\0'*(-len(bin_)%4)
    open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(bin_))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(bin_),0x004E4942)+bin_)
def bucket_prims(b,skip=()):
    out=[]
    for (mat,lm),(V,N,uv,c,F,l) in b.merged().items(): out.append(dict(name=mat+('_lm' if lm else ''),mat=mat,V=V,N=N,uv=uv,col=c,F=F,uv1=l))
    return out
def fixflip(V,N,F):
    """turn closed parts that were modelled inside out; returns N,F,(flipped parts, inverted but open parts)"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    F=F if F.shape[1]==3 else np.r_[F[:,[0,1,2]],F[:,[0,2,3]]]
    _,inv=np.unique(np.round(V*2000).astype(int),axis=0,return_inverse=True); inv=inv.ravel(); f=inv[F]; g=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2]); n=inv.max()+1
    e=np.r_[f[:,:2],f[:,1:],f[:,[2,0]]]; _,lab=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False); L=lab[f[:,0]]; nc=lab.max()+1
    eg=e[np.r_[g,g,g]]; k=np.sort(eg,1); u,c=np.unique(k[:,0]*n+k[:,1],return_counts=True); op=np.bincount(lab[(u[c==1]//n)],minlength=nc); al=np.bincount(lab[u//n],minlength=nc)
    P=V[F]; cnt=np.maximum(np.bincount(L,minlength=nc),1); ce=np.stack([np.bincount(L,P[:,:,i].mean(1),nc)/cnt for i in range(3)],1); Q=P-ce[L][:,None]; vol=np.bincount(L,np.einsum('ij,ij->i',Q[:,0],np.cross(Q[:,1],Q[:,2]))/6,nc); ar=np.bincount(L,np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2,nc)
    bad=(vol<-.01*ar**1.5); cl=bad&(op<.06*al+.5); m=cl[L]; F=F.copy(); F[m]=F[m][:,::-1]; N=N.copy(); vi=cl[lab[inv]]&np.isin(np.arange(len(V)),F[m]); N[vi]*=-1
    return N,F,(int(cl.sum()),int((bad&~cl&(ar>.02)).sum()))
