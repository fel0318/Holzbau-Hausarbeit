"""Puerta de Alcala: granite body with white Colmenar stone, built from closed solids only.
Model space: x along the width, front (-y) = the east side with ten columns, z up. gate(B) fills a Bucket;
`gate.py shade <out.npz>` refines the mesh and stores light in the vertex colours: r = open sky, g = washed by rain."""
import os; from geo import *
TAU=2*math.pi; GR,LS='gategr','gatels'; D=2.9; X=18.4; ZW=9.75; AR=4.9; SP=6.2
OPS=[(-15.4,3.0,5.0,0),(-8.2,AR,SP,1),(0,AR,SP,1),(8.2,AR,SP,1),(15.4,3.0,5.0,0)]
PIERS=[-12.28,-4.1,4.1,12.28]
S=np.load(os.environ.get('GATE',os.path.join(os.path.dirname(os.path.abspath(__file__)),'gate.npz')))
rect=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def off(P,d):
    """offset an axis-aligned ccw outline outwards, mitred"""
    P=np.array(P,float); a=P-np.roll(P,1,0); b=np.roll(P,-1,0)-P; n=lambda v:np.stack([v[:,1],-v[:,0]],1)/np.linalg.norm(v,axis=1,keepdims=True); na,nb=n(a),n(b); s=na+nb; s[np.abs((na*nb).sum(1))>.5]*=.5; return P+s*d
def mould(B,m,P,prof,top=True,bottom=False):
    """profile [(out,z)...] bottom to top, run around the closed outline P"""
    R=[np.c_[off(P,d),np.full(len(P),z)] for d,z in prof]; n=len(P)
    for a,b in zip(R[:-1],R[1:]):
        V=np.concatenate([a,b]); i=np.arange(n); j=(i+1)%n; F=np.stack([i,j,j+n,i+n],1); L=np.linalg.norm(a[j]-a[i],axis=1); B.add(m,V,F)
    if top: B.poly(m,R[-1][:,:2],prof[-1][1])
    if bottom or prof[0][0]>0: T=triangulate(R[0][:,:2]); B.add(m,R[0],T[:,::-1],np.tile([0,0,-1.],(n,1)))
def grid(B,m,P,smooth=False):
    """(a,b,3) grid of points -> quads"""
    a,b=P.shape[:2]; I=np.arange(a*b).reshape(a,b); B.add(m,P.reshape(-1,3),np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4),'s' if smooth else None)
def scan(B,m,k,x,y,z,h,r=0,sx=1,tilt=0,d=1.):
    V=S[k+'V']*[h*sx,h*d,h]; F=S[k+'F']; F=F[:,::-1] if sx*d<0 else F
    if tilt: c,s=math.cos(math.radians(tilt)),math.sin(math.radians(tilt)); V=V@np.array([[c,0,-s],[0,1,0],[s,0,c]]).T
    B.push(x,y,z,r); B.add(m,V,F,'s'); B.pop()
def body(B):
    n1,n2,ny=10,8,8; cols=[(-X,0,OPS[0][2])]            # (x, lowest z, spring height)
    st=[]                                                # strips: (left col, right col, solid down to the ground?)
    prev=(-X,OPS[0][2])
    def zl(x,h,c): return np.concatenate([np.linspace(0,h,n1+1),np.linspace(c,ZW,n2+1)[1:]])
    def face(xa,ha,xb,hb):
        t=np.linspace(0,1,max(2,int((xb-xa)/.5)+1)); Z=np.array([zl(0,ha+(hb-ha)*q,ha+(hb-ha)*q) for q in t]); Xg=xa+(xb-xa)*t[:,None]+0*Z
        for s in(-1,1): P=np.stack([Xg,0*Z+s*D,Z],-1); grid(B,GR,P if s<0 else P[::-1])
    yy=np.linspace(-D,D,ny+1)
    for cx,w,h,ar in OPS:
        face(prev[0],prev[1],cx-w/2,h); t=np.linspace(0,1,25 if ar else 7); xs=cx-w/2*np.cos(math.pi*t) if ar else cx-w/2+w*t; zc=h+(w/2*np.sin(math.pi*t) if ar else 0*t)
        Z=np.array([np.linspace(c,ZW,n2+1) for c in zc]); Xg=xs[:,None]+0*Z
        for s in(-1,1): P=np.stack([Xg,0*Z+s*D,Z],-1); grid(B,GR,P if s<0 else P[::-1])
        for x,sg in((cx-w/2,1),(cx+w/2,-1)):
            zz=np.linspace(0,h,n1+1); P=np.stack([np.full((ny+1,n1+1),x),yy[:,None]+0*zz,zz+0*yy[:,None]],-1); grid(B,GR,P if sg>0 else P[::-1])
        grid(B,GR,np.stack([xs[:,None]+0*yy,yy+0*xs[:,None],zc[:,None]+0*yy],-1)[:,::-1] ,bool(ar))      # soffit
        prev=(cx+w/2,h)
    face(prev[0],prev[1],X,OPS[-1][2])
    zz=zl(0,OPS[0][2],OPS[0][2])
    for x,sg in((-X,-1),(X,1)): P=np.stack([np.full((ny+1,len(zz)),x),yy[:,None]+0*zz,zz+0*yy[:,None]],-1); grid(B,GR,P if sg>0 else P[::-1])
def capital(B,x,y,z,r,s):
    B.lathe(LS,x,y,z,[(r*.86,0),(r*.98,.03),(r*.98,.08),(r*.9,.1),(r*.9,.16),(r*1.18,.34),(r*1.18,.38),(0,.385)],24)
    for k in range(16): a=k*TAU/16; B.sphere(LS,x+r*1.05*math.cos(a),y+r*1.05*math.sin(a),z+.25,.062,5,sz=1.3)
    for q in(-1,1):       # volutes: a closed scroll with the spiral and its eye in relief on both ends
        cx=x+q*r*1.12; cz=z+.2; R0=.245; yy=np.linspace(-1,1,9); hw=r*1.02
        rr=R0*(1-.28*(1-yy**2)); th=np.linspace(0,TAU,17); P=np.stack([cx+rr[:,None]*np.cos(th),y+hw*yy[:,None]+0*th,cz+rr[:,None]*np.sin(th)],-1); grid(B,LS,P,True)
        for e in(-1,1):
            c=np.array([[cx,y+e*hw,cz]]); ring=np.stack([cx+R0*np.cos(th[:-1]),np.full(16,y+e*hw),cz+R0*np.sin(th[:-1])],-1); F=np.stack([np.arange(16),(np.arange(16)+1)%16,np.full(16,16)],1); B.add(LS,np.r_[ring,c],F if e<0 else F[:,::-1])
            t=np.linspace(0,1,22); a=math.pi/2-q*t*TAU*2.1; rs=(R0-.03)*(1-t)**.8+.03; B.tube(LS,np.stack([cx+rs*np.cos(a),np.full(22,y+e*(hw+.005)),cz+rs*np.sin(a)],1),.026*(1-.45*t),4); B.sphere(LS,cx,y+e*hw,cz,.052,8)
    B.box(LS,x-r*1.12,y-r*1.0,z+.36,r*2.24,r*2.0,.07); mould(B,LS,rect(x-r*1.3,y-r*1.12,x+r*1.3,y+r*1.12),[(-.05,.43+z),(0,.47+z),(0,.55+z)],True,True)
ATT=[(.09,0),(.13,.05),(.13,.14),(.09,.19),(.045,.21),(.03,.27),(.045,.32),(.085,.35),(.085,.42),(.03,.46)]
def column(B,x,s):
    r=.47; y=s*(D+.36); B.poly(LS,rect(x-.68,y-.68,x+.68,y+.68),1.36,.14); B.lathe(LS,x,y,1.5,[(r+d*1.15,z) for d,z in ATT]+[(r*.9,.465)],24)
    t=np.linspace(0,1,9); B.lathe(LS,x,y,1.96,[(r*(1-.15*max(0,q-.33)**1.4/.67**1.4),q*7.24) for q in t],24); capital(B,x,y,9.2,r*.95,s)
def pilaster(B,x,s,w=.92,out=.24):
    y0,y1=sorted((s*(D-.1),s*(D+out))); P=rect(x-w/2,y0,x+w/2,y1); B.poly(LS,off(P,.13),1.36,.14); mould(B,LS,P,[(.12,1.5),(.12,1.64),(.05,1.7),(.09,1.78),(0,1.88),(0,9.05),(.05,9.09),(.05,9.15),(0,9.18),(0,9.35),(.08,9.5),(.13,9.55),(.13,9.75)])
    for q in(-1,1): B.push(x+q*(w/2-.06),s*(D+out+.02),9.42,0); B.sphere(LS,0,0,0,.17,10); B.pop()
def outline(east,west,end=0.):
    """plan of the entablature: breaks forward over every column group"""
    f=[(-X-end,-D),]
    for a,b,o in east: f+=[(a,-D),(a,-D-o),(b,-D-o),(b,-D)] if a>-X+.01 and b<X-.01 else [(a,-D-o),(b,-D-o),(b,-D)] if a<=-X+.01 else [(a,-D),(a,-D-o),(b,-D-o)]
    g=[]
    for a,b,o in west: g+=[(a,D),(a,D+o),(b,D+o),(b,D)] if a>-X+.01 and b<X-.01 else [(a,D+o),(b,D+o),(b,D)] if a<=-X+.01 else [(a,D),(a,D+o),(b,D+o)]
    P=f[1:]+g[::-1]; return P
def slab(B,V,t=.03,flip=False):
    V=np.asarray(V,float); V=V[:,::-1] if flip else V; m,n=V.shape[:2]; I=np.arange(m*n).reshape(m,n); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); P=V.reshape(-1,3); N=smoothn(P,q); A=P+N*t/2; C=P-N*t/2; B.add(LS,A,q,N); B.add(LS,C,q[:,::-1],-N)
    e=np.r_[I[:,0],I[-1,1:],I[-2::-1,-1],I[0,-2:0:-1]]; k=len(e); i=np.arange(k); j=(i+1)%k; B.add(LS,np.r_[A[e],C[e]],np.stack([i,i+k,j+k,j],1))
def garland(B,x0,x1,y,z,sag,n=15,r=.13,seed=1):
    R=np.random.default_rng(seed)
    for i,t in enumerate(np.linspace(0,1,n)):
        k=.55+.6*math.sin(math.pi*t); p=(x0+(x1-x0)*t,y,z-sag*4*t*(1-t))
        for j in range(3): a=R.uniform(0,TAU); B.sphere(LS,p[0]+.6*r*k*math.cos(a),y,p[2]+.6*r*k*math.sin(a),r*k*R.uniform(.75,1.05),6)
    for x,q in((x0,-1),(x1,1)):
        V=np.array([[(x+q*(.02+.05*v+.05*math.sin(v*5+i)),y+.05*math.cos(i*2.1+v*3)-.03,z+.1-v*.95) for i in(-1.,-.4,.2,.8)] for v in np.linspace(0,1,8)]); V[...,0]+=np.array([-.1,-.03,.04,.1])*(1+.6*np.linspace(0,1,8)[:,None]); slab(B,V); B.sphere(LS,x,y,z+.08,.13,8)
def feathers(B,x,y,z,sg,h=1.5):
    """a carved wing: overlapping quills fanned out from the shoulder"""
    for L,n,o,w in((1.,11,0,.15),(.6,10,.07,.14),(.3,8,.12,.12)):
        for i in range(n):
            t=i/(n-1); base=np.array([.62*t,0,.34*math.sin(t*math.pi*.62)])*h*(.55+.45*L); a=math.radians(-72+142*t**1.25); l=h*L*(.55+.65*t); u=np.linspace(0,1,7); ww=w*h*np.sin(np.clip(u*2.2+.75,0,math.pi))**.55; c=np.array([math.cos(a),0,math.sin(a)]); p=np.array([-math.sin(a),0,math.cos(a)])
            V=np.array([[(base+c*l*(q-.05)+p*ww[k]*e/2)*[sg,1,1]+[x,y-(o+.022*(i%2)+.05*math.sin(q*2.4)-.035*abs(e)),z] for e in(-1,-.4,.4,1)] for k,q in enumerate(u)]); slab(B,V,.035,sg<0)
def banner(B,x,y,z,x2,z2,w,seed):
    B.rod(LS,(x,y,z),(x2,y,z2),.05,7); d=np.array([x2-x,0,z2-z]); L=np.linalg.norm(d); d/=L; B.lathe(LS,x2,y,z2-.02,[(.05,0),(.1,.1),(.05,.22),(0,.42)],8); sg=np.sign(d[0]) or 1; R=np.random.default_rng(seed); ph=R.uniform(0,6)
    u=np.linspace(0,1,9); v=np.linspace(0,1,9); V=np.array([[np.array([x2,y,z2])-d*(.15+.62*L*a)+np.array([sg*b*w*.55,0,-b*w])+np.array([0,.11*math.sin(a*7+b*4+ph)*b**.5+.03,-.12*a*b]) for b in v] for a in u]); slab(B,V)
def trophy(B,x,y,z,k,seed):
    """captured arms: cuirass, plumed helmet, shields and banners"""
    B.push(x,y,z,0,k); s=(-1)**seed
    for i,(a,l) in enumerate(((-.62,3.1),(-.3,3.4),(.34,3.3),(.66,3.0))): banner(B,a*.3,.16+.07*i,.35,a*2.0,l,.95+.1*(i%2),seed*7+i)
    for a in(-34,30): B.rod(LS,(0,-.05+.02*a/30,.7),(math.sin(math.radians(a))*2.3,-.05,.7+math.cos(math.radians(a))*2.2),.032,6)
    scan(B,LS,'shield',-.62,-.38,.02,1.75,0,1,-24); scan(B,LS,'shield',.66,-.36,.02,1.65,0,1,26); scan(B,LS,'shield',0,.5,.1,1.7,180,1,8)
    B.lathe(LS,0,0,0,[(.62,0),(.58,.25),(.4,.4),(.37,.48),(.51,.5),(.51,.52),(0,.54)],16); V=[]   # cuirass
    th=np.linspace(0,TAU,29); zz=np.linspace(0,1,13); prof=np.interp(zz,[0,.12,.3,.62,.85,1],[.5,.42,.36,.47,.42,.17]); P=np.array([[(r*1.12*math.cos(a),r*.78*math.sin(a)*(1+.10*max(0,-math.sin(a))*math.exp(-((q-.66)/.14)**2)*abs(math.cos(a*1.0))*2),.5+q*1.05) for a in th] for q,r in zip(zz,prof)]); grid(B,LS,P[::-1],True)
    for a in np.linspace(0,TAU,15)[:-1]: B.push(.52*math.cos(a),.38*math.sin(a),.28,math.degrees(a)+90); B.box(LS,-.095,-.035,0,.19,.07,.36,r=.02); B.pop()
    for q in(-1,1): B.sphere(LS,q*.47,0,1.28,.2,10)
    B.lathe(LS,0,0,1.52,[(.14,0),(.13,.12),(.2,.2),(.25,.3),(.27,.44),(.22,.6),(.1,.7),(0,.72)],16); B.lathe(LS,0,-.02,1.76,[(.2,-.01),(.27,0),(.36,.02),(.36,.05),(.27,.08)],16)
    t=np.linspace(-.2,1,14); c=np.stack([0*t,.34*np.sin(t*2.6)*1.05+.02,2.05+.36*np.cos(t*2.6)],1); B.tube(LS,c,.05+.075*np.sin(np.clip((t+.2)/1.2,0,1)*math.pi)**.7,7); B.pop()
def arms(B,z):
    """royal arms: oval shield in a scrolled frame under a crown"""
    def oval(m,cx,y,cz,a,b,d,s,n=36,rings=7):
        t=np.linspace(0,TAU,n+1); q=np.linspace(0,1,rings); P=np.array([[(cx+a*u*math.cos(v),y+s*d*math.sqrt(1-u*u*.98),cz+b*u*math.sin(v)*(1-.10*u*math.sin(v)*0)) for v in t] for u in q]); grid(B,m,P if s<0 else P[:,::-1],True)
    cz=z+1.55
    B.push(0,0,0); t=np.linspace(0,TAU,49)
    grid(B,LS,np.array([[(1.12*math.cos(a),y,cz+1.42*math.sin(a)) for y in(.34,-.34)] for a in t]),True)
    for s in(-1,1):
        oval(LS,0,s*.34,cz,1.12,1.42,.03,s); oval(LS,0,s*.36,cz,.86,1.14,.24,s)
        B.tube(LS,[(.93*math.cos(a),s*.42,cz+1.22*math.sin(a)) for a in t[:-1]],.075,8,closed=True); B.tube(LS,[(1.12*math.cos(a),s*.33,cz+1.42*math.sin(a)) for a in t[:-1]],.1,8,closed=True)
        for a,b in(((0,1.12),(0,-1.12)),((-.84,0),(.84,0))): u=np.linspace(-1,1,13); B.tube(LS,[((a[0]+b[0])/2+(b[0]-a[0])/2*q,s*(.36+.245*math.sqrt(max(0,1-q*q*.98))),cz+(a[1]+b[1])/2+(b[1]-a[1])/2*q) for q in u],.022,5)
        for q in((-.4,.5),(.4,-.5)): B.box(LS,q[0]-.15,s*.5-.1,cz+q[1]-.2,.3,.2,.3,r=.03); [B.box(LS,q[0]-.17+k*.12,s*.5-.1,cz+q[1]+.08,.09,.2,.14,r=.015) for k in range(3)]     # castles
        for q in((.4,.45),(-.4,-.45)): scan(B,LS,'lion',q[0],s*.55,cz+q[1]-.25,.5,0 if s<0 else 180)                                                                                          # lions
        oval(LS,0,s*.6,cz,.2,.27,.07,s,18,5)
        for q in(-1,1):            # scrolls of the frame
            for(a0,r0,x0,z0)in((0,.36,1.2,1.05),(math.pi,.42,1.18,-1.05)): u=np.linspace(0,1,24); a=a0+q*0+u*TAU*1.5; rr=r0*(1-u)**.8+.05; B.tube(LS,np.stack([q*(x0+rr*np.cos(a)-.05),np.full(24,s*.3),cz+z0+rr*np.sin(a)],1),.09*(1-.4*u),7)
        garland(B,-.85,.85,s*.42,cz-1.2,.38,13,.12,3)
    zc=cz+1.42; B.lathe(LS,0,0,zc,[(.0,0),(.62,0),(.66,.05),(.66,.24),(.6,.29),(.6,.3)],24); B.disc(LS,0,0,zc+.3,.6,24)          # crown
    for k in range(8):
        a=k*TAU/8; B.sphere(LS,.68*math.cos(a),.68*math.sin(a),zc+.14,.06,7); B.lathe(LS,.66*math.cos(a),.66*math.sin(a),zc+.26,[(.05,0),(.13,.12),(.06,.2),(.11,.28),(0,.4)],8)
        u=np.linspace(0,1,12); B.tube(LS,np.stack([.66*np.cos(u*math.pi/2)**.8*math.cos(a),.66*np.cos(u*math.pi/2)**.8*math.sin(a),zc+.45+.62*np.sin(u*math.pi/2)-.1*np.sin(u*math.pi)*0],1),.055,6)
    B.sphere(LS,0,0,zc+1.17,.15,12); B.box(LS,-.03,-.03,zc+1.28,.06,.06,.34); B.box(LS,-.11,-.03,zc+1.42,.22,.06,.06); B.pop()
def gate(B):
    # steps and plinths
    B.poly('granite2',rect(-20.4,-5.6,20.4,5.6),-.3,.3)
    body(B)
    edges=[-X]+[e for cx,w,h,a in OPS for e in(cx-w/2,cx+w/2)]+[X]
    for i in range(0,len(edges),2):
        a,b=edges[i],edges[i+1]; P=rect(a,-D,b,D); mould(B,GR,P,[(.16,0),(.16,1.02),(.1,1.1),(.1,1.16),(.03,1.24)],top=False)
        if 0<i<len(edges)-2 : mould(B,LS,P,[(.02,SP-.42),(.05,SP-.36),(.05,SP-.24),(.12,SP-.14),(.17,SP-.1),(.17,SP),(0,SP+.03)])
    # columns and pilasters with their pedestals
    east=[(-X,-16.95)]+[(p-1.42,p+1.42) for p in PIERS]+[(16.95,X)]
    for a,b in east:
        P=rect(max(a,-X-.02)+(.0),-D-1.05,min(b,X+.02),-D+.3); mould(B,GR,P,[(.1,0),(.1,.2),(.04,.27),(0,.3),(0,1.12),(.05,1.18),(.1,1.24),(.1,1.36)])
    for x in[-17.68]+[p+q for p in PIERS for q in(-.72,.72)]+[17.68]: column(B,x,-1)
    for p in PIERS[1:3]:
        mould(B,GR,rect(p-1.42,D-.3,p+1.42,D+1.05),[(.1,0),(.1,.2),(.04,.27),(0,.3),(0,1.12),(.05,1.18),(.1,1.24),(.1,1.36)])
        for q in(-.72,.72): column(B,p+q,1)
    for x in[-17.72,17.72]+[p+q for p in(PIERS[0],PIERS[3]) for q in(-.76,.76)]:
        mould(B,GR,rect(x-.6,D-.3,x+.6,D+.34),[(.1,0),(.1,.2),(.03,.28),(0,.3),(0,1.12),(.05,1.18),(.1,1.24),(.1,1.36)]); pilaster(B,x,1)
    for sg in(-1,1):       # ends: two flat pilasters
        for y in(-1.75,1.75): x0,x1=sorted((sg*(X-.1),sg*(X+.2))); mould(B,LS,rect(x0,y-.5,x1,y+.5),[(.12,1.24),(.12,1.6),(.05,1.68),(.09,1.76),(0,1.88),(0,9.05),(.05,9.09),(.05,9.15),(0,9.18),(0,9.35),(.08,9.5),(.13,9.55),(.13,9.75)])
        x0,x1=sorted((sg*(X-.1),sg*(X+.1))); mould(B,LS,rect(x0,-.95,x1,.95),[(0,3.2),(.06,3.26),(.06,3.4),(0,3.44),(0,7.2),(.06,7.26),(.06,7.4),(0,7.46)],True,True)
    # archivolts, keystones with lion heads, spandrels
    prof=[(0,-.05),(0,.09),(.17,.09),(.17,.14),(.36,.14),(.42,.2),(.42,.25),(.52,.25),(.52,-.05)]
    for s in(-1,1):
        for cx,w,h,ar in OPS:
            y=s*D
            if ar:
                a=np.linspace(math.pi,0,37); P=np.array([[(cx+(w/2+d)*math.cos(t),y+s*o,h+(w/2+d)*math.sin(t)) for d,o in prof] for t in a])
                for j in range(len(prof)-1): Q=P[:,j:j+2]; grid(B,LS,Q if s<0 else Q[:,::-1])
                zt=h+w/2; V=[]
                for o in(-.1,.36): V+=[(cx-.3,y+s*o,zt-.02),(cx+.3,y+s*o,zt-.02),(cx+.46,y+s*o,ZW),(cx-.46,y+s*o,ZW)]
                F=[[0,1,2,3],[5,4,7,6],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]]; F=F if s>0 else [f[::-1] for f in F]; B.add(LS,V,F); scan(B,LS,'lion',cx,y+s*.52,zt+.0,1.05,0 if s<0 else 180)
                for q in(-1,1): garland(B,*(sorted((cx+q*.75,cx+q*2.35))),y+s*.06,ZW-.38,.12,9,.085,5)
            else:
                P=[(-w/2-.42,h),(-w/2-.42,h),(w/2+.42,h)]; x0=cx-w/2; y0,y1=sorted((y-s*.1,y+s*.2))
                for q0,q1 in((x0-.38,x0),(x0+w,x0+w+.38)): B.box(LS,q0,y0,1.24,q1-q0,y1-y0,h-1.24+.4,r=.02)
                B.box(LS,x0,y0,h,w,y1-y0,.4,r=.02); y0,y1=sorted((y-s*.1,y+s*.1)); mould(B,LS,rect(x0-.38,y0,x0+w+.38,y1),[(.1,h+.4),(.14,h+.46),(.14,h+.62),(.26,h+.7),(.32,h+.74),(.32,h+.82),(0,h+.9)],True,True)
                y0,y1=sorted((y-s*.1,y+s*.07)); z0=h+1.35; B.box(LS,cx-1.55,y0,z0,3.1,y1-y0,2.5); f=.17
                for bx in((cx-1.7,z0-.15,3.4,f),(cx-1.7,z0+2.5-.02,3.4,f),(cx-1.7,z0,f,2.5),(cx+1.7-f,z0,f,2.5)): B.box(LS,bx[0],min(y,y+s*.16),bx[1],bx[2],.16,bx[3],r=.03)
                for q in(-1,1):             # crossed horns of plenty
                    t=np.linspace(0,1,18); c=np.stack([cx+q*(-1.05+1.75*t),np.full(18,y+s*(.13+.05*(q>0))),z0+.45+.55*np.sin(t*2.6-.7)+.62*t],1); B.tube(LS,c,.03+.17*t**1.3,9); e=c[-1]
                    for k in range(9): a=k*2.4; rr=.045*k**.75; B.sphere(LS,e[0]+rr*math.cos(a)+q*.05,e[1]+s*.03,e[2]+.1+rr*math.sin(a),.095,8)
                garland(B,cx-1.2,cx+1.2,y+s*.14,z0+2.2,.32,15,.1,9)
    # entablature: architrave, frieze, dentils and cornice break forward over the columns
    O=outline([(a,b,.96) for a,b in east],[(-X,-17.1,.26),(PIERS[0]-1.35,PIERS[0]+1.35,.26)]+[(p-1.42,p+1.42,.96) for p in PIERS[1:3]]+[(PIERS[3]-1.35,PIERS[3]+1.35,.26),(17.1,X,.26)])
    mould(B,LS,O,[(0,9.75),(0,9.93),(.05,9.95),(.05,10.17),(.1,10.2),(.15,10.27),(.15,10.32),(0,10.34)],False,True); mould(B,GR,O,[(0,10.34),(0,10.9)],False)
    mould(B,LS,O,[(0,10.9),(.05,10.94),(.1,11.0),(.1,11.22),(.14,11.25),(.24,11.34),(.55,11.36),(.55,11.5),(.6,11.52),(.66,11.62),(.76,11.7),(.76,11.76),(0,11.86)])
    P=off(O,.1); n=len(P)
    for i in range(n):
        a,b=P[i],P[(i+1)%n]; L=np.linalg.norm(b-a); m=int(L/.27)
        if m<1: continue
        u=(b-a)/L; r=math.degrees(math.atan2(u[1],u[0]))
        for k in range(m): q=a+u*(L*(k+.5)/m); B.push(q[0],q[1],11.03,r); B.box(LS,-.075,-.1,0,.15,.14,.17); B.pop()
    # roof of the body and the attic over the three arches
    T=11.8; mould(B,GR,rect(-X+.2,-D+.1,X-.2,D-.1),[(.12,T),(.12,T+.5),(.18,T+.54),(.18,T+.66),(0,T+.72)])
    A=rect(-6.1,-2.75,6.1,2.75); mould(B,GR,A,[(.3,T+.3),(.3,T+.85),(.18,T+.95),(.08,T+1.05),(0,T+1.1),(0,T+3.9)],False)
    for sg in(-1,1):       # sloping shoulders beside the attic
        t=np.linspace(0,1,17); xx=6.05+2.7*t; zz=T+.7+2.3*(1-t)**2.2+.25*np.sin(t*math.pi)**2; top=np.stack([sg*xx,0*t,zz],1); lo=np.stack([sg*xx,0*t,0*t+T+.6],1)
        for y,q in((-1.9,-1),(1.9,1)): G=np.stack([lo+[0,y,0],top+[0,y,0]],1); grid(B,GR,G if q*sg<0 else G[::-1])
        G=np.stack([top+[0,-1.9,0],top+[0,1.9,0]],1); grid(B,LS,G if sg>0 else G[::-1],True); B.tube(LS,[(sg*8.6+.0,-1.98,T+1.02),(sg*8.6,1.98,T+1.02)],.36,18)
        for y in(-1.98,1.98): u=np.linspace(0,1,24); a=math.pi/2+sg*u*TAU*1.4; rr=.33*(1-u)+.04; B.tube(LS,np.stack([sg*8.6+rr*np.cos(a),np.full(24,y),T+1.02+rr*np.sin(a)],1),.035,5)
    Z=T+3.9; AO=[]
    for s in(-1,1):
        for x in(-5.6,5.6): y0,y1=sorted((s*2.6,s*2.95)); mould(B,LS,rect(x-.42,y0,x+.42,y1),[(.07,T+1.1),(.07,T+1.3),(0,T+1.36),(0,Z-.3),(.06,Z-.22),(.06,Z)])
        y=s*2.75; y0,y1=sorted((y-s*.1,y+s*.05)); B.box(LS,-4.75,y0,T+1.32,9.5,y1-y0,2.3)
        for bx in((-4.95,T+1.15,9.9,.2),(-4.95,T+3.6,9.9,.2),(-4.95,T+1.35,.2,2.25),(4.75,T+1.35,.2,2.25)): B.box(LS,bx[0],min(y,y+s*.17),bx[1],bx[2],.17,bx[3],r=.035)
        yq=y+s*.056; q=-s; B.quad('inscr',(-4.7*q,yq,T+1.38),(4.7*q,yq,T+1.38),(4.7*q,yq,T+3.57),(-4.7*q,yq,T+3.57))
    mould(B,LS,A,[(.0,Z),(.05,Z+.05),(.1,Z+.12),(.1,Z+.26),(.22,Z+.34),(.5,Z+.36),(.5,Z+.48),(.6,Z+.58),(.68,Z+.62),(.68,Z+.68)],True,False)
    q=off(A,.1)
    for y,r in((-2.85,0),(2.85,180)):
        for x in np.arange(-6.05,6.1,.27): B.push(x,y,Z+.12,r); B.box(LS,-.075,-.1,0,.15,.14,.14); B.pop()
    # pediment
    z0=Z+.68; w=6.78; hp=1.95; ang=math.atan2(hp,w); yo=3.43
    B.add(GR,[(-w+.3,-2.8,z0),(w-.3,-2.8,z0),(0,-2.8,z0+hp-.05),(-w+.3,2.8,z0),(w-.3,2.8,z0),(0,2.8,z0+hp-.05)],[[0,1,2],[4,3,5]])
    pf=[(yo,0),(yo,.12),(yo-.1,.2),(yo-.18,.3),(0,.34)]
    for sg in(-1,1):
        n=(-sg*math.sin(ang)*-1,math.cos(ang)); L=math.hypot(w,hp)
        a=np.array([sg*w,z0]); b=np.array([0,z0+hp]); full=[(-yo,0),(-yo,.12),(-yo+.1,.2),(-yo+.18,.32),(yo-.18,.32),(yo-.1,.2),(yo,.12),(yo,0)]
        P=np.array([[(e[0],o,e[1]+d/math.cos(ang)) for o,d in full+[full[0]]] for e in np.linspace(a,b,14)]); grid(B,LS,P if sg<0 else P[::-1])
        V=[(a[0],o,a[1]+d/math.cos(ang)) for o,d in full]; f=[[0,k,k+1] for k in range(1,len(full)-1)]; B.add(LS,V,f if sg<0 else [g[::-1] for g in f])
    for s in(-1,1): garland(B,-2.4,2.4,s*2.86,z0+1.0,.3,19,.13,11); scan(B,LS,'lion',0,s*2.95,z0+.5,.85,0 if s<0 else 180)
    # crowning group: arms between two winged figures, standing on a stepped block
    zt=z0+hp-.35; mould(B,LS,rect(-3.3,-1.25,3.3,1.25),[(.1,zt-.9),(.1,zt+.55),(.18,zt+.62),(.18,zt+.75),(0,zt+.8)]); zt+=.8; arms(B,zt)
    for sg in(-1,1): scan(B,LS,'robe',sg*2.25,-.05,zt,2.75,-14*sg,sg*.92); feathers(B,sg*2.25,.3,zt+1.95,sg,1.75); B.lathe(LS,sg*2.35,0,zt-.02,[(.75,0),(.72,.12),(.5,.2),(0,.22)],14)
    # trophies on the wings, one over every outer column group
    for i,x in enumerate((-17.0,-12.28,12.28,17.0)): mould(B,LS,rect(x-.95,-1.0,x+.95,1.0),[(.12,T+.6),(.12,T+.85),(.04,T+.93),(0,T+.98),(0,T+1.5),(.08,T+1.58),(.08,T+1.7)]); trophy(B,x,0,T+1.7,.88,i)
def refine(V,N,uv,F,L):
    """split every edge longer than L; the rule only looks at the edge, so neighbours stay watertight"""
    for _ in range(8):
        E=np.stack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1); ln=np.linalg.norm(V[E[...,0]]-V[E[...,1]],axis=2); sp=ln>L
        if not sp.any(): break
        e=np.sort(E[sp],axis=1); u,inv=np.unique(e,axis=0,return_inverse=True); mid=np.full(sp.shape,-1); mid[sp]=inv.ravel()+len(V); mV=V[u].mean(1); mN=N[u].sum(1); V=np.r_[V,mV]; N=np.r_[N,mN/(np.linalg.norm(mN,axis=1,keepdims=True)+1e-9)]; uv=np.r_[uv,uv[u].mean(1)]
        k=sp.sum(1); out=[F[k==0]]
        f=F[k==3]; m=mid[k==3]; out+=[np.c_[f[:,0],m[:,0],m[:,2]],np.c_[m[:,0],f[:,1],m[:,1]],np.c_[m[:,2],m[:,1],f[:,2]],m]
        for i in range(3):
            q=(k==1)&sp[:,i]; f=np.roll(F[q],-i,1); m=mid[q][:,i]; out+=[np.c_[f[:,0],m,f[:,2]],np.c_[m,f[:,1],f[:,2]]]
            q=(k==2)&~sp[:,i]; f=np.roll(F[q],-i,1); mm=np.roll(mid[q],-i,1); a,b=mm[:,1],mm[:,2]; out+=[np.c_[a,f[:,2],b],np.c_[f[:,0],f[:,1],a],np.c_[f[:,0],a,b]]
        F=np.concatenate(out)
    return V,N,uv,F
def _light(q):
    T,V,N,H=_J; from mathutils import Vector; O=np.ones((len(q),3))
    for i,j in enumerate(q):
        n=N[j]; t=np.cross(n,[0,0,1.] if abs(n[2])<.9 else [1.,0,0]); t/=np.linalg.norm(t)+1e-9; b=np.cross(n,t); p=Vector(V[j]+n*.02); a=0.
        for r in (H@np.stack([t,b,n])).tolist():
            h=T.ray_cast(p,r); a+=1 if h[0] is None else .5 if h[0][2]<-.25 else .22*min(1.,h[3]/6)      # open sky, the plaza, or stone that glows a little itself
        O[i,0]=a/len(H); O[i,1]=1. if T.ray_cast(p,Vector((n[0]*.35,n[1]*.35,1)))[0] is None else 0.
    return O
def shade(B,L=.62,rays=64):
    global _J
    from mathutils.bvhtree import BVHTree; import multiprocessing as mp
    M={m:refine(*(v[i] for i in(0,1,2,4)),L if m==GR else 1.3 if m==LS else 9.) for (m,_),v in B.merged().items()}; Vs=[];Fs=[];o=0
    for V,N,uv,F in M.values(): Vs.append(V);Fs.append(F+o);o+=len(V)
    Vs.append(np.array([(-90,-90,-.3),(90,-90,-.3),(90,90,-.3),(-90,90,-.3)],float));Fs.append(np.array([[0,1,2],[0,2,3]])+o); T=BVHTree.FromPolygons(np.concatenate(Vs).tolist(),np.concatenate(Fs).tolist())
    k=np.arange(rays)+.5; ph=k*2.399963; H=np.stack([np.cos(ph)*np.sqrt(k/rays),np.sin(ph)*np.sqrt(k/rays),np.sqrt(1-k/rays)],1); B.p={}
    for m,(V,N,uv,F) in M.items():
        q=np.round(np.c_[V*500,N*20]).astype(int); u,fi,inv=np.unique(q,axis=0,return_index=True,return_inverse=True); _J=(T,V,N,H)
        with mp.get_context('fork').Pool(4) as pool: C=np.concatenate(pool.map(_light,np.array_split(fi,max(1,len(fi)//800))))
        C=C[inv.ravel()]
        if m not in(GR,LS): C[:]=1
        # points buried in a neighbouring block would drag their darkness up the visible face: take the light of the neighbours instead
        E=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]; E=np.r_[E,E[:,::-1]]
        for _ in range(3):
            d=C[:,0]<.05; g=~d[E[:,1]]; s=np.zeros((len(C),4)); np.add.at(s,E[g,0],np.c_[C[E[g,1]],np.ones(g.sum())]); q=d&(s[:,3]>0); C[q]=s[q,:3]/s[q,3:]*.8
        B.add(m,V,F,N,uv,C); print(m,len(F),'tris',len(fi),'points',C[:,0].mean().round(2),flush=True)
def save(B,p): np.savez_compressed(p,**{f'{m}.{k}':v[i].astype('f4' if k!='F' else 'i4') for (m,_),v in B.merged().items() for k,i in zip('VNUCF',range(5))})
if __name__=='__main__':
    import sys
    if sys.argv[1]=='shade': B=Bucket(); gate(B); shade(B); save(B,sys.argv[2]); sys.exit()   # gate.py shade <out.npz>
    from prev import BASE,shot; BASE.update(gategr=('#b7ada0',.9,0),gatels=('#e3dccb',.9,0),granite2=('#a59c90',.9,0),inscr=('#d9d0bd',.9,0))
    B=Bucket(); gate(B); mg=B.merged(); print({k[0]:len(v[4]) for k,v in mg.items()})
    for i in map(int,sys.argv[2:]):
        c,t,l=[((-20,-30,3),(0,0,8.5),24),((30,14,4),(2,0,8),24),((6,-13,3),(1,0,9),26),((27,-6,14),(10,0,12),30),((0,-32,24),(0,0,15.5),50),((1,-1.5,1.2),(-3,3.5,9),18)][i]; shot(B,f'{sys.argv[1]}/g{i}.png',c,t,(960,600),16,l)
