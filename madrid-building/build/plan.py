"""Architecture kit: walls with openings, lightmapped floors/ceilings, facade, plus every storey of the building."""
from furn import *
import furn
W_,D_=30.,22.; R_=9.
class L(B):
    """one storey. layer() switches between base / ceil / shell."""
    def __init__(s,h): super().__init__(); s.h=h; s.layer='base'; s.rooms=[]; s.doors=[]; s.np=0
    def add(s,mat,*a,**k): super().add(mat+'@'+s.layer,*a,**k)
    # lightmapped rectangle: origin o, axes u,v (metres). holes in (u0,u1,v0,v1)
    def lmrect(s,mat,o,u,v,su,sv,holes=(),col='#ffffff',uv0=(0,0)):
        cu=sorted({0,su,*[min(max(q,0),su) for h in holes for q in h[:2]]}); cv=sorted({0,sv,*[min(max(q,0),sv) for h in holes for q in h[2:]]}); o,u,v=map(np.array,(o,u,v)); V=[];F=[];uv=[];lm=[]
        for a,b_ in zip(cu,cu[1:]):
            for c,d in zip(cv,cv[1:]):
                m=((a+b_)/2,(c+d)/2)
                if any(h[0]<m[0]<h[1] and h[2]<m[1]<h[3] for h in holes): continue
                k=len(V); 
                for p,q in((a,c),(b_,c),(b_,d),(a,d)): V.append(o+u*p+v*q); uv.append((p+uv0[0],q+uv0[1])); lm.append((p,q))
                F.append((k,k+1,k+2,k+3))
        if not F: return
        s._chart(mat,np.array(V,float),np.array(F),np.cross(u,v),np.array(uv,float),np.array(lm,float),su,sv,col)
    def lmpoly(s,mat,pts,z,up=1,col='#ffffff',holes=()):
        T=triangulate(pts,holes); P=np.concatenate([np.array(q,float) for q in (pts,*holes)]); lo=P.min(0); sz=P.max(0)-lo; F=T if up>0 else T[:,::-1]; lm=P-lo
        s._chart(mat,np.c_[P,np.full(len(P),z)],F,np.array([0,0,up]),P.copy(),lm,sz[0],sz[1],col)
    def _chart(s,mat,V,F,N,uv,lm,su,sv,col):
        i=len(s.charts); s.charts.append((su,sv)); s.add(mat,V,F,np.tile(np.asarray(N,float),(len(V),1)),uv,col,1.,np.c_[lm,np.full(len(lm),i)])
    def slabrect(s,mat,x0,y0,x1,y1,z,up=1,col='#ffffff'): s.lmpoly(mat,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z,up,col)
    def wall(s,x0,y0,x1,y1,ops=(),mats=('wall','wall'),t=.14,h=None,z=0,ends=True,frame='wood'):
        """ops: (centre along wall, width, sill, head, type) type: door|open|win|slide"""
        h=h or s.h; P=np.array([x0,y0,0.]);Q=np.array([x1,y1,0.]); L_=np.linalg.norm(Q-P); u=(Q-P)/L_; n=np.array([u[1],-u[0],0]); up=np.array([0,0,1.])
        H=[(c-w/2,c+w/2,a,b) for c,w,a,b,*_ in ops]
        s.lmrect(mats[0],P+n*t/2+up*z,u,up,L_,h,H); s.lmrect(mats[1],Q-n*t/2+up*z,-u,up,L_,h,[(L_-b,L_-a,c,d) for a,b,c,d in H])
        ang=math.degrees(math.atan2(u[1],u[0])); s.P(x0,y0,z,ang)
        s.box('wallcap',0,-t/2,h-.001,L_,t,.002)
        if ends: s.box(mats[0],-.001,-t/2,0,.002,t,h); s.box(mats[0],L_-.001,-t/2,0,.002,t,h)
        for c,w,a,b,*ty in ops:
            ty=ty[0] if ty else 'open'; x=c-w/2
            if ty!='ew' and a<.05: s.doors.append([round(float(v),2) for v in (x0+u[0]*c,y0+u[1]*c,u[0],u[1],w)])   # centre, wall direction, width: kept free for walking
            f=frame if ty!='open' else mats[0]; e=.03 if ty!='open' else .004; j=t/2+(.012 if ty!='open' else 0)
            s.box(f,x,-j,a,e,2*j,b-a); s.box(f,x+w-e,-j,a,e,2*j,b-a); 
            if b<h-.01: s.box(f,x,-j,b-e,w,2*j,e)
            if a>.01: s.box('counter',x,-j-.04,a-.0,w,2*j+.08,.025)
            if ty=='door':
                s.P(x+e,-t/2,0,-82); s.box('cab',0,0,.01,w-2*e,.04,b-.04,r=.004); s.rod(BRASS,(w-.14,-.05,1.02),(w-.26,-.05,1.02),.009); s.rod(BRASS,(w-.14,0,1.02),(w-.14,-.05,1.02),.008); s.rod(BRASS,(w-.14,.09,1.02),(w-.26,.09,1.02),.009); s.pop()
            if ty=='ddoor':
                for sx,r in((x+e,-88),(x+w-e,-92)): s.P(sx,-t/2,0,r); s.box('wood',0,0 if r==-88 else -.045,.01,w/2-e,.045,b-.04,r=.004); s.rod(BRASS,(w/2-.14,-.06,.8),(w/2-.14,-.06,1.4),.012); s.pop()
            if ty=='slide':
                n_=max(2,round(w/1.1)); 
                for i in range(n_+1): s.box(BLK,x+(w-.03)*i/n_,-.02,0,.03,.04,b)
                pane(s,x,-.005,w,b-.02); s.box(BLK,x,-.02,b*.72,w,.04,.02)
        s.pop()
    def extwall(s,x0,y0,x1,y1,wins,mats=('wall','stone'),t=.35):
        """exterior wall, inside on the right-hand side (mats[0]); windows with bronze frame and glass"""
        s.wall(x0,y0,x1,y1,[(c,w,a,b,'ew') for c,w,a,b in wins],mats,t,ends=False,frame='bronze')
        L_=math.hypot(x1-x0,y1-y0); s.P(x0,y0,0,math.degrees(math.atan2(y1-y0,x1-x0)))
        s.box(mats[1],0,-t/2,s.h-.002,L_,t,{4.4:.24,3.4:.24}.get(s.h,.14))   # close the wall up to the slab above
        for c,w,a,b in wins:
            n=max(1,round(w/1.2))
            for i in range(1,n): s.box('bronze',c-w/2+w*i/n-.02,.02,a,.04,.07,b-a)
            s.box('bronze',c-w/2,.02,a+.03,w,.07,.05); s.box('bronze',c-w/2,.02,b-.08,w,.07,.05)
            for i in range(n): x=c-w/2+w*i/n; s.add('glass',[(x,.055,a+.05),(x+w/n,.055,a+.05),(x+w/n,.055,b-.05),(x,.055,b-.05)],[[3,2,1,0]])
            s.box('stone',c-w/2-.12,.17,a-.1,w+.24,.12,.1); s.box('stone',c-w/2-.12,.17,b,w+.24,.06,.16); s.box('stone',c-w/2-.12,.17,a,.12,.06,b-a); s.box('stone',c+w/2,.17,a,.12,.06,b-a)
        s.pop()
    def room(s,id,name,rect,cam=None,look=None,tag=''): s.rooms.append(dict(id=id,name=name,rect=[round(v,2) for v in rect],cam=cam,look=look,area=round((rect[2]-rect[0])*(rect[3]-rect[1]),1),tag=tag))
    def skirting(s): pass
def outline(i=0.,n=22,r=None):
    """building footprint inset by i on S/W, ccw starting at SW arc start"""
    r=r or R_-i; return arc(9,9,r,180,270,n)
def fp(i=0,e=0,n=22): return [(p[0],p[1]) for p in outline(i,n)]+[(W_-e,i),(W_-e,D_-e),(i,D_-e)]
def rclip(x0,y0,x1,y1,i=1.4):
    """rect whose SW corner is rounded by the facade arc"""
    if x0>i+.01 or y0>i+.01: return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    return arc(9,9,9-i,180,270,16)+[(x1,y0),(x1,y1),(x0,y1)]
def path_sw(i,x1=W_,y1=D_,n=24): 
    """polyline along W -> arc -> S (inside on the left, outside right)"""
    return np.array([(i,y1)]+arc(9,9,9-i,180,270,n)+[(x1,i)])
def along(P,step):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(1,round(d[-1]/step)); t=np.linspace(0,d[-1],n+1); return np.c_[np.interp(t,d,P[:,0]),np.interp(t,d,P[:,1])],t
def seg(s,mat,a,b,z,h,t,off=0,**k):
    a=np.array(a);b=np.array(b);L_=np.linalg.norm(b-a); s.P(a[0],a[1],z,math.degrees(math.atan2(*(b-a)[::-1]))); s.box(mat,0,off-t/2,0,L_,t,h,**k); s.pop()
def glazing(s,i,x1,y1,h,mull=1.27,z=0,frame='bronze',doors=True):
    """floor-to-ceiling curtain wall along W/arc/S"""
    P=[np.array([(i,y1),(i,9)]),np.array(arc(9,9,9-i,180,270,40)),np.array([(9,i),(x1,i)])]
    for q in P:
        pts,_=along(q,mull)
        for a,b in zip(pts,pts[1:]):
            d=(b-a)/np.linalg.norm(b-a); n=np.array([d[1],-d[0]]); s.add('glass',[(*a,z+.06),(*b,z+.06),(*b,z+h-.06),(*a,z+h-.06)],[[0,1,2,3]],None,[(0,0),(1,0),(1,1),(0,1)])
            seg(s,frame,a,b,z,.06,.08); seg(s,frame,a,b,z+h-.06,.06,.08)
        for k,p in enumerate(pts):
            q2=pts[min(k+1,len(pts)-1)]; q1=pts[max(k-1,0)]; d=q2-q1; s.P(p[0],p[1],z,math.degrees(math.atan2(d[1],d[0]))); s.box(frame,-.025,-.06,0,.05,.14,h); s.pop()
def railing(s,P,z,h=1.05,step=1.5):
    """glass balustrade + bronze pickets inspired by Madrid's iron balconies"""
    pts,_=along(P,step)
    for a,b in zip(pts,pts[1:]): seg(s,'bronze',a,b,z+h-.045,.045,.06); seg(s,'bronze',a,b,z+.08,.025,.03)
    fine,_=along(P,.115)
    for k,p in enumerate(fine):
        s.box('bronze',p[0]-.007,p[1]-.007,z+.08,.014,.014,h-.12)
    for p in pts: s.box('bronze',p[0]-.02,p[1]-.02,z,.04,.04,h)
def shell(s,H,i=1.4,flo=True,rail=True,fins=True,awn=False,floorh=None):
    """slab band, cornice, terrace deck, piers for one storey of height H"""
    s.layer='shell'; o=fp(0); P=path_sw(0.0); 
    # slab: fascia band in limestone with bronze shadow gap
    fas=np.array([(0,D_)]+outline(0,28)+[(W_,0)]); s.ribbon('stone',fas,-.38,.40,nz=1); 
    f2=np.array([(-.10,D_)]+outline(-.10,28)+[(W_+.05,-.10)]); s.ribbon('stone',f2,-.13,.13)
    for a,z,hh in((.0,-.38,.25),(.05,-.13,.15)): s.box('stone',0,D_-.2,z,W_+a,.2+a,hh); s.box('stone',W_-.2,0,z,.2+a,D_-.2,hh)
    s.ribbon('stone',np.array([(W_+.05,-.10),(W_+.05,0)]),-.13,.13); s.ribbon('bronze',np.array(outline(.03,28)+[(W_,.03)]),-.42,.04)
    # deck and soffit strips
    def strip(m,a,b,z,up):
        A,_=along(np.array(a),.9); n=len(A); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.array(b),axis=0),axis=1))]; t=np.linspace(0,d[-1],n); Bx=np.c_[np.interp(t,d,np.array(b)[:,0]),np.interp(t,d,np.array(b)[:,1])]
        V=np.r_[np.c_[A,np.full(n,z)],np.c_[(A+Bx)/2,np.full(n,z)],np.c_[Bx,np.full(n,z)]]; F=[(r*n+k,r*n+k+1,(r+1)*n+k+1,(r+1)*n+k) for r in(0,1) for k in range(n-1)]; F=np.array(F); s.add(m,V,F if up>0 else F[:,::-1],np.tile([0,0,float(up)],(len(V),1)))
    for m,z,up,inn in(('deck',.02,1,i),('soffit',-.38,-1,i)):
        for a,b in(([(0-.1,D_),(0-.1,9)],[(inn,D_),(inn,9)]),(arc(9,9,9.1,180,270,30),arc(9,9,9-inn,180,270,30)),([(9,-.1),(W_,-.1)],[(9,inn),(W_,inn)])): strip(m,a,b,z,up)
    if rail: railing(s,path_sw(.10),.02)
    if fins:  # limestone piers on the slab edge every bay
        for y in(11.2,14.8,18.4,21.72): s.box('stone',-.04,y-.24,.02,.46,.48,H-.42,r=.015)
        for x in(11.4,15.1,18.8,22.5,26.2,29.72): s.box('stone',x-.24,-.04,.02,.48,.46,H-.42,r=.015)
    s.layer='base'
def awning(s,x0,x1,z,out=1.1,c='#e9dfc9'):
    s.layer='shell'; n=int((x1-x0)/.2); V=np.array([[(x0+(x1-x0)*i/n,.42-.0-out*k,z-.42*k) for k in(0,.5,1)]+[(x0+(x1-x0)*i/n,.42-out,z-.6)] for i in range(n+1)]); s.sheet('awn',V,two=True); s.layer='base'
def core(s,h,entrance=True,ap=True):
    """stairs + two lifts, x 12.5-18.5, y 14.5-21.65"""
    s.wall(12.5,14.5,18.5,14.5,[(3.,1.5,0,2.4,'ddoor')] if ap else [(3,3.4,0,2.8,'open')],('wall','stone2')); s.wall(12.59,21.65,12.59,14.5,(),('wall','stone2'),t=.32); s.wall(18.41,14.5,18.41,21.65,(),('wall','stone2'),t=.32)   # thick enough for the steel inside: outer faces stay at 12.43 / 18.57
    s.slabrect('travertine',12.5,14.5,18.5,21.65,.006); 
    n=9; r=h/ (2*n) if False else .18
    for k in range(n): s.box('travertine',12.62,16.2+k*.29,0,1.15,.30,.17*(k+1))
    s.box('travertine',12.62,16.2+n*.29,0,2.4,1.1,.17*n+.0)
    for k in range(n): s.box('travertine',13.87,16.2+(n-1-k)*.29,.17*(n+k),1.15,.3,.17)
    s.tube('brass',[(13.82,16.2,.95),(13.82,18.81,.95+1.53),(13.82,18.9,2.5),(13.82,16.2,.95+3.0)],.018); s.sheet('brassmesh',np.array([[(13.82,16.2+2.6*t,.1+1.5*t),(13.82,16.2+2.6*t,.95+1.5*t)] for t in(0,.5,1)]),two=True)
    s.box('stone2',15.3,17.3,0,3.1,.12,h); 
    for x in(15.55,17.05): s.box('brass',x,17.27,0,1.2,.03,2.35); s.box('black',x+.596,17.262,0,.008,.01,2.3); s.box('brass',x-.06,17.25,0,.06,.05,2.41); s.box('brass',x+1.2,17.25,0,.06,.05,2.41); s.box('brass',x-.06,17.25,2.35,1.32,.05,.06)
    s.box('emis',16.86,17.28,1.1,.06,.01,.1); s.box('black',15.3,17.42,h-.05,3.1,4.1,.05); s.light(16.8,16,h-.3,10,.4)
def ceiling(s,rects,h,spots=True):
    s.layer='ceil'
    for r in rects:
        if len(r)==4 and not isinstance(r[0],tuple): x0,y0,x1,y1=r; pts=rclip(*r,i=s.inset)
        else: pts=r; x0,y0,x1,y1=min(p[0] for p in r),min(p[1] for p in r),max(p[0] for p in r),max(p[1] for p in r)
        s.lmpoly('ceiling',pts,h,-1)
        if spots:
            nx=max(1,round((x1-x0)/2.4)); ny=max(1,round((y1-y0)/2.4))
            for a in range(nx):
                for c in range(ny):
                    x,y=x0+(a+.5)*(x1-x0)/nx,y0+(c+.5)*(y1-y0)/ny
                    if x<4 and y<4: continue
                    spot(s,x,y,h,4)
    s.layer='base'
def ceil(s): s.layer='ceil'; return s
def curtains_s(s,xs,y,h,m='curtain'):
    for a,b in xs: s.P(0,y); curtain(s,a,b,.02,h-.02,m); s.pop()
def curtains_w(s,ys,x,h,m='curtain'):
    for a,b in ys: s.P(x,0,0,90); curtain(s,a,b,.02,h-.02,m); s.pop()
class at:
    """with at(s,x,y,r): place a piece"""
    def __init__(s,l,x,y,r=0,z=0): s.l=l; l.P(x,y,z,r)
    def __enter__(s): return s.l
    def __exit__(s,*a): s.l.pop()
def dining(s,x,y,r,n=3,w=2.8,d=1.1,m='fab_c',ends=False,kh=False):
    with at(s,x,y,r):
        dtable(s,w,d)
        for k in range(n):
            X=-w/2+w*(k+.5)/n*1.0
            for sg in(0,180):
                yy=d/2+.12 if sg==0 else -d/2-.12
                with at(s,X,yy,sg): k_sheenchair(s,m) if kh else dchair(s,m)
                with at(s,X,(d/2-.2)*(1 if sg==0 else -1),180-sg if False else (180 if sg==0 else 0),.75): placeset(s)
        with at(s,0,0,0,.75): k_flowers(s)
        candle(s,-.45,0,.75,.16); candle(s,-.6,.06,.75,.1); bowl(s,.6,0,.75,.15)
