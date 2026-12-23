"""Car bodies drawn like a blueprint: side, plan and front profiles become one solid, windows, lamps and gaps are cut exactly into its skin.
x = forward, y = left, z = up, metres, origin on the ground in the middle of the car."""
from geo import *
import shapely, shapely.geometry as sg, shapely.affinity as sa, fast_simplification
from scipy.interpolate import PchipInterpolator
from skimage.measure import marching_cubes
def cur(p): p=np.array(sorted(p),float); f=PchipInterpolator(p[:,0],p[:,1]); return lambda x:f(np.clip(x,p[0,0],p[-1,0]))
def smax(a,b,k): return np.maximum(a,b)+np.maximum(k-np.abs(a-b),0)**2/(4*k)
def smin(a,b,k): return -smax(-a,-b,k)
# deck: bonnet, waist and boot line; ws/rw: wind screen and rear window (bottom, top); wg: half width of the cabin at waist and roof
SPEC=dict(
 sedan=dict(L=4.68,W=1.84,wb=2.71,fo=.90,rw=.325,deck=[(2.34,.60),(2.25,.70),(2.05,.785),(1.6,.875),(1.1,.95),(.85,.98),(.2,1.0),(-1.0,1.025),(-1.75,1.055),(-2.1,1.06),(-2.34,1.01)],ws=((1.10,.955),(.14,1.40)),roof=[(.3,1.38),(.05,1.43),(-.35,1.455),(-.9,1.44),(-1.35,1.37)],rwn=((-2.0,1.05),(-1.22,1.395)),wg=(.80,.565),cr=.75,cp=-1.72,bp=-.20,hip=.022),
 hatch=dict(L=4.28,W=1.80,wb=2.64,fo=.86,rw=.32,deck=[(2.14,.61),(2.06,.71),(1.88,.79),(1.5,.88),(1.0,.955),(.8,.985),(.2,1.0),(-1.0,1.03),(-1.8,1.06),(-2.14,1.02)],ws=((1.02,.96),(.12,1.405)),roof=[(.3,1.38),(.05,1.435),(-.35,1.465),(-.9,1.455),(-1.7,1.38)],rwn=((-2.0,1.05),(-1.62,1.40)),wg=(.79,.57),cr=.76,cp=-1.50,bp=-.20,hip=.026),
 suv=dict(L=4.46,W=1.87,wb=2.68,fo=.88,rw=.36,deck=[(2.23,.74),(2.16,.86),(2.0,.945),(1.5,1.03),(1.0,1.085),(.8,1.105),(0,1.12),(-1.2,1.16),(-1.9,1.18),(-2.23,1.13)],ws=((1.02,1.085),(.20,1.555)),roof=[(.35,1.53),(.1,1.585),(-.3,1.62),(-1.1,1.61),(-1.85,1.53)],rwn=((-2.10,1.17),(-1.76,1.54)),wg=(.81,.60),cr=.88,cp=-1.60,bp=-.20,hip=.026),
 mini=dict(L=3.62,W=1.66,wb=2.32,fo=.70,rw=.29,deck=[(1.81,.60),(1.74,.74),(1.55,.86),(1.2,.945),(.95,.985),(0,1.0),(-1.2,1.03),(-1.6,1.03),(-1.81,.985)],ws=((1.02,.955),(.28,1.42)),roof=[(.4,1.41),(.15,1.46),(-.25,1.495),(-.8,1.475),(-1.4,1.37)],rwn=((-1.70,1.03),(-1.28,1.40)),wg=(.735,.53),cr=.76,cp=-1.02,bp=-.32,hip=.02),
 van=dict(L=5.10,W=1.97,wb=3.15,fo=.95,rw=.34,deck=[(2.55,.74),(2.48,.92),(2.28,1.04),(1.95,1.14),(1.65,1.19),(0,1.2),(-2.4,1.2),(-2.55,1.18)],ws=((1.98,1.12),(1.10,1.80)),roof=[(1.3,1.80),(1.0,1.88),(.5,1.94),(-1.0,1.965),(-2.55,1.93)],rwn=((-2.50,1.15),(-2.40,1.93)),wg=(.915,.80),cr=.86,cp=.52,bp=.55,hip=.0))
def solid(S):
    L,Wd,H=S['L'],S['W'],max(p[1] for p in S['roof']); fx=L/2-S['fo']; ax=(fx,fx-S['wb']); deck,roof=cur(S['deck']),cur(S['roof']); b0=float(deck(0.)); q=b0/1.0; R=S['rw']+.045
    lo=cur([(.10,.075),(.18,.036),(.30,.014),(.45,.012),(.62,.014),(S['cr']/q-.05,.006),(S['cr']/q,0)]); up=cur([(S['cr']/q,0),(S['cr']/q+.03,.010),(.90,.034),(1.0,.066),(1.12,.12)]); van=S['wb']>3
    fr=cur([(.12,.10),(.20,.035),(.33,.0),(.50,.004),(.62,.03),(.72,.09),(.85,.2)]); rr=cur([(.12,.10),(.22,.03),(.36,.0),(.50,.012),(.56,.035),(.62,.045),(.90,.05),(1.0,.075),(1.1,.12)] if not van else [(.12,.06),(.3,0),(.45,.0),(.55,.03),(1.2,.035)])
    (wx0,wz0),(wx1,wz1)=S['ws']; (rx0,rz0),(rx1,rz1)=S['rwn']; ga,gb=S['wg']
    def f(x,y,z):
        ay=np.abs(y); zz=z-.012*(-x); zr=zz/q; cz=S['cr']/q
        w=Wd/2*(1-.045*np.clip(x/(L/2),0,1)**4-.05*np.clip(-x/(L/2),0,1)**5)-np.where(zr<cz,lo(zr),up(zr))*(1 if not van else .8)
        for a in ax:                                    # swelling over the wheels
            d=np.hypot(x-a,z-S['rw']); w=w+(.018+(S['hip'] if a<0 else .006))*np.exp(-((d-R)/.17)**2)*np.exp(-((z-.62*q)/.26)**2)+.012*np.exp(-((d-R-.01)/.028)**2)
        t=y/(Wd/2); s=ay-w; top=(z-(deck(x)+.012-.045*np.abs(t)**2.4+.014*np.exp(-((ay-.50)/.10)**2)*np.clip((x-.9)/.4,0,1)))*.95
        front=(x-(L/2-(.235 if not van else .20)*np.abs(t)**2.7-fr(z/q)*1.0))*.97; rear=(-x-(L/2-(.15 if not van else .05)*np.abs(t)**3-rr(z/q)))*.97; bot=(.165+.05*np.clip((np.abs(x)-1.6)/.7,0,1))-z
        lower=smax(smax(smax(s,top,.13),smax(front,rear,.02),.20 if not van else .16),bot,.05)
        # cabin: wind screen, rear window, roof and sides, each slightly curved
        k=np.hypot(wx0-wx1,wz1-wz0); nx,nz=(wz1-wz0)/k,(wx0-wx1)/k; fw=(x-wx0)*nx+(z-wz0)*nz+.15*np.abs(y/.62)**2.6*nx-.03*np.sin(np.clip((z-wz0)/(wz1-wz0),0,1)*np.pi)
        k=np.hypot(rx1-rx0,rz1-rz0); nx,nz=(rz1-rz0)/k,(rx1-rx0)/k; bw=-(x-rx0)*nx+(z-rz0)*nz+(.10 if not van else .03)*np.abs(y/.62)**2.8*nx-.025*np.sin(np.clip((z-rz0)/(rz1-rz0),0,1)*np.pi)
        zb=wz0; h=np.clip((z-zb)/(wz1-zb),-.5,1.6); wg=ga-(ga-gb)*(.72*h+.28*np.abs(h)*h); wg=wg-.05*np.clip((-x-1.0)/1.2,0,1)**2*(0 if van else 1); sd=(ay-wg)*.93; rf=z-(roof(x)-.045*np.abs(y/.6)**2.5)
        cab=smax(smax(smax(fw,bw,.05),rf,.09 if not van else .13),sd,.085 if not van else .12); cab=smax(cab,-x-(L/2-(.085 if not van else .03))+.10*np.abs(t)**3,.05); cab=np.maximum(cab,deck(x)-.09-z)
        o=smin(lower,cab,.035)
        return o
    return f,ax,R,deck,roof,H,q
cr2=lambda t:(t[1,0]-t[0,0])*(t[2,1]-t[0,1])-(t[1,1]-t[0,1])*(t[2,0]-t[0,0])
class Skin:
    """triangles with normals and a material each; cut() relabels what lies inside an outline seen along an axis and splits the triangles on its edge"""
    def __init__(s,P,N,mat): s.P,s.N=P,N; s.m=np.full(len(P),mat,dtype=object)
    def slice(s,x0):
        """split every triangle that crosses the plane x = x0, so a condition on x is exact"""
        X=np.where((s.P[:,:,0].min(1)<x0-1e-6)&(s.P[:,:,0].max(1)>x0+1e-6))[0]; nP,nN,nm=[],[],[]
        for i in X:
            for sg_ in(1,-1):
                p,n=[],[]
                for k in range(3):
                    a,b=(s.P[i,k],s.N[i,k]),(s.P[i,(k+1)%3],s.N[i,(k+1)%3]); da,db=sg_*(a[0][0]-x0),sg_*(b[0][0]-x0)
                    if da>=0: p.append(a[0]);n.append(a[1])
                    if da*db<0: t=da/(da-db); p.append(a[0]+(b[0]-a[0])*t); n.append(a[1]+(b[1]-a[1])*t)
                for k in range(1,len(p)-1): nP.append([p[0],p[k],p[k+1]]); nN.append([n[0],n[k],n[k+1]]); nm.append(s.m[i])
        if len(X): k=np.ones(len(s.P),bool); k[X]=False; s.P=np.concatenate([s.P[k],np.array(nP)]); s.N=np.concatenate([s.N[k],np.array(nN)]); s.m=np.concatenate([s.m[k],np.array(nm,dtype=object)])
    def cut(s,poly,view,mat,only=None,cond=None,face=0.):
        d=dict(f=(0,1),b=(0,-1),l=(1,1),r=(1,-1),t=(2,1),u=(2,-1))[view]; ax=[k for k in range(3) if k!=d[0]]; g=np.cross(s.P[:,1]-s.P[:,0],s.P[:,2]-s.P[:,0]); ok=g[:,d[0]]*d[1]>np.maximum(1e-9,face*np.linalg.norm(g,axis=1))
        if only: ok&=np.isin(s.m,only)
        c=s.P.mean(1); 
        if cond is not None: ok&=cond(c)
        x0,y0,x1,y1=poly.bounds; q=s.P[:,:,ax]; ok&=(q[:,:,0].max(1)>x0)&(q[:,:,0].min(1)<x1)&(q[:,:,1].max(1)>y0)&(q[:,:,1].min(1)<y1); I=np.where(ok)[0]
        if not len(I): return
        T=shapely.polygons(np.concatenate([q[I],q[I][:,:1]],1)); shapely.prepare(poly); ins=shapely.contains(poly,T); s.m[I[ins]]=mat; X=I[~ins&shapely.intersects(poly,T)]
        nP,nN,nm=[],[],[]; dead=[]
        for i in X:
            t=q[i]; tp=sg.Polygon(t); a=tp.intersection(poly); b=tp.difference(poly)
            if a.area<1e-9: continue
            M=np.array([[t[0,0],t[1,0],t[2,0]],[t[0,1],t[1,1],t[2,1]],[1,1,1]],float)
            try: Mi=np.linalg.inv(M)
            except np.linalg.LinAlgError: continue
            sgn=np.sign(cr2(t)); dead.append(i)
            for gm,mm in((a,mat),(b,s.m[i])):
                for pg in getattr(gm,'geoms',[gm]):
                    if pg.geom_type!='Polygon' or pg.area<2e-8: continue
                    for tr in shapely.get_parts(shapely.constrained_delaunay_triangles(pg)):
                        v=np.array(tr.exterior.coords)[:3]; 
                        if np.sign(cr2(v))!=sgn: v=v[::-1]
                        w=(Mi@np.c_[v,np.ones(3)].T).T; nP.append(w@s.P[i]); nN.append(w@s.N[i]); nm.append(mm)
        if dead: k=np.ones(len(s.P),bool); k[dead]=False; s.P=np.concatenate([s.P[k],np.array(nP)]); s.N=np.concatenate([s.N[k],np.array(nN)]); s.m=np.concatenate([s.m[k],np.array(nm,dtype=object)])
    def out(s,b,uv=None):
        for m in sorted(set(s.m)):
            k=s.m==m; P=s.P[k].reshape(-1,3); N=s.N[k].reshape(-1,3); N=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-9); key=np.round(np.c_[P*2e4,N*200]).astype(np.int64); _,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); F=inv.ravel().reshape(-1,3); F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
            b.add(m,P[fi],F,N[fi],np.tile(uv,(len(fi),1)) if uv is not None and m=='carglass' else None)
QS=[8]
def rnd(p,r): return p.buffer(-r,quad_segs=QS[0]).buffer(2*r,quad_segs=QS[0]).buffer(-r,quad_segs=QS[0]) if QS[0]>1 else p
def P_(*c): return sg.Polygon(c)
def lin(pts,w): return sg.LineString(pts).buffer(w/2,cap_style=2)
def hull(kind,lod=0):
    """body skin in one piece, half of it sampled, mirrored and thinned out"""
    S=SPEC[kind]; f,ax,R,deck,roof,H,q=solid(S); L,Wd=S['L'],S['W']; g=(.016,.03,.045)[lod]; X,Y,Z=[np.arange(a,b_+g,g) for a,b_ in((-L/2-.05,L/2+.05),(-2*g,Wd/2+.08),(.10,H+.06))]; G=f(*np.meshgrid(X,Y,Z,indexing='ij'))
    V,F,_,_=marching_cubes(G,0.,spacing=(g,)*3); V+=[X[0],Y[0],Z[0]]; F=F[:,::-1] if False else F
    V,F=fast_simplification.simplify(V.astype('f4'),F.astype('i4'),target_count=[4200,900,190][lod],agg=3 if lod==0 else 5); V=V.astype(float)
    # cut the half open exactly in the middle, then mirror it
    k=(V[F][:,:,1]>-1e-4).any(1); F=F[k]; V[:,1]=np.maximum(V[:,1],0); e=1.5e-3; gr=lambda P:np.stack([f(*(P+d).T)-f(*(P-d).T) for d in np.eye(3)*e],1); N=gr(V); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; N[V[:,1]<1e-6,1]=0
    T=V[F]; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); a=np.linalg.norm(n,axis=1); fl=(n*N[F].mean(1)).sum(1)<0; F=np.where(fl[:,None],F[:,::-1],F); T=V[F]; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ok=(a>1e-9)&~((T[:,:,1]<1e-6).all(1)); F=F[ok]; T=T[ok]; n=(n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12))[ok]; NN=N[F]
    NN=np.where(((NN*n[:,None]).sum(2)<.55)[:,:,None],n[:,None],NN)      # at the wheel arch edges the smooth normal is meaningless
    M=T*[1,-1,1]; P=np.concatenate([T,M[:,::-1]]); NN=np.concatenate([NN,(NN*[1,-1,1])[:,::-1]]); sk=Skin(P,NN,'carpaint'); c=P.mean(1); fn=np.concatenate([n,n*[1,-1,1]])
    sk.m[(fn[:,2]<-.75)&(c[:,2]<.30)]='black'
    for a_ in ax:                                       # wheel wells: exact circles out of the skin, a dark arch behind them
        o=sg.Point(a_,S['rw']).buffer(R,quad_segs=(20,12,4)[lod]); y1=Wd/2-.38
        for v in 'lr': sk.cut(o,v,'hole',cond=lambda c:np.abs(c[:,1])>.45)
        for sd in(1,-1): sk.cut(sg.box(a_-R,min(sd*y1,sd*Wd),a_+R,max(sd*y1,sd*Wd)),'u','hole',cond=lambda c:c[:,2]<.5,face=.62)
    c=sk.P.mean(1)
    for a_ in ax: sk.m[(np.hypot(c[:,0]-a_,c[:,2]-S['rw'])<R-.012)&(np.abs(c[:,1])>Wd/2-.38)]='hole'
    k=sk.m!='hole'; sk.P,sk.N,sk.m=sk.P[k],sk.N[k],sk.m[k]; return sk,S,ax,R,deck,roof,H,q,f

def wheel(b,x,y,z,r,sd,lod=0,style=0):
    """tyre with a rounded shoulder, a rim with depth, spokes, brake disc and hub"""
    w=.205; b.push(x,y,z,0); ry=sd
    def ring(m,prof,n):              # prof: (offset outwards, radius)
        t=np.linspace(0,2*math.pi,n+1); P=np.array(prof,float); G=np.stack([[(c*math.cos(a),ry*o,c*math.sin(a)) for o,c in P] for a in t]); I=np.arange(len(t)*len(P)).reshape(len(t),len(P)); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); q=q if sd<0 else q[:,::-1]; b.add(m,G.reshape(-1,3),q,smoothn(G.reshape(-1,3).copy(),q))
    n=(30,14,9)[lod]; rr=r*.70; h=w/2
    if lod: ring('rubber',[(-h,rr),(-h,r*.97),(h-.02,r),(h,r*.96),(h+.004,rr)],n); ring('alloyd',[(h+.004,rr),(h-.01,rr*.93),(h-.03,.0)],n)
    else:
        ring('rubber',[(-h,rr),(-h-.004,r*.86),(-h+.004,r*.965),(-h+.03,r*.995),(0,r),(h-.03,r*.995),(h-.004,r*.965),(h+.006,r*.90),(h+.006,r*.80),(h-.002,rr+.004)],n); ring('alloy',[(h-.002,rr+.006),(h+.004,rr-.002),(h-.004,rr-.014),(h-.03,rr-.026),(h-.13,rr-.036)],n); ring('black',[(h-.085,rr-.02),(h-.085,.0)],n); ring('disc',[(h-.075,r*.50),(h-.070,r*.50),(h-.070,r*.20)],n)
    N,fan=[(5,.17),(10,.0),(7,.0),(5,.10)][style%4]; ws=[.021,.017,.026,.034][style%4]
    if lod: ws*=1.5
    for k in range(N):
        for e in((-fan,fan) if fan else (0,)):
            a0=k*2*math.pi/N+.3; a=a0+e; c,s_=math.cos(a),math.sin(a); c0,s0=math.cos(a0+e*.35),math.sin(a0+e*.35); p0=np.array([c0*.055,0,s0*.055]); p1=np.array([c*(rr-.006),0,s_*(rr-.006)]); t=np.array([-(p1-p0)[2],0,(p1-p0)[0]]); t/=np.linalg.norm(t); d0,d1=h-.022,h-.006; W0,W1=ws*1.1,ws*.8
            V=[p0-t*W0+[0,ry*(d0-.012),0],p0-t*W0*.55+[0,ry*d0,0],p0+t*W0*.55+[0,ry*d0,0],p0+t*W0+[0,ry*(d0-.012),0],p1-t*W1+[0,ry*(d1-.014),0],p1-t*W1*.55+[0,ry*d1,0],p1+t*W1*.55+[0,ry*d1,0],p1+t*W1+[0,ry*(d1-.014),0]]; V+=[V[0]-[0,ry*.03,0],V[3]-[0,ry*.03,0],V[4]-[0,ry*.03,0],V[7]-[0,ry*.03,0]]
            F=[(1,5,6,2)] if lod else [(1,5,6,2),(0,4,5,1),(2,6,7,3),(8,10,4,0),(3,7,11,9)]; V=np.array(V); g=np.cross(V[5]-V[1],V[2]-V[1]); b.add('alloy',V,F if g[1]*ry>0 else [f[::-1] for f in F],None)
    if not lod:
        ring('alloy',[(h-.03,.066),(h-.018,.062),(h-.012,.050)],16); ring('black',[(h-.012,.050),(h-.010,.03),(h-.010,0)],16)
        for k in range(5): a=k*1.2566+.3; b.push(.044*math.cos(a)*1.32,0,.044*math.sin(a)*1.32); ring('disc',[(h-.024,.009),(h-.012,.009),(h-.011,0)],6); b.pop()
    b.pop()
def car(b,kind='sedan',taxi=False,lod=0,style=0):
    QS[0]=(6,3,1)[lod]; sk,S,ax,R,deck,roof,H,q,f=hull(kind,lod); L,Wd=S['L'],S['W']; van=kind=='van'; suv=kind=='suv'; (wx0,wz0),(wx1,wz1)=S['ws']; (rx0,rz0),(rx1,rz1)=S['rwn']; ga,gb=S['wg']; hf=L/2
    belt=lambda x:float(deck(x))
    if (not lod or suv) and lod<2:                                  # dark cladding along the sill
        z1=.265 if not suv else .345; 
        for v in 'lr': sk.cut(sg.box(-hf,.05,hf,z1),v,'black',['carpaint'],cond=lambda c:np.abs(c[:,1])>Wd/2-.25)
        for v in('fb' if lod<2 else ''): sk.cut(sg.box(-Wd,.05,Wd,.235 if not suv else .33),v,'black',['carpaint'])
        if suv:
            for v in 'lr':
                for a in ax: sk.cut(sg.Point(a,S['rw']).buffer(R+.055,quad_segs=20),v,'black',['carpaint'],cond=lambda c:np.abs(c[:,1])>Wd/2-.3)
    # ---- windows. First the dark surround, then the panes inside it
    wtop=[(x,float(roof(x))) for x in np.linspace(min(wx1+.02,wx0),rx1,24)]; sil=P_((wx0+.10,wz0-.05),(wx1,wz1+.012),*wtop[1:-1],(rx1,rz1+.01),(rx0-.05,rz0-.05)).buffer(0); 
    bl=P_((3,3),(-3,3),*[(x,belt(x)+(.012 if not van else .03)) for x in np.linspace(-3,3,60)]); side=sil.buffer(-.082,join_style=1).intersection(bl); cp=S['cp']; tl=.34 if not van else .0      # rear quarter leans with the rear window
    side=side.intersection(P_((cp-.02,0),(cp-.02+.0,belt(cp)),(cp+tl,H+.2),(3,H+.2),(3,0))) if not van else side.intersection(sg.box(cp,0,3,3)); side=rnd(side,.035); trim=side.buffer(.017); bp=S['bp']; cq=cp+(.50 if not van else 9); panes=side.buffer(-.004).difference(lin([(bp-.02,0),(bp+.05,3)],.085)); 
    if kind in('sedan','hatch','suv'): x2=ax[1]+R+.02; panes=panes.difference(lin([(x2-.10,0),(x2-.0,3)],.05))
    for v in 'lr': sk.cut(trim,v,'gloss' if lod<2 else 'carglass',['carpaint'],cond=lambda c:np.abs(c[:,1])>.35); sk.cut(panes,v,'carglass',['gloss']) if lod<2 else None
    wy=lambda z:float(ga-(ga-gb)*(.72*(z-wz0)/(wz1-wz0)+.28*((z-wz0)/(wz1-wz0))**2))
    def screen(z0,z1,m,n=(9,5,3)[lod]): zz=np.linspace(z0,z1,n); return P_(*[(wy(z)-m,z) for z in zz],*[(-wy(z)+m,z) for z in zz[::-1]])
    ws=screen(wz0+.015,wz1-.005,.060); sk.cut(rnd(ws,.04),'f','gloss' if lod<2 else 'carglass',['carpaint'],cond=lambda c:c[:,0]>wx1-.2); sk.cut(rnd(ws.buffer(-.022),.05),'f','carglass',['gloss'],cond=lambda c:c[:,0]>wx1-.2) if lod<2 else None
    if not van or True:
        rz=screen(rz0+(.03 if not van else .06),rz1-(.02 if not van else .16),.095 if not van else .13); sk.cut(rnd(rz,.05),'b','gloss' if lod<2 else 'carglass',['carpaint'],cond=lambda c:c[:,0]<rx1+.25); sk.cut(rnd(rz.buffer(-.022),.05),'b','carglass',['gloss'],cond=lambda c:c[:,0]<rx1+.25) if lod<2 else None
    # ---- lamps: dark housing, bright line and lens; heights follow the bonnet edge
    hz=float(deck(hf))+.045*q+(.02 if van else 0); wl=Wd/2; X0=hf-.62; fc=lambda c:c[:,0]>X0; dz={'sedan':0,'hatch':.005,'suv':-.01,'mini':-.01,'van':-.04}[kind]; hz+=dz; big={'mini':1.25,'van':1.35}.get(kind,1.)
    for sd in(1,-1):
        if lod>1:                                       # far away: just the lights
            sk.cut(P_(*[(sd*(wl-u),hz+z) for u,z in((0,.03),(.45,-.01),(.45,-.05),(0,-.02))]),'f','headl',['carpaint'],cond=fc); zr=belt(-hf+.05)-(.17 if not van else .30); sk.cut(P_(*[(sd*u,zr+z) for u,z in((wl,.07),(wl-.35,.05),(wl-.35,.0),(wl,-.03))]),'b','taill',['carpaint'],cond=lambda c:c[:,0]<-hf+.3); continue
        o=lambda *p:P_(*[(sd*(wl-u),hz+z*big) for u,z in p])
        house=rnd(o((-.02,.075),(.16,.052),(.36,.018),(.52,-.012),(.50,-.046),(.30,-.062),(.10,-.055),(-.02,-.035)),.012) if kind!='mini' else sa.scale(sg.Point(sd*(wl-.265),hz+.02).buffer(.105),1,1.12)
        sk.cut(house,'f','gloss',['carpaint'],cond=fc)
        if kind=='mini': sk.cut(house.buffer(-.008).difference(house.buffer(-.024)),'f','headl',['gloss'],cond=fc); sk.cut(sg.Point(sd*(wl-.265),hz+.02).buffer(.055),'f','lens',['gloss'],cond=fc)
        else:
            i=house.buffer(-.007); line=i.difference(sa.translate(i,0,.017*big)); sk.cut(line,'f','headl',['gloss'],cond=fc)
            if not lod: [sk.cut(sg.Point(sd*(wl-u),hz+z*big).buffer(.024*big),'f','lens',['gloss'],cond=fc) for u,z in((.17,.005),(.27,-.012),(.36,-.022))]
        # rear lamps
        zr=belt(-hf+.05)-(.17 if not van else .30); 
        if kind in('sedan','hatch','suv'): lam=rnd(P_(*[(sd*u,zr+z) for u,z in((wl+.02,.085),(wl-.18,.075),(wl-.52,.045),(wl-.52,.0),(wl-.20,-.015),(wl+.02,-.055))]),.012)
        elif kind=='mini': lam=rnd(sg.box(*sorted((sd*(wl-.245),sd*(wl-.13))),1,1).buffer(0) if False else P_(*[(sd*u,zr+z) for u,z in((wl-.11,.10),(wl-.24,.09),(wl-.23,-.10),(wl-.10,-.10))]),.03)
        else: lam=rnd(P_(*[(sd*u,zr+z) for u,z in((wl-.005,.32),(wl-.15,.32),(wl-.17,-.14),(wl-.005,-.14))]),.02)
        bx_=-hf+{'sedan':.27,'hatch':.25,'suv':.25,'mini':.30,'van':.13}[kind]; sk.slice(bx_) if sd>0 else None; bc=lambda c:c[:,0]<bx_; sk.cut(lam,'b','lampr',['carpaint'],cond=bc); i=lam.buffer(-.009); sk.cut(i.difference(sa.translate(i,-sd*.0,.016 if not van and kind!='mini' else .0)) if not van and kind!='mini' else i.difference(i.buffer(-.022)),'b','taill',['lampr'],cond=bc)
    if kind in('hatch','suv') and lod<2: sk.cut(sg.box(-(wl-.5),belt(-hf+.05)-.158,wl-.5,belt(-hf+.05)-.140),'b','taill',['carpaint'],cond=lambda c:c[:,0]<-hf+.4)
    # ---- grille and lower intakes
    gw={'sedan':.40,'hatch':.44,'suv':.46,'mini':.0,'van':.50}[kind]; z0=hz-.045*big; gh={'suv':.20,'van':.17,'sedan':.17,'hatch':.10}.get(kind,.1); grille=rnd(P_((-gw,z0),(gw,z0),(gw*.86,z0-gh),(-gw*.86,z0-gh)),.025) if gw else None
    if gw: sk.cut(grille.buffer(.010),'f','chrome' if lod<2 else 'black',['carpaint'],cond=fc); sk.cut(grille,'f','black',['chrome','carpaint'],cond=fc)
    low=rnd(P_((-.56*wl/.9,.375*q),(.56*wl/.9,.375*q),(.64*wl/.9,.255*q),(-.64*wl/.9,.255*q)),.02); sk.cut(low,'f','black',['carpaint'],cond=fc)
    for sd in((1,-1) if lod<2 else ()): vent=rnd(P_(*[(sd*u,z*q) for u,z in((wl-.09,.47),(wl-.23,.44),(wl-.21,.31),(wl-.08,.31))]),.015); sk.cut(vent,'f','black',['carpaint'],cond=fc); sk.cut(rnd(P_(*[(sd*u,z*q) for u,z in((wl-.12,.30),(wl-.34,.30),(wl-.34,.275),(wl-.12,.275))]),.004),'b','taill',['carpaint','black'],cond=lambda c:c[:,0]<-hf+.4) if not lod else None
    sk.cut(rnd(P_((-.55*wl/.9,.33*q),(.55*wl/.9,.33*q),(.62*wl/.9,.16),(-.62*wl/.9,.16)),.02),'b','black',['carpaint'],cond=lambda c:c[:,0]<-hf+.4)
    pz=.60*q if not van else .82; 
    if kind in('sedan','hatch','suv','mini') and not lod: sk.cut(rnd(P_((-.30,pz+.09),(.30,pz+.09),(.28,pz-.085),(-.28,pz-.085)),.015),'b','black' if suv else 'carpaint',['carpaint'],cond=lambda c:c[:,0]<-hf+.4)
    if taxi:                                            # Madrid: white with a red band across the front doors
        for v in 'lr': sk.cut(P_((bp+.10,.42),(bp+.34,.42),(bp+.72,.90),(bp+.48,.90)),v,'taxired',['carpaint'])
    # ---- gaps between the panels
    if not lod:
        fa,ra=ax; gp=.0052; bz=belt(0)+.0; dr=fa-R-.075; lines=[]
        if not van:
            lines+=[[(dr-.02,.29),(dr+.02,.55*q),(dr+.0,.80*q),(dr-.05,bz-.0)],[(bp+.012,.29),(bp,bz+.02)],[(dr-.02,.292),(ra+R+.09 if kind!='mini' else bp,.292)]]
            if kind!='mini': lines+=[[(ra+R+.09,.292),(ra+R+.055,.45*q),(ra+R*.80,.72*q),(ra+R*.62,.86*q),(ra+R*.55,belt(ra)+.03)]]
            lines+=([[(hf-.50,.62*q),(fa+R*.72,.69*q),(fa+.05,.79*q)]] if kind!='mini' else [])+[[(ra-R*.75,.64*q),(-hf+.02,.64*q)]]
            fl=sg.Point(ra-.12,.84*q).buffer(.075,quad_segs=8)
        else:
            lines+=[[(1.42,.30),(1.44,1.17)],[(bp-.05,.30),(bp-.05,1.90)],[(1.42,.302),(bp-.05,.302)],[(bp-.10,.30),(bp-.10,1.90)],[(-.78,.30),(-.78,1.90)],[(bp-.10,1.86),(-.78,1.86)],[(bp-.05,1.03),(-2.52,1.03)] ,[(1.30,1.80),(bp-.05,1.90)]]; fl=sg.Point(.95,.92).buffer(.07,quad_segs=8)
        G_=shapely.union_all([lin(l,gp) for l in lines]); sk.cut(G_,'l','gap',['carpaint','taxired','black']); sk.cut(G_ if not van else G_,'r','gap',['carpaint','taxired','black']); sk.cut(fl.difference(fl.buffer(-gp)),'r','gap',['carpaint'])
        bx=[((wl-.13)*u,x) for u,x in((1,wx0-.02),(.965,fa+.35),(.86,hf-.34))] if not van else [(wl-.11,wx0-.05),(wl-.16,hf-.42)]; bon=[]
        for sd in(1,-1): bon.append(lin([(x,sd*y) for y,x in bx],gp))
        sk.cut(shapely.union_all(bon),'t','gap',['carpaint'],cond=lambda c:(c[:,0]>wx0-.1)&(c[:,2]<wz0+.1),face=.55); sk.cut(lin([(-wl+.24,hz+.055),(-.4,hz+.028),(.4,hz+.028),(wl-.24,hz+.055)],gp),'f','gap',['carpaint'],cond=fc)
        zb=belt(-hf+.05); boot=P_((-(wl-.17),zb+.30),(-(wl-.17),zb-.14),(-(wl-.30),.50*q),(wl-.30,.50*q),(wl-.17,zb-.14),(wl-.17,zb+.30)) if not van else sg.box(-(wl-.10),.42,wl-.10,1.88); sk.cut(rnd(boot,.03).boundary.buffer(gp/2),'b','gap',['carpaint'],cond=lambda c:c[:,0]<-hf+.62,face=.45)
        if van: sk.cut(lin([(0,.42),(0,1.88)],gp*1.3),'b','gap',['carpaint'])
    sk.out(b,(S['ws'][0][0]*.1+.5 if False else bp+.12,wz0)); from mathutils.bvhtree import BVHTree; from mathutils import Vector; T=BVHTree.FromPolygons(sk.P.reshape(-1,3).tolist(),np.arange(len(sk.P)*3).reshape(-1,3).tolist())
    ray=lambda o,d:(lambda h:np.array(h) if h is not None else None)(T.ray_cast(Vector(o),Vector(d))[0])
    # ---- wheel wells and wheels
    for a in ax:
        for sd in(1,-1):
            t=np.linspace(-.42,math.pi+.42,(20,12,7)[lod]); y0=Wd/2-.38
            def yo_(u): h=ray((a+(R+(.006,.02,.05)[lod])*math.cos(u),sd*2,S['rw']+(R+(.006,.02,.05)[lod])*math.sin(u)),(0,-sd,0)); return max(y0+.05,min(Wd/2-.01,abs(h[1])-.002)) if h is not None and abs(h[1])>Wd/2-.25 else Wd/2-.12
            arc_=np.array([[(a+R*math.cos(u),sd*y,S['rw']+R*math.sin(u)) for y in(y0,yo_(u))] for u in t]); b.sheet('black',arc_,two=True)
            ring_=[(a+R*math.cos(u),sd*y0,S['rw']+R*math.sin(u)) for u in t]; V=np.array(ring_+[(a,sd*y0,S['rw'])]); n=len(ring_); F=[(i,i+1,n) for i in range(n-1)]; b.add('black',V,F,np.tile([0,sd,0.],(n+1,1))); b.add('black',V,[f_[::-1] for f_ in F],np.tile([0,sd,0.],(n+1,1)))
            if not lod:                                 # rolled edge of the wing, on the body itself
                pts=[]
                for u in np.linspace(-.35,math.pi+.35,30):
                    p=(a+(R+.006)*math.cos(u),sd*2,S['rw']+(R+.006)*math.sin(u)); h=ray(p,(0,-sd,0)); 
                    if h is not None and abs(h[1])>Wd/2-.2: pts.append((a+(R-.002)*math.cos(u),h[1]-.006*sd,S['rw']+(R-.002)*math.sin(u)))
                b.tube('black' if suv else 'carpaint',pts,.009,5)
            wheel(b,a,sd*(Wd/2-.135),S['rw'],S['rw'],sd,lod,style)
    # ---- things on the body
    mx=wx0-.30 if not van else wx0-.42; mz=belt(mx)+.075
    for sd in(1,-1):
        yb=abs(ray((mx,sd*2,mz-.03),(0,-sd,0))[1]); yo=yb+.115; hgt=.165 if not van else .26; mt=.034 if not van else .12; lod>1 and b.box('carpaint' if not van else 'black',mx-.06,sd*yo-.09,mz-.03,.12,.18,.12)
        if lod<2: b.cushion('gloss',mx+.012,sd*yo,mz-.065,.13,.20,.05,n=6,p=4); b.cushion('carpaint' if not van else 'black',mx,sd*yo,mz-.045,.135,.205,hgt,n=8 if not lod else 4,p=3.4)
        if not lod: b.rod('black',(mx-.01,sd*(yb-.02),mz-.045),(mx,sd*(yo-.06),mz-.03),.017,6); b.quad('mirr',(mx-.070,sd*(yo-.085),mz-.03),(mx-.070,sd*(yo+.085),mz-.03),(mx-.070,sd*(yo+.085),mz+mt),(mx-.070,sd*(yo-.085),mz+mt)) if sd<0 else b.quad('mirr',(mx-.070,sd*(yo+.085),mz-.03),(mx-.070,sd*(yo-.085),mz-.03),(mx-.070,sd*(yo-.085),mz+mt),(mx-.070,sd*(yo+.085),mz+mt))
        if not lod:
            for hx in((bp+.07,ax[1]+R+.13) if kind in('sedan','hatch','suv') else (bp+.07,)):
                hz_=belt(hx)-.115; h=ray((hx+.09,sd*2,hz_),(0,-sd,0)); 
                if h is None: continue
                y=h[1]; b.cushion('gap',hx+.09,y-sd*.001,hz_-.028,.15,.012,.05,n=5,p=3); b.cushion('carpaint' if not van else 'black',hx+.09,y+sd*.016,hz_-.014,.205,.026,.030,n=6,p=4)
    pf=lambda d,z,m=None:max((abs(h[0]) for h in(ray((d*3,y,z+e),(-d,0,0)) for y in(-.25,0,.25) for e in(-.05,0,.05)) if h is not None),default=hf)*d
    for d,z in((1,.43*q if kind!='mini' else .46),(-1,pz)): x=pf(d,z); b.box('black',min(x-.012*d,x+.006*d),-.268,z-.064,.018,.536,.128); b.box('plate',min(x+.002*d,x+.011*d),-.26,z-.056,.009,.52,.112)
    if not lod:
        if gw:
            for k in range({'suv':6,'van':5,'sedan':6,'hatch':3}[kind]):
                n_={'suv':6,'van':5,'sedan':6,'hatch':3}[kind]; z=z0-.014-(gh-.028)*(k+.0)/(n_-1); wd=gw*(1-.14*(z0-z)/gh)-.02; pts=[ray((3,y,z),(-1,0,0)) for y in np.linspace(-wd,wd,13)]; b.tube('alloyd' if kind!='sedan' else 'chrome',[p+[.002,0,0] for p in pts if p is not None],.0055,4)
        for k in range(3): z=(.275+.035*k)*q; pts=[ray((3,y,z),(-1,0,0)) for y in np.linspace(-.52,.52,9)]; b.tube('alloyd',[p for p in pts if p is not None],.006,4)
        zz=z0-gh*.5 if gw and kind!='hatch' else hz-.005 if kind!='mini' else hz+.03; h=ray((3,0,zz),(-1,0,0)); b.tube('chrome',[(h[0]-.012,0,zz),(h[0]+.012,0,zz),(h[0]+.016,0,zz)],[.052,.052,.044],20); zz=belt(-hf+.05)-(.10 if kind in('sedan','mini') else .055) if not van else 1.0; h=ray((-3,0,zz),(1,0,0)); b.tube('chrome',[(h[0]+.012,0,zz),(h[0]-.008,0,zz)],.045,18)
        # wipers, aerial, exhaust, roof rails
        for y0_,y1_ in((-.62,-.06),(.06,.60)): p=[ray((3,y,z),(-1,0,0)) for y,z in((y0_ if y0_<0 else y0_+.0,wz0+.045),((y0_+y1_)/2,wz0+.075),(y1_,wz0+.115))]; b.tube('black',[v+[.012,0,.004] for v in p if v is not None],.007,4)
        if not van: xa=min(rx1+.12,-.9); h=ray((xa,0,4),(0,0,-1)); b.cushion('carpaint',xa,0,h[2]-.012,.17,.045,.062,n=6,p=2.4,wr=.0); 
        if kind=='sedan': [b.tube('chrome',[(-hf+.16,sd*.50,.235),(-hf+.035,sd*.50,.235)],.034,14) for sd in(1,-1)]
        if suv:
            for sd in(1,-1): pts=[ray((x,sd*.60,4),(0,0,-1)) for x in np.linspace(.05,-1.65,9)]; b.tube('alloyd',[p+[0,0,(.012 if 0<i<8 else 0)+.012] for i,p in enumerate(pts)],.014,6)
    if taxi: zt=float(roof(-.2)); b.box('taxisign',-.27,-.19,zt+.012,.12,.38,.105,r=.02); b.box('black',-.26,-.17,zt-.02,.10,.34,.035)
    # wheels and lamps are mirrored left to right: turn every triangle the way its normal points, the page draws front faces only
    for L in b.p.values():
        for i,(V,N,uv,c,F,l) in enumerate(L):
            g=np.einsum('ij,ij->i',np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),N[F].sum(1))<0
            if g.any(): F=F.copy(); F[g]=F[g][:,::-1]; L[i]=(V,N,uv,c,F,l)
