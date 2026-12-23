"""Vehicles as lofted bodies with cut wheel arches. x = forward, origin at ground centre."""
from geo import *
def interp(pts,x):
    P=np.array(pts,float); from scipy.interpolate import PchipInterpolator; return PchipInterpolator(P[:,0],P[:,1])(x)
SPEC=dict(
 sedan=dict(L=4.7,W=1.84,wb=2.8,fx=1.44,rw=.335,hood=[(-1,.62),(-.985,.8),(-.93,.98),(-.75,1.03),(-.5,1.0),(.0,.97),(.3,.95),(.45,.93),(.75,.84),(.93,.7),(.985,.55),(1,.42)],roof=[(-.80,1.0),(-.62,1.18),(-.42,1.37),(-.12,1.445),(.08,1.43),(.24,1.25),(.44,.94)]),
 hatch=dict(L=4.05,W=1.78,wb=2.55,fx=1.28,rw=.32,hood=[(-1,.6),(-.99,.85),(-.95,1.0),(-.6,1.0),(.0,.98),(.35,.98),(.5,.96),(.78,.86),(.94,.7),(.985,.55),(1,.42)],roof=[(-.97,1.0),(-.9,1.22),(-.78,1.42),(-.4,1.5),(.02,1.47),(.22,1.3),(.48,.96)]),
 suv=dict(L=4.55,W=1.9,wb=2.7,fx=1.36,rw=.37,hood=[(-1,.7),(-.99,.95),(-.95,1.12),(-.6,1.12),(.0,1.1),(.35,1.1),(.5,1.08),(.8,1.0),(.95,.84),(.985,.65),(1,.5)],roof=[(-.96,1.12),(-.89,1.4),(-.78,1.62),(-.4,1.69),(.02,1.66),(.22,1.45),(.46,1.08)]),
 van=dict(L=5.3,W=2.0,wb=3.2,fx=1.75,rw=.35,hood=[(-1,.6),(-.995,1.0),(-.985,1.2),(-.6,1.2),(.0,1.2),(.5,1.2),(.62,1.17),(.8,1.05),(.94,.88),(.985,.65),(1,.45)],roof=[(-.985,1.2),(-.97,1.8),(-.92,2.05),(-.4,2.12),(.2,2.1),(.42,1.85),(.66,1.15)]))
def wheel(b,x,y,z,r,sd):
    w=.215; b.tube('rubber',[(x,y-w/2*sd,z),(x,y+w/2*sd-.015*sd,z),(x,y+w/2*sd,z)],[r,r,r*.95],26); yy=y+sd*(w/2+.001)
    b.tube('black',[(x,yy-.05*sd,z),(x,yy-.045*sd,z)],r*.7,24)
    b.tube('alloy',[(x+r*.7*math.cos(a),yy-.004*sd,z+r*.7*math.sin(a)) for a in np.linspace(0,2*math.pi,29)[:-1]],.016,6,closed=True)
    for k in range(5):
        for e in(-.13,.13): a=k*2*math.pi/5; b.rod('alloy',(x+.05*math.cos(a),yy+.002*sd,z+.05*math.sin(a)),(x+r*.69*math.cos(a+e),yy-.008*sd,z+r*.69*math.sin(a+e)),.013,5)
    b.tube('alloy',[(x,yy-.03*sd,z),(x,yy+.006*sd,z)],.05,12)
def car(b,kind='sedan',paint='carpaint',taxi=False,nu=64):
    S=SPEC[kind]; L,Wd,wb,rw=S['L'],S['W'],S['wb'],S['rw']; xs=np.sin(np.linspace(-math.pi/2,math.pi/2,nu+1))*.55+np.linspace(-1,1,nu+1)*.45; xs/=xs[-1]
    fx=S['fx']; axles=(fx,fx-wb); top=interp(S['hood'],xs); hw=Wd/2*(1-.16*np.abs(xs)**5-.12*np.abs(xs)**14); sill=.2+.07*np.abs(xs)**8+.05*(xs>.9)
    # section: from centre top -> shoulder -> waist -> sill -> bottom
    ts=[(0,1),(.3,1.0),(.6,.995),(.8,.98),(.91,.95),(.965,.9),(.99,.82),(1,.7),(1.0,.58),(.99,.45),(.985,.3),(.98,.18),(.965,.07),(.93,.0),(.5,-.02),(0,-.02)]
    m=len(ts); V=np.zeros((nu+1,m,3))
    for i,x in enumerate(xs):
        for j,(a,h) in enumerate(ts): V[i,j]=[x*L/2,a*hw[i],sill[i]+h*(top[i]-sill[i])+ (.015 if j in(4,) else 0)]
    # crown nose/tail in plan
    V[:,:,0]-=np.sign(xs)[:,None]*(np.abs(xs)**10)[:,None]*(V[:,:,1]/(Wd/2))**2*.22
    I0=np.arange((nu+1)*m).reshape(nu+1,m); q0=np.stack([I0[:-1,:-1],I0[1:,:-1],I0[1:,1:],I0[:-1,1:]],-1).reshape(-1,4); N0=smoothn(V.reshape(-1,3).copy(),q0); body=[]      # normals of the smooth body, before the arches are cut
    R=rw+.05; keep=np.ones((nu,m-1),bool)
    for ax in axles:
        d=np.hypot(V[:,:,0]-ax,V[:,:,2]-rw); side=np.zeros_like(d,bool); side[:,6:14]=True
        for i in range(nu):
            for j in range(6,m-1):
                q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
                if j<13 and all(d[p]<R+.045 for p in q): keep[i,j]=False
        # snap remaining boundary vertices to the circle
        for i in range(nu+1):
            for j in range(7,14):
                if abs(d[i,j]-R)<.09 or d[i,j]<R:
                    adj=[keep[p,q] for p in(i-1,i) for q in(j-1,j) if 0<=p<nu and 0<=q<m-1]
                    if any(adj) and not all(adj):
                        v=V[i,j,[0,2]]-[ax,rw]; v/=np.linalg.norm(v)+1e-9
                        if v[1]>-.6: V[i,j,0],V[i,j,2]=ax+v[0]*R,rw+v[1]*R
    I=np.arange((nu+1)*m).reshape(nu+1,m); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1)
    for sd in(1,-1):
        P=(V*[1,sd,1]).reshape(-1,3); F=q[keep].reshape(-1,4); F=F if sd>0 else F[:,::-1]
        # colour split: lower trim black
        cz=P[F][:,:,2].mean(1); low=cz<.27
        N=N0*[1,sd,1]; N[np.abs(P[:,1])<1e-6,1]=0; body.append((P,F))
        b.add(paint,P,F[~low],N); b.add('black',P,F[low],N)
        for e,g in((0,-1),(nu,1)):
            ring=P[I[e]]; c=ring.mean(0)*[1,0,1]; f=np.array([[k,k+1,m] for k in range(m-1)]); W=np.r_[ring,[c]]; n=np.cross(W[1]-W[0],W[m]-W[0]); f=f if n[0]*g>0 else f[:,::-1]; b.add(paint,W,f,np.tile([g,0,0.],(m+1,1))); body.append((W,np.c_[f,f[:,2]]))
        for ax in axles:
            aa=np.linspace(-.3,math.pi+.3,16); b.sheet('black',np.array([[(ax+R*math.cos(a),y*sd,rw+R*math.sin(a)) for y in(Wd/2-.03,Wd/2-.4)] for a in aa]),two=True); b.add('black',[(ax-R,sd*(Wd/2-.4),.1),(ax+R,sd*(Wd/2-.4),.1),(ax+R,sd*(Wd/2-.4),rw+R),(ax-R,sd*(Wd/2-.4),rw+R)],[[0,1,2,3],[3,2,1,0]],None)
            wheel(b,ax,sd*(Wd/2-.115),rw,rw,sd)
    # greenhouse
    rp=S['roof']; gx=np.linspace(rp[0][0],rp[-1][0],33); gz=interp(rp,gx); base=interp(S['hood'],gx)-.02; gh=np.maximum(gz-base,.0); zmax=gz.max(); hb=np.interp(gx,xs,hw)*.955; k=8
    G=np.zeros((33,k+3,3)); 
    for i in range(33):
        h=gh[i]; tw=hb[i]-.19*(h/(zmax-base.min()))
        for j in range(k+3):
            if j<=3: a=j/3; w=tw*(.0+.88*a); z=gz[i]-.012*a*a
            elif j<=5: a=(j-3)/2; w=tw*(.88+.12*math.sin(a*1.57)); z=gz[i]-.012-.05*min(1,h/.3)*(1-math.cos(a*1.57))
            else: a=(j-5)/(k+2-5); w=tw+(hb[i]-tw)*a; z=(gz[i]-.012-.05*min(1,h/.3))*(1-a)+base[i]*a
            G[i,j]=[gx[i]*L/2,w,max(z,base[i])]
    J=np.arange(33*(k+3)).reshape(33,k+3); qq=np.stack([J[:-1,:-1],J[1:,:-1],J[1:,1:],J[:-1,1:]],-1)
    slope=np.gradient(gz,gx*L/2); roofz=zmax-.11; xm=gx*L/2
    pill=[-.12 if kind!='van' else .16]
    for sd in(1,-1):
        P=(G*[1,sd,1]).reshape(-1,3); F=[];K=[]
        for i in range(32):
            for j in range(k+2):
                zc=(gz[i]+gz[i+1])/2; x=(gx[i]+gx[i+1])/2; fr=(x-gx[0])/(gx[-1]-gx[0]); windscreen=zc<roofz
                if j<3: g=windscreen
                elif j<5: g=False
                else: g=(k+1>=j) and gh[i]>.12 and gh[i+1]>.12 and .07<fr<.93 and min(abs(x-p) for p in pill)>.018 and not(kind=='van' and x<.1)
                F.append(qq[i,j]);K.append(g)
        F=np.array(F);K=np.array(K); F=F if sd>0 else F[:,::-1]; N=smoothn(P,F); N[np.abs(P[:,1])<1e-6,1]=0; b.add('carglass',P,F[K],N); b.add(paint,P,F[~K],N)
        body.append((P,F)); mx=.40*L/2 if kind!='van' else .56*L/2; mz={'sedan':.99,'hatch':1.02,'suv':1.16,'van':1.27}[kind]
        b.cushion(paint,mx,sd*(Wd/2+.055),mz+.05,.13,.20,.14,n=6,p=3.2); b.rod('black',(mx+.02,sd*(Wd/2-.09),mz-.02),(mx,sd*(Wd/2+.03),mz+.01),.018,5); b.box('glassm' if False else 'carglass',mx-.075,sd*(Wd/2+.055)-.08,mz,.008,.16,.10)
    # everything below lies on the body itself: outlines are projected onto it, so lamps and gaps follow the curves
    from mathutils.bvhtree import BVHTree; from mathutils import Vector; Vv=[];Ff=[];o=0
    for P,F in body: Vv.append(P);Ff.append(np.concatenate([F[:,[0,1,2]],F[F[:,2]!=F[:,3]][:,[0,2,3]]])+o);o+=len(P)
    T=BVHTree.FromPolygons(np.concatenate(Vv).tolist(),np.concatenate(Ff).tolist())
    def dec(m,c,d,nu_=6,nv=2,off=.004,rnd=0.):
        """c: 4 corners (u,z) seen from d = +x front, -x back, 1/-1 side"""
        c=np.array(c,float); L_=[]
        for a in np.linspace(0,1,nu_+1):
            for e in np.linspace(0,1,nv+1):
                k=rnd*(max(0,abs(2*a-1)-.6)/.4)**2; e2=.5+(e-.5)*(1-k); u,z=(c[0]*(1-a)+c[1]*a)*(1-e2)+(c[3]*(1-a)+c[2]*a)*e2
                if d in('f','b'): g=1 if d=='f' else -1; h=T.ray_cast(Vector((g*L,u,z)),Vector((-g,0,0)))
                else: h=T.ray_cast(Vector((u,d*3,z)),Vector((0,-d,0)))
                if h[0] is None: return
                n=np.array(h[1]); n=n if n@(np.array([1,0,0]) if d=='f' else np.array([-1,0,0]) if d=='b' else np.array([0,d,0]))>0 else -n; L_.append(np.array(h[0])+n*off)
        V=np.array(L_); I=np.arange(len(V)).reshape(nu_+1,nv+1); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); n=np.cross(V[q[0,1]]-V[q[0,0]],V[q[0,3]]-V[q[0,0]]); w=np.array([1,0,0]) if d=='f' else np.array([-1,0,0]) if d=='b' else np.array([0,d,0]); q=q if n@w>0 else q[:,::-1]; b.add(m,V,q,smoothn(V,q))
    k={'sedan':0,'hatch':.02,'suv':.14,'van':.20}[kind]; hwf=Wd/2
    for sd in(1,-1):
        S_=lambda *c:[(sd*u,z) for u,z in c]
        dec('black',S_((hwf-.50,.60+k),(hwf-.075,.625+k),(hwf-.085,.755+k),(hwf-.47,.70+k)),'f',9,3,.004,.5); dec('headl',S_((hwf-.45,.635+k),(hwf-.12,.65+k),(hwf-.12,.735+k),(hwf-.44,.69+k)),'f',8,2,.008,.6)
        dec('black',S_((hwf-.42,.33+k*.5),(hwf-.12,.34+k*.5),(hwf-.12,.45+k*.6),(hwf-.36,.43+k*.6)),'f',6,2,.004,.4); dec('buswhite',S_((hwf-.30,.375+k*.5),(hwf-.19,.375+k*.5),(hwf-.19,.415+k*.5),(hwf-.30,.415+k*.5)),'f',3,1,.008,.5)
        z=.74+k*1.2; tall=kind in('suv','van','hatch')
        dec('taill',S_((hwf-(.30 if tall else .52),z),(hwf-.07,z),(hwf-.075,z+(.20 if tall else .11)),(hwf-(.26 if tall else .50),z+(.17 if tall else .10))),'b',7,3,.006,.35); dec('buswhite',S_((hwf-.27,z+.02),(hwf-.13,z+.02),(hwf-.13,z+.055),(hwf-.26,z+.055)),'b',4,1,.010,.4)
        # sills, door gaps, waist trim, handles, arches
        bp=pill[0]*L/2; fr_=fx-rw-.13; bk=fx-wb+rw+.12; wz=interp(S['hood'],np.array([0.]))[0]-.05
        dec('black',[(bk-.02,.29),(fr_+.02,.29),(fr_+.02,.345),(bk-.02,.345)],sd,14,1)
        for x0,x1 in((fr_+.02,fr_+.06),(bp,bp)):
            for i in range(5): zz=np.linspace(.36,wz,6); xx=x0+(x1-x0)*np.linspace(0,1,6); dec('black',[(xx[i]-.0045,zz[i]),(xx[i]+.0045,zz[i]),(xx[i+1]+.0045,zz[i+1]),(xx[i+1]-.0045,zz[i+1])],sd,1,1,.0015)
        if kind!='van':
            zz=np.linspace(.62,wz,5); xx=bk-.06-.14*np.linspace(0,1,5)**.6
            for i in range(4): dec('black',[(xx[i]-.0045,zz[i]),(xx[i]+.0045,zz[i]),(xx[i+1]+.0045,zz[i+1]),(xx[i+1]-.0045,zz[i+1])],sd,1,1,.0015)
        else: dec('black',[(-L/2+.35,.98),(bp,.98),(bp,.99),(-L/2+.35,.99)],sd,12,1,.0015)
        dec('black',[(-.62*L/2,wz+.015),(.30*L/2,wz+.005),(.30*L/2,wz+.028),(-.62*L/2,wz+.038)],sd,16,1,.005)
        for hx in(bp+.10,bk+.0) if kind!='van' else(bp+.10,): 
            h=T.ray_cast(Vector((hx+.08,sd*3,wz-.12)),Vector((0,-sd,0)))
            if h[0]: y=h[0][1]; b.box(paint,hx,min(y,y+.035*sd),wz-.135,.19,.035,.030,r=.012,seg=2)
        for ax in axles: t=np.linspace(-.12,math.pi+.12,22); b.tube('black',[(ax+(R+.004)*math.cos(a),sd*(np.interp(ax+R*math.cos(a),xs*L/2,hw)-.012),rw+(R+.004)*math.sin(a)) for a in t],.016,5)
    dec('black',[(-.40,.545+k),(.40,.545+k),(.36,.665+k),(-.36,.665+k)],'f',10,3,.004,.25); [dec('chrome' if i in(0,3) else 'alloy',[(-.38,.555+k+.03*i),(.38,.555+k+.03*i),(.38,.562+k+.03*i),(-.38,.562+k+.03*i)],'f',10,1,.010) for i in range(4)]
    h=T.ray_cast(Vector((L,0,.61+k)),Vector((-1,0,0)))[0]; b.tube('chrome',[(h[0]-.01,0,.61+k),(h[0]+.02,0,.61+k)],.052,16)
    dec('black',[(-.58,.27+k*.4),(.58,.27+k*.4),(.52,.40+k*.5),(-.52,.40+k*.5)],'f',12,2,.004,.2); dec('black',[(-hwf+.2,.28),(hwf-.2,.28),(hwf-.22,.43+k*.4),(-hwf+.22,.43+k*.4)],'b',12,2,.004,.1)
    for d,z in((1,.415+k*.5),(-1,.56+k)):
        hh=[T.ray_cast(Vector((d*L,y,z+e)),Vector((-d,0,0)))[0] for y in(-.26,0,.26) for e in(0,.055,.11)]; px=max(d*h[0] for h in hh if h)*d; b.box('black',min(px-d*.03,px+d*.008),-.275,z-.012,.038,.55,.134,r=.008); b.box('plate',min(px,px+d*.014),-.26,z,.014,.52,.11)
    dec('black',[(-.62,.70+k),(.62,.70+k),(.62,.706+k),(-.62,.706+k)],'b',10,1,.0015)
    ha=T.ray_cast(Vector((-.36*L/2,0,4)),Vector((0,0,-1)))[0]; b.tube('black',[(ha[0]+.03,0,ha[2]-.01),(ha[0],0,ha[2]+.03),(ha[0]-.10,0,ha[2]+.065)],[.03,.022,.006],7)
    if taxi:
        b.box('taxisign',-.05,-.22,zmax+.0,.1,.44,.12,r=.02)
        for sd in(1,-1):   # Madrid taxi: red diagonal band on front doors
            y=sd*(Wd/2+.004); x0=.0; f=[[0,1,2,3]] if sd<0 else [[3,2,1,0]]; b.add('taxired',[(x0-.05,y,.42),(x0+.2,y,.42),(x0+.62,y,.78),(x0+.37,y,.78)],f)
def bus(b):
    """EMT Madrid style blue city bus: glass band over a low floor, doors on the kerb side, driver, seats, mirrors, wipers"""
    L,Wd,H=12,2.5,3.0; hw=Wd/2; P=lambda q:[(L/2-.02,-hw+q),(L/2-.02,hw-q)]
    def ring(z,ins,nose=0): r=.28; o=[]; [o.extend([(sx*(L/2-ins-r-(nose if sx>0 else 0))+r*math.cos(a),sy*(hw-ins-r)+r*math.sin(a),z) for a in np.linspace(a0,a0+math.pi/2,6)]) for sx,sy,a0 in((1,-1,-math.pi/2),(1,1,0),(-1,1,math.pi/2),(-1,-1,math.pi))]; return np.array(o)
    R=[ring(.30,.03),ring(.36,.0),ring(1.02,.0,.02)]; n=len(R[0])
    def loft(m,A,B_): i=np.arange(n); j=(i+1)%n; V=np.r_[A,B_]; F=np.stack([i,j,j+n,i+n],1); b.add(m,V,F,smoothn(V,F))
    loft('black',ring(.24,.10),R[0]); loft('buspaint',R[0],R[1]); loft('buspaint',R[1],R[2]); loft('black',R[2],ring(1.08,.012,.025)); loft('carglass',ring(1.08,.012,.025),ring(2.42,.05,.16)); loft('buspaint',ring(2.42,.045,.155),ring(2.62,.06,.17)); loft('buspaint',ring(2.62,.06,.17),ring(2.88,.10,.21)); loft('buswhite',ring(2.88,.10,.21),ring(3.0,.30,.42)); T=ring(3.0,.30,.42); b.poly('buswhite',T[:,:2],3.0)
    loft('buswhite',ring(.93,-.003,.02),ring(.985,-.003,.02))
    for x in(-3.6,.4,3.2): b.box('buswhite',x-1.0,-.75,2.98,2.0,1.5,.26,r=.09)
    for sd in(1,-1):
        y=sd*(hw+.001)
        for x in(-4.55,-3.05,-1.55,-.05,1.45,2.95,4.4): b.box('black',x-.035,min(y-.055*sd,y+.004*sd),1.05,.07,.06,1.4)      # window posts
        for ax in(L/2-2.7,-L/2+3.3):
            b.tube('black',[(ax,y-.02*sd,.5),(ax,y+.006*sd,.5)],.60,28); wheel(b,ax,sd*(hw-.1),.48,.48,sd); t=np.linspace(-.25,math.pi+.25,20); b.tube('buspaint',[(ax+.62*math.cos(a),y+.004*sd,.5+.62*math.sin(a)) for a in t],.03,6)
        for x in np.arange(-5.2,5.4,1.3): b.box('amberl',x-.05,min(y,y+.012*sd),.52,.1,.012,.05) if not any(abs(x-a)<.75 for a in(L/2-2.7,-L/2+3.3)) else None
        for x in(-4.8,-1.0,1.2): b.box('black',x,min(y,y+.006*sd),.40,.9,.006,.42) if sd>0 else None
        b.tube('black',[(L/2-.45,sd*(hw-.12),2.62),(L/2+.28,sd*(hw+.12),2.60),(L/2+.34,sd*(hw+.2),2.42)],.028,6); b.box('black',L/2+.26,sd*(hw+.2)-.13,1.92,.12,.26,.52,r=.05,seg=2)
        b.box('headl',L/2-.10,sd*.92-.21,.60,.09,.42,.13,r=.03); b.box('amberl',L/2-.10,sd*1.02-.09,.76,.08,.18,.06,r=.02); b.box('taill',-L/2-.012,sd*1.06-.06,.75,.05,.12,.62,r=.02); b.box('amberl',-L/2-.014,sd*1.06-.05,1.4,.05,.1,.12,r=.02)
    for x in(4.55,.75):             # doors, kerb side
        for q in(0,.62): b.box('black',x+q-.6,-hw-.012,.36,.05,.03,2.1); b.box('carglass',x+q-.55,-hw-.008,.46,.5,.02,1.95)
        b.box('black',x+.64,-hw-.012,.36,.05,.03,2.1); b.box('black',x-.6,-hw-.012,.33,1.29,.03,.06); b.box('black',x-.6,-hw-.012,2.42,1.29,.03,.06)
    b.box('black',L/2-.17,-1.0,2.44,.05,2.0,.30,r=.02); b.quad('busled',(L/2-.105,-.85,2.48),(L/2-.105,.85,2.48),(L/2-.125,.85,2.7),(L/2-.125,-.85,2.7)); b.box('black',-L/2+.04,-.5,2.45,.05,1.0,.26,r=.02); b.quad('busled',(-L/2+.035,.4,2.49),(-L/2+.035,-.4,2.49),(-L/2+.035,-.4,2.67),(-L/2+.035,.4,2.67))
    for y0,y1 in((-.75,-.1),(.75,.12)): b.rod('black',(L/2+.0,y0,1.06),(L/2-.02,y1,1.62),.014,5)
    b.box('black',L/2-.05,-1.05,.33,.07,2.1,.2,r=.03); b.box('plate',L/2+.012,-.26,.40,.015,.52,.11); b.box('plate',-L/2-.012,-.26,.50,.015,.52,.11); b.box('black',-L/2-.01,-.95,1.25,.03,1.9,.55); [b.box('ironb',-L/2-.02,-.9,1.3+.07*k,.03,1.8,.03) for k in range(7)]
def moto(b):
    for x in(.62,-.62): b.tube('rubber',[(x+.24*math.cos(a),0,.29+.24*math.sin(a)) for a in np.linspace(0,6.283,25)[:-1]],.055,8,closed=True); b.tube('alloy',[(x,-.03,.29),(x,.03,.29)],.19,16)
    b.cushion('carpaint',-.45,0,.62,.85,.34,.34,n=8,p=3); b.cushion('leather',-.35,0,.83,.8,.3,.1,n=8,p=4,col='#1a1716'); b.box('carpaint',-.15,-.15,.28,.6,.3,.07,r=.03); b.rod('black',(.62,0,.29),(.42,0,1.05),.035); b.cushion('carpaint',.43,0,.72,.14,.36,.6,n=8,p=3); b.tube('black',[(.38,-.33,1.02),(.42,0,1.06),(.38,.33,1.02)],.016); b.sphere('headl',.5,0,.92,.06,10); b.box('taill',-.9,-.08,.68,.03,.16,.06)
    # rider: jacket, jeans, shoes, helmet in the bike's colour with a dark visor
    j,h='#4a4338','#33425c'; b.tube('awnc',[(-.36,0,.90),(-.33,0,1.06),(-.24,0,1.27),(-.17,0,1.42),(-.13,0,1.50),(-.10,0,1.56)],[.15,.17,.185,.18,.10,.065],14,j)
    for s in(-1,1):
        b.tube('awnc',[(-.18,s*.13,1.44),(-.13,s*.21,1.40),(.02,s*.29,1.19),(.12,s*.31,1.12),(.36,s*.30,1.06)],[.075,.075,.056,.05,.04],10,j); b.sphere('leather',.38,s*.30,1.055,.05,10,'#121212')
        b.tube('awnc',[(-.34,s*.09,.95),(-.12,s*.17,.95),(.16,s*.20,.88),(.20,s*.20,.80),(.14,s*.19,.55),(.10,s*.18,.40)],[.10,.10,.078,.07,.056,.048],10,h); b.cushion('rubber',.15,s*.18,.33,.28,.10,.10,n=8,p=3)
    b.sphere('carpaint',-.06,0,1.68,.145,18); b.sphere('carglass',.012,0,1.675,.112,16)
