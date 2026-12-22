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
        N=smoothn(P,F); N[np.abs(P[:,1])<1e-6,1]=0
        b.add(paint,P,F[~low],N); b.add('black',P,F[low],N)
        for e,g in((0,-1),(nu,1)):
            ring=P[I[e]]; c=ring.mean(0)*[1,0,1]; f=np.array([[k,k+1,m] for k in range(m-1)]); W=np.r_[ring,[c]]; n=np.cross(W[1]-W[0],W[m]-W[0]); f=f if n[0]*g>0 else f[:,::-1]; b.add(paint,W,f,np.tile([g,0,0.],(m+1,1)))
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
        fxx=L/2; hz=interp(S['hood'],np.array([.95]))[0]
        # lights
        b.push(L/2-.15,sd*(Wd/2-.33),hz-.09,0); b.box('headl',-.06,-.17,-.045,.12,.32,.085,r=.03,seg=2); b.pop()
        tz=interp(S['hood'],np.array([-.95]))[0]-.17; b.box('taill',-L/2+.03,sd*(Wd/2-.32)-.17,tz,.08,.34,.09,r=.02)
        b.box(paint,.33*L/2,sd*(Wd/2+.0)-(0 if sd>0 else .16),.98 if kind!='van' else 1.25,.1,.16,.12,r=.04,seg=2)
        for hx in(.12*L/2,-.32*L/2): b.box('chrome',hx,sd*(Wd/2-.006)-.012,.82,.16,.024,.022,r=.008)
    b.box('black',L/2-.075,-.42,.36,.06,.84,.16,r=.02); b.box('plate',L/2-.018,-.26,.42,.02,.52,.11); b.box('plate',-L/2-.004,-.26,.62 if kind!='sedan' else .55,.02,.52,.11); b.box('black',-L/2+.0,-.6,.26,.06,1.2,.12,r=.02)
    if taxi:
        b.box('taxisign',-.05,-.22,zmax+.0,.1,.44,.12,r=.02)
        for sd in(1,-1):   # Madrid taxi: red diagonal band on front doors
            y=sd*(Wd/2+.004); x0=.0; f=[[0,1,2,3]] if sd<0 else [[3,2,1,0]]; b.add('taxired',[(x0-.05,y,.42),(x0+.2,y,.42),(x0+.62,y,.78),(x0+.37,y,.78)],f)
def bus(b):
    """EMT Madrid style blue city bus"""
    L,Wd,H=12,2.5,3.05; b.box('buspaint',-L/2,-Wd/2,.32,L,Wd,H-.32,r=.16,seg=3)
    for sd in(1,-1):
        y=sd*(Wd/2+.004); f=[[0,1,2,3]] if sd<0 else [[3,2,1,0]]; x=-L/2+.35
        for w in(1.5,1.5,1.5,1.5,1.5,1.5,1.2): b.add('carglass',[(x,y,1.25),(x+w-.06,y,1.25),(x+w-.06,y,2.5),(x,y,2.5)],f); x+=w
        b.add('buswhite',[(-L/2+.17,y*.9995,.95),(L/2-.17,y*.9995,.95),(L/2-.17,y*.9995,1.02),(-L/2+.17,y*.9995,1.02)],f)
        for ax in(L/2-2.7,-L/2+3.3): b.tube('black',[(ax,y-.02*sd,.5),(ax,y+.003*sd,.5)],.56,24); wheel(b,ax,sd*(Wd/2-.1),.48,.48,sd)
        b.box('headl',L/2-.06,sd*.95-.2,.65,.08,.4,.16,r=.03); b.box('taill',-L/2-.02,sd*1.05-.08,.8,.05,.16,.5,r=.02)
    for g in(1,-1): x=g*(L/2+.004); f=[[0,1,2,3]] if g>0 else [[3,2,1,0]]; b.add('carglass',[(x,-1.05,1.15 if g>0 else 1.6),(x,1.05,1.15 if g>0 else 1.6),(x,1.05,2.45),(x,-1.05,2.45)],f); b.add('busled',[(x,-.8,2.56),(x,.8,2.56),(x,.8,2.8),(x,-.8,2.8)],f)
    b.box('buswhite',-4,-.9,H-.02,3,1.8,.22,r=.06); b.box('buswhite',1.5,-.8,H-.02,2,1.6,.18,r=.06)
def moto(b):
    for x in(.62,-.62): b.tube('rubber',[(x+.24*math.cos(a),0,.29+.24*math.sin(a)) for a in np.linspace(0,6.283,25)[:-1]],.055,8,closed=True); b.tube('alloy',[(x,-.03,.29),(x,.03,.29)],.19,16)
    b.cushion('carpaint',-.45,0,.62,.85,.34,.34,n=8,p=3); b.cushion('leather',-.35,0,.83,.8,.3,.1,n=8,p=4,col='#1a1716'); b.box('carpaint',-.15,-.15,.28,.6,.3,.07,r=.03); b.rod('black',(.62,0,.29),(.42,0,1.05),.035); b.cushion('carpaint',.43,0,.72,.14,.36,.6,n=8,p=3); b.tube('black',[(.38,-.33,1.02),(.42,0,1.06),(.38,.33,1.02)],.016); b.sphere('headl',.5,0,.92,.06,10); b.box('taill',-.9,-.08,.68,.03,.16,.06)
