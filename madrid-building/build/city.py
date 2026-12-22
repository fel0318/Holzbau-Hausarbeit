"""Madrid around Plaza de la Independencia. World frame: x east, y north, origin = centre of the Puerta de Alcala."""
import sys, os; from prev import *; import cars
OUT=sys.argv[1]; R=np.random.default_rng(11); INST={}; FACES=[]
BX,BY=22.,23.
def inst(k,x,y,z=0,r=0,s=1,c=None): INST.setdefault(k,[]).append([round(float(v),3) for v in(x,y,z,r,s)]+([c] if c else []))
MOD={}
def mod(name):
    b=Bucket(); MOD[name]=b; return b
W=3.1
# ------------------------------------------------------------------ facade modules (x 0..W, y=0 is wall plane, front -Y)
def window(b,w,h,z,st,door=True,shut=False):
    x0=(W-w)/2; d=.22
    # wall with hole
    for a in((0,0,x0,3.4),(x0+w,0,x0,3.4),(x0,0,w,z),(x0,z+h,w,3.4-z-h)):
        if a[3]>.001 and a[2]>.001: b.add('fwall',[(a[0],0,a[1]),(a[0]+a[2],0,a[1]),(a[0]+a[2],0,a[1]+a[3]),(a[0],0,a[1]+a[3])],[[0,1,2,3]])
    b.add('fwall',[(x0,0,z),(x0,d,z),(x0,d,z+h),(x0,0,z+h)],[[0,1,2,3]]); b.add('fwall',[(x0+w,0,z),(x0+w,0,z+h),(x0+w,d,z+h),(x0+w,d,z)],[[0,1,2,3]]); b.add('fwall',[(x0,0,z+h),(x0,d,z+h),(x0+w,d,z+h),(x0+w,0,z+h)],[[0,1,2,3]]); b.add('fstone',[(x0,0,z),(x0+w,0,z),(x0+w,d,z),(x0,d,z)],[[0,1,2,3]])
    b.quad('fglass',(x0,d,z),(x0+w,d,z),(x0+w,d,z+h),(x0,d,z+h)); fc={0:'#e9e4d8',1:'#f2efe8',2:'#3a3d40',3:'#dcd8ce'}[st]; e=.06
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
for st in range(4):
    for v in(0,1):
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
    # ground floor
    for v in(0,1):
        b=mod(f'G{st}{v}'); H=4.8
        if v==0:  # shop
            b.box('fstone',0,-.08,0,.3,.3,H); b.box('fstone',W-.3,-.08,0,.3,.3,H); b.quad('shop',(.3,.18,.45),(W-.3,.18,.45),(W-.3,.18,3.5),(.3,.18,3.5)); b.box('ironb',.3,.05,0,W-.6,.16,.45); b.box('ironb',.3,.02,3.5,W-.6,.2,.55); b.box('fstone',.3,-.02,4.05,W-.6,.2,.75); b.box('ironb',W/2-.03,.12,.45,.06,.08,3.05)
            if st in(0,3): toldo(b,.3,W-.6,3.5,['#e8dfca','#7c1f26','#25392f','#1d2b45'][st],1.25)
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
STY=[('#e2cfa6','#d9b98c','#e8dcc0','#cfa98a','#e6d3b8'),('#a5583f','#b0694a','#9a5441','#b87a58'),('#cfc6b4','#c1b49c','#d8d0c2','#b7a892'),('#eae5da','#dcd6cc','#e8dfcf','#d3cdc4')]
static=Bucket()
def facade_near(p0,p1,fl,st,col):
    p0,p1=np.array(p0),np.array(p1); L=np.linalg.norm(p1-p0); n=max(1,round(L/W)); sc=L/(n*W); d=(p1-p0)/L; r=math.degrees(math.atan2(d[1],d[0])); dv=R.integers(1,max(2,n-1)) if n>2 else 0; pat=R.integers(3)
    for i in range(n):
        q=p0+d*(L*i/n); FACES.append((f'G{st}{1 if i==dv else 0}',q[0],q[1],0,r,sc,col))
        for f in range(fl):
            v=0
            if st==1: v=1 if (i%3==1 and 0<f+1<fl) else 0
            elif st==0: v=0 if f in(0,1) else 1
            elif st==2: v=int(R.random()<.45)
            FACES.append((f'F{st}{v}',q[0],q[1],4.8+3.4*f,r,sc,col))
        FACES.append((f'T{st}',q[0],q[1],4.8+3.4*fl,r,sc,col))
def facade_far(p0,p1,fl,st,col,z0=0):
    p0,p1=np.array(p0),np.array(p1); L=np.linalg.norm(p1-p0); n=max(1,round(L/W)); u=n/4; o=R.integers(4)/4; N=np.array([(p1-p0)[1],-(p1-p0)[0],0])/L; V=[];F=[];U=[]
    # texture rows: total height 4.8+6*3.4+.7 = 25.9
    Ht=25.9; rows=[(0,4.8,0,4.8)]+[(4.8+3.4*f,4.8+3.4*(f+1),4.8+3.4*(f%6),4.8+3.4*(f%6+1)) for f in range(fl)]+[(4.8+3.4*fl,4.8+3.4*fl+.7,25.2,25.9)]
    for a,b_,va,vb in rows:
        k=len(V); V+=[(*p0,a+z0),(*p1,a+z0),(*p1,b_+z0),(*p0,b_+z0)]; U+=[(o,va/Ht),(o+u,va/Ht),(o+u,vb/Ht),(o,vb/Ht)]; F.append((k,k+1,k+2,k+3))
    static.add(f'fac{st}',V,F,np.tile(N,(len(V),1)),np.array(U),col)
def hiproof(x0,y0,x1,y1,z,h=2.6,o=.7,mat='rooftile'):
    x0-=o;y0-=o;x1+=o;y1+=o; w,d=x1-x0,y1-y0; m=min(w,d)/2; h=m*.42 if h is None else h
    if w>=d: a,b_=(x0+m,(y0+y1)/2),(x1-m,(y0+y1)/2)
    else: a,b_=((x0+x1)/2,y0+m),((x0+x1)/2,y1-m)
    c=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    def f(ps):
        P=np.array(ps,float); n=np.cross(P[1]-P[0],P[2]-P[0]); n/=np.linalg.norm(n)+1e-9; e=(P[1]-P[0])/np.linalg.norm(P[1]-P[0]); t=np.cross(n,e); uv=np.c_[(P-P[0])@e,(P-P[0])@t]/3.2; static.add(mat,P,[[0,1,2]] if len(P)==3 else [[0,1,2,3]],np.tile(n,(len(P),1)),uv,'#ffffff' if R.random()<.6 else '#e2d6cc')
    if w>=d: f([(*c[0],z),(*c[1],z),(*b_,z+h),(*a,z+h)]); f([(*c[2],z),(*c[3],z),(*a,z+h),(*b_,z+h)]); f([(*c[1],z),(*c[2],z),(*b_,z+h)]); f([(*c[3],z),(*c[0],z),(*a,z+h)])
    else: f([(*c[0],z),(*c[1],z),(*a,z+h)]); f([(*c[1],z),(*c[2],z),(*b_,z+h),(*a,z+h)]); f([(*c[2],z),(*c[3],z),(*b_,z+h)]); f([(*c[3],z),(*c[0],z),(*a,z+h),(*b_,z+h)])
def rect_build(x0,y0,x1,y1,sides,near,fl=None,st=None,roof=None,extra=True):
    """sides: string of street-facing sides 'SENW'"""
    fl=fl or int(R.integers(4,7)); st=int(R.integers(4)) if st is None else st; col=STY[st][R.integers(len(STY[st]))]; H=4.8+3.4*fl+.7; E=dict(S=((x0,y0),(x1,y0)),E=((x1,y0),(x1,y1)),N=((x1,y1),(x0,y1)),W=((x0,y1),(x0,y0)))
    cl=math.hypot((x0+x1)/2-37,(y0+y1)/2-34)<75
    for s,(a,b_) in E.items():
        if s in sides or cl:
            (facade_near if (near and s in near) or cl else facade_far)(a,b_,fl,st,col)
        else:
            L=math.dist(a,b_); static.add('patio',[(*a,0),(*b_,0),(*b_,H),(*a,H)],[[0,1,2,3]],None,[(0,0),(L/6.2,0),(L/6.2,H/6.8),(0,H/6.8)],col)
    r=roof or ('flat' if st==2 or R.random()<.25 else 'hip')
    if r=='hip': hiproof(x0,y0,x1,y1,H-.05,min(3.2,min(x1-x0,y1-y0)*.22))
    else:
        static.add('roofflat',[(x0,y0,H-.35),(x1,y0,H-.35),(x1,y1,H-.35),(x0,y1,H-.35)],[[0,1,2,3]],None,None,'#c9b8a4' if R.random()<.5 else '#b5796050'[:7]); 
        for q in((x0,y0,x1-x0,.25),(x0,y1-.25,x1-x0,.25),(x0,y0,.25,y1-y0),(x1-.25,y0,.25,y1-y0)): static.box('fstone',q[0],q[1],H-.4,q[2],q[3],.55)
        if extra: cx,cy=(x0+x1)/2,(y0+y1)/2; rx,ry=min(6,(x1-x0)*.3),min(4,(y1-y0)*.28); static.box('fwallc',cx-rx,cy-ry,H-.35,2*rx,2*ry,2.7,col=col); static.box('fstone',cx-rx-.2,cy-ry-.2,H+2.35,2*rx+.4,2*ry+.4,.18)
    if extra:
        for _ in range(R.integers(2,5)):
            cx,cy=R.uniform(x0+1.5,x1-1.5),R.uniform(y0+1.5,y1-1.5); static.box('fwallc',cx-.4,cy-.3,H-.4,.8,.6,3.2 if r=='hip' else 1.8,col='#b98a68'); 
        if R.random()<.6: cx,cy=R.uniform(x0+2,x1-2),R.uniform(y0+2,y1-2); static.box('acbox',cx,cy,H+(.6 if r=='hip' else -.3),1.1,.7,.9)
        if R.random()<.6: cx,cy=R.uniform(x0+2,x1-2),R.uniform(y0+2,y1-2); static.box('ironb',cx,cy,H,.05,.05,5.5); [static.box('ironb',cx-.6,cy,H+3.6+k*.45,1.2,.03,.03) for k in range(4)]
    return H
def block(x0,y0,x1,y1,near='',dp=13.5,skip=None):
    """perimeter block with courtyard"""
    lots=[]
    def split(a,b_):
        o=[a]; 
        while b_-o[-1]>34: o.append(o[-1]+R.uniform(17,26))
        o.append(b_); return list(zip(o,o[1:]))
    if y1-y0<30 or x1-x0<30: rect_build(x0,y0,x1,y1,'SENW',near); return
    for i,(a,b_) in enumerate(split(x0,x1)): lots.append((a,y0,b_,y0+dp,'S'+('W' if a==x0 else '')+('E' if b_==x1 else ''))); 
    for a,b_ in split(x0,x1): lots.append((a,y1-dp,b_,y1,'N'+('W' if a==x0 else '')+('E' if b_==x1 else '')))
    for a,b_ in split(y0+dp,y1-dp): lots.append((x0,a,x0+dp,b_,'W')); 
    for a,b_ in split(y0+dp,y1-dp): lots.append((x1-dp,a,x1,b_,'E'))
    for l in lots:
        if skip and l[0]<skip[2] and l[2]>skip[0] and l[1]<skip[3] and l[3]>skip[1]: continue
        rect_build(*l[:4],l[4],near)
    if skip is None: static.box('roofflat',x0+dp+3,y0+dp+3,0,x1-x0-2*dp-6,y1-y0-2*dp-6,4.6,col='#b98d72')
# ------------------------------------------------------------------ ground
G=Bucket()
def road(x0,y0,x1,y1): G.add('asphalt',[(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)],[[0,1,2,3]],None,None)
def pave(pts,holes=(),z=.16,m='paving'):
    G.poly(m,pts,0,z,bottom=False,sides=False,holes=holes)
    for q in(pts,*holes): q=np.array(q,float); G.ribbon('kerb',np.r_[q,q[:1]],0,z)
RING=31.; ISL=21.; EXT=430.
# a grid, not one huge quad: depth stays exact near the building. Nothing lies under our own floor plan (22..52, 23..45, round corner).
_gx=[-EXT,-160,-60,-10,22.3,25,31,51.7,90,170,EXT]; _gy=[-EXT,-160,-60,-10,23.3,26,32,44.7,90,170,EXT]
for _i in range(len(_gx)-1):
    for _j in range(len(_gy)-1):
        a,b,c,d=_gx[_i],_gy[_j],_gx[_i+1],_gy[_j+1]
        if 22<a<51 and 23<b<44 and not(a<25 and b<32 or a<31 and b<26): continue
        road(a,b,c,d)
cor=lambda sx,sy,ax,ay:[(sx*RING*math.cos(a)*1.0,sy*RING*math.sin(a)) for a in np.linspace(math.asin(ay/RING),math.acos(ax/RING),14)]
def orient(p): a=np.array(p); s=np.sum(a[:,0]*np.roll(a[:,1],-1)-np.roll(a[:,0],-1)*a[:,1]); return p if s>0 else p[::-1]
X_,Y_=8.,10.
def corner_pave(sx,sy,x1,y1,holes=()):
    p=cor(sx,sy,X_,Y_)+[(sx*X_,sy*y1),(sx*x1,sy*y1),(sx*x1,sy*Y_)]; pave(orient(p),[orient(h)[::-1] for h in holes])
# building footprint is a hole (basement below)
import plan
fpw=[(BX+x,BY+y) for x,y in plan.fp(-.04)[:-1]]+[(BX-.04,BY+22)]
corner_pave(1,1,112,105,[fpw]); corner_pave(-1,1,118,105); corner_pave(-1,-1,118,112)
# Retiro
p=cor(1,-1,X_,Y_)+[(X_,-EXT),(EXT,-EXT),(EXT,-Y_)]; pave(orient(p)); PK=[(30,-24),(EXT-6,-24),(EXT-6,-EXT+6),(22,-EXT+6),(22,-34)]; G.poly('grass',orient(PK),.17,0)
# side streets: sidewalks for remaining blocks inside +-EXT
BL=[]
xsE=[22,127,232,337]; ysN=[23,120,225,330]
def side(x0,y0,x1,y1): pave([(x0-3.2,y0-3.2),(x1+3.2,y0-3.2),(x1+3.2,y1+3.2),(x0-3.2,y1+3.2)])
near0='SENW'
# NE quadrant
for i,xa in enumerate([22,127,232,337]):
    for j,ya in enumerate([23,118,213,308]):
        xb,yb=xa+90,ya+(80 if j else 80)
        if (i,j)==(0,0): continue
        BL.append((xa,ya,xb,yb)); 
        if i==0: pave([(X_,ya-3.2 if j else ya),(xb+3.2,ya-3.2),(xb+3.2,yb+3.2),(X_,yb+3.2)])
        elif j==0: pave([(xa-3.2,Y_),(xb+3.2,Y_),(xb+3.2,yb+3.2),(xa-3.2,yb+3.2)])
        else: side(xa,ya,xb,yb)
        nr='' 
        if j==0 and i==1: nr='SW'
        if i==0 and j==1: nr='WS'
        block(xa,ya,xb,yb,nr)
# own block, remaining lots
block(22,23,112,103,'SW',skip=(20,20,61,56))
G.poly('grass',[(BX+30.6,BY+1.2),(BX+38,BY+1.2),(BX+38,BY+31),(BX+.5,BY+31),(BX+.5,BY+22.8),(BX+30.6,BY+22.8)],.17,.02)
# NW quadrant
for i,xb in enumerate([-22,-127,-232]):
    for j,ya in enumerate([23,118,213,308]):
        xa,yb=xb-90,ya+80; BL.append((xa,ya,xb,yb))
        if (i,j)!=(0,0):
            if i==0: pave([(xa-3.2,ya-3.2),(-X_,ya-3.2),(-X_,yb+3.2),(xa-3.2,yb+3.2)])
            elif j==0: pave([(xa-3.2,Y_),(xb+3.2,Y_),(xb+3.2,yb+3.2),(xa-3.2,yb+3.2)])
            else: side(xa,ya,xb,yb)
        block(xa,ya,xb,yb,{(0,0):'SE',(1,0):'S',(0,1):'E'}.get((i,j),''))
# SW quadrant
for i,xb in enumerate([-22,-127,-232]):
    for j,yb in enumerate([-23,-123,-223,-323]):
        if i==2 and j==0: continue
        xa,ya=xb-90,yb-85; BL.append((xa,ya,xb,yb))
        if (i,j)!=(0,0):
            if i==0: pave([(xa-3.2,ya-3.2),(-X_,ya-3.2),(-X_,yb+3.2),(xa-3.2,yb+3.2)])
            elif j==0: pave([(xa-3.2,ya-3.2),(xb+3.2,ya-3.2),(xb+3.2,-Y_),(xa-3.2,-Y_)])
            else: side(xa,ya,xb,yb)
        block(xa,ya,xb,yb,{(0,0):'NE',(1,0):'N',(0,1):'E'}.get((i,j),''))
# far carpet of blocks out to 3 km
def far_blocks():
    b=static; n=0
    for i in range(-30,30):
        for j in range(-26,32):
            x,y=i*104+R.uniform(-4,4),j*98+R.uniform(-4,4); 
            if -345<x<440 and -440<y<410: continue
            if 440<=x<760 and -500<y<-20: continue
            if x*x+y*y>3000**2: continue
            if -400<x<-330 or -70<y+20<60 and x<0 and x>-900: 
                if abs(y)<50: continue
            H=R.uniform(15,29) if R.random()<.94 else R.uniform(36,62); w,d=R.uniform(76,90),R.uniform(70,84); st=R.integers(4); col=STY[st][R.integers(len(STY[st]))]; t=13
            P=[(x,y),(x+w,y),(x+w,y+d),(x,y+d)]; Q=[(x+t,y+t),(x+w-t,y+t),(x+w-t,y+d-t),(x+t,y+d-t)]
            if H>35: P=[(x+20,y+20),(x+46,y+20),(x+46,y+44),(x+20,y+44)]; Q=None
            for a,c in zip(P,P[1:]+P[:1]): L=math.dist(a,c); nn=np.array([c[1]-a[1],-(c[0]-a[0]),0])/L; b.add('fac2f' if H>35 else 'facf',[(*a,0),(*c,0),(*c,H),(*a,H)],[[0,1,2,3]],np.tile(nn,(4,1)),[(0,0),(round(L/W)/4,0),(round(L/W)/4,round(H/3.4)/6),(0,round(H/3.4)/6)],col)
            if Q:
                for (a,c),(e,f) in zip(zip(P,P[1:]+P[:1]),zip(Q,Q[1:]+Q[:1])):
                    m1=((np.array(a)+e)/2); m2=((np.array(c)+f)/2); z=H+2.2
                    for q in([(*a,H),(*c,H),(*m2,z),(*m1,z)],[(*m1,z),(*m2,z),(*f,H),(*e,H)]): PP=np.array(q); nn=np.cross(PP[1]-PP[0],PP[2]-PP[0]); nn/=np.linalg.norm(nn); ee=(PP[1]-PP[0])/np.linalg.norm(PP[1]-PP[0]); tt=np.cross(nn,ee); b.add('rooftile',PP,[[0,1,2,3]],np.tile(nn,(4,1)),np.c_[(PP-PP[0])@ee,(PP-PP[0])@tt]/6.)
            else: b.add('roofflat',[(*p,H) for p in P],[[0,1,2,3]],None)
far_blocks()
# a ring round the city: under the building this huge plane would win against the lobby floor, its depth is too coarse up close
_f=[-6500,-3000,-1400,-700,-EXT+4,0,EXT-4,700,1400,3000,6500]
for a,c in zip(_f[:-1],_f[1:]):
    for b,d in zip(_f[:-1],_f[1:]):
        if a>=-EXT and c<=EXT and b>=-EXT and d<=EXT: continue
        G.add('farground',[(a,b,-.25),(c,b,-.25),(c,d,-.25),(a,d,-.25)],[[0,1,2,3]],None,None)
# ------------------------------------------------------------------ markings
M=Bucket(); zz=.012
def mk(x0,y0,x1,y1): M.add('mark',[(x0,y0,zz),(x1,y0,zz),(x1,y1,zz),(x0,y1,zz)],[[0,1,2,3]],None,None)
for sg in(1,-1):
    for x in np.arange(44,EXT-6,6): 
        for y in(-6.7,-3.4,3.4,6.7): mk(*sorted((sg*x,sg*(x+2.6)))[:1],y-.06,sorted((sg*x,sg*(x+2.6)))[1],y+.06)
    mk(*( (42,-.16,EXT,-.06) if sg>0 else (-EXT,-.16,-42,-.06))); mk(*((42,.06,EXT,.16) if sg>0 else (-EXT,.06,-42,.16)))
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
P=Bucket(); P.push(0,0,.26,90)   # model with x along the width
def archwall(m,x0,x1,z1,ops,y0,y1):
    """wall in XZ with arched/rect openings: ops (cx,w,h,arched)"""
    xs=[x0]; T=[]
    outer=[(x0,0)]
    for cx,w,h,ar in ops:
        outer+=[(cx-w/2,0),(cx-w/2,h)]
        if ar: outer+=[(cx+w/2*math.cos(a),h+w/2*math.sin(a)) for a in np.linspace(math.pi,0,17)[1:-1]]
        outer+=[(cx+w/2,h),(cx+w/2,0)]
    outer+=[(x1,0),(x1,z1),(x0,z1)]; tr=triangulate(outer); Q=np.array(outer)
    for y,s in((y0,-1),(y1,1)): f=tr if s<0 else tr[:,::-1]; P.add(m,np.c_[Q[:,0],np.full(len(Q),y),Q[:,1]],f,np.tile([0,s,0.],(len(Q),1)),Q/2)
    for a,b_ in zip(outer,outer[1:]+outer[:1]):
        P.add('limestone',[(a[0],y0,a[1]),(a[0],y1,a[1]),(b_[0],y1,b_[1]),(b_[0],y0,b_[1])],[[3,2,1,0]],None)
OPS=[(-15.2,3.0,4.6,0),(-8.2,4.4,6.0,1),(0,5.2,6.6,1),(8.2,4.4,6.0,1),(15.2,3.0,4.6,0)]
archwall('granitew',-18.4,18.4,11.4,OPS,-3.2,3.2)
def col_(x,y,s):
    P.box('limestone',x-.75,y-.75 if s>0 else y-.75,0,1.5,1.5,1.0); P.lathe('limestone',x,y,1.0,[(.68,0),(.72,.12),(.6,.25),(.58,.4),(.56,3),(.5,8.2),(.52,8.3),(.62,8.4)],18); P.box('limestone',x-.68,y-.68,9.4,1.36,1.36,.5); [P.cyl('limestone',x+q*.52,y-.6,9.45,.2,.3,10) for q in(-1,1)] if False else None; P.tube('limestone',[(x-.62,y-.62,9.62),(x-.62,y+.62,9.62)],.2,10); P.tube('limestone',[(x+.62,y-.62,9.62),(x+.62,y+.62,9.62)],.2,10)
for s in(-1,1):
    for x in(-11.6,-4.9,-3.3,3.3,4.9,11.6) : col_(x,s*3.95,s)
    for x in(-17.7,-12.6,12.6,17.7): P.box('limestone',x-.5,s*3.2-(.25 if s<0 else 0),0,1.0,.25,9.9)
    for cx,w,h,ar in OPS:
        if ar:
            pts=[(cx+(w/2+.28)*math.cos(a),s*3.28,h+(w/2+.28)*math.sin(a)) for a in np.linspace(0,math.pi,20)]; P.tube('limestone',pts,.26,8); P.box('limestone',cx-w/2-.6,s*3.3-.15,h-.35,.62,.3,.35); P.box('limestone',cx+w/2-.02,s*3.3-.15,h-.35,.62,.3,.35); P.cushion('limestone',cx,s*3.45,h+w/2+.35,.9,.5,1.1,n=8,p=3)
        else: P.box('limestone',cx-w/2-.3,s*3.3-.12,h,w+.6,.24,.5); P.box('limestone',cx-1.1,s*3.25-.1,6.2,2.2,.2,1.7,r=.08); P.box('limestone',cx-1.4,s*3.25-.1,8.4,2.8,.2,.25)
P.box('limestone',-18.7,-3.6,11.4,37.4,7.2,.5); P.box('granitew',-18.4,-3.3,11.9,36.8,6.6,.8); P.box('limestone',-19.1,-4.0,12.7,38.2,8.0,.35); P.box('limestone',-19.4,-4.3,13.05,38.8,8.6,.3)
P.box('limestone',-12.4,-4.75,11.4,24.8,9.5,.5); P.box('granitew',-12.2,-4.55,11.9,24.4,9.1,.8); P.box('limestone',-12.8,-5.1,12.7,25.6,10.2,.65)
_PJ=json.load(open(OUT+'/people.json')) if os.path.exists(OUT+'/people.json') else None
def statue(x,y,z,k,r,c,f):   # stone figures from the pedestrian meshes
    import base64; q=_PJ['chars'][c]; n=q['n']; V=np.frombuffer(base64.b64decode(q['pos']),'<i2').reshape(-1,n,3)[f]*_PJ['scale']; V=np.c_[V[:,0],-V[:,2],V[:,1]]*k; Fc=np.frombuffer(base64.b64decode(q['idx']),'<u2').reshape(-1,3).astype(int); P.push(x,y,z,r); P.add('limestone',V,Fc,smoothn(V,Fc)); P.pop()
for x in(-18.2,-14.9,14.9,18.2):   # trophies on wings
    P.box('limestone',x-.9,-.9,13.35,1.8,1.8,.7); statue(x-.35,.1,14.05,1.45,0,0,3); statue(x+.45,-.1,14.05,1.25,25,2,9); P.lathe('limestone',x,-.55,14.05,[(.5,0),(.55,.5),(.3,.9),(0,1)],12); P.rod('limestone',(x+.8,.1,14),(x+1.1,.1,17.2),.045); P.rod('limestone',(x-.9,.1,14),(x-1.2,.1,16.9),.045)
P.box('limestone',-6.3,-3.6,13.35,12.6,7.2,3.4); P.box('granitew',-5.4,-3.75,13.8,10.8,7.5,2.4); P.box('limestone',-6.7,-4.0,16.75,13.4,8.0,.45); T=[(-6.7,17.2),(6.7,17.2),(0,19.3)]
for y,f in((-3.6,[[0,1,2]]),(3.6,[[2,1,0]])): P.add('limestone',[(x,y,z) for x,z in T],f)
P.add('limestone',[(-6.7,-3.8,17.2),(0,-3.8,19.35),(0,3.8,19.35),(-6.7,3.8,17.2)],[[0,1,2,3]]); P.add('limestone',[(6.7,-3.8,17.2),(6.7,3.8,17.2),(0,3.8,19.35),(0,-3.8,19.35)],[[0,1,2,3]])
P.box('limestone',-3.4,-1.3,18.5,6.8,2.6,1.3); P.lathe('limestone',0,-.2,19.8,[(.0,0),(1.0,.2),(1.25,1.2),(1.1,2.1),(.5,2.7),(0,2.8)],20); P.lathe('limestone',0,-.2,22.6,[(.55,0),(.6,.3),(.3,.5),(.34,.62),(0,.75)],12); statue(-1.75,0,19.8,1.75,12,1,2); statue(1.75,0,19.8,1.75,-12,4,10); statue(2.9,.1,19.8,1.1,-30,0,5); statue(-2.9,.1,19.8,1.1,30,2,12)
for x in(-3.2,3.2): [P.cushion('limestone',x+dx,-3.7,14.1+.35,.6,.6,1.4,n=6,p=2.4) for dx in(-7.5,7.5)] if False else None
for y,sg in((-3.76,1),(3.76,-1)): P.quad('inscr',(-5.2*sg,y,13.9),(5.2*sg,y,13.9),(5.2*sg,y,16.1),(-5.2*sg,y,16.1))
P.pop(); LM=Bucket(); LM.p.update({k:v[:] for k,v in P.p.items()})
# ------------------------------------------------------------------ skyline landmarks
def tower(x,y,w,d,h,m='towerglass',c='#ffffff',r=0,crown=0):
    LM.push(x,y,0,r); V=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
    for a,b_ in zip(V,V[1:]+V[:1]): L=math.dist(a,b_); LM.add(m,[(*a,0),(*b_,0),(*b_,h),(*a,h)],[[0,1,2,3]],None,[(0,0),(L/12.4,0),(L/12.4,h/20.4),(0,h/20.4)],c)
    LM.box('fwallc',-w/2,-d/2,h,w,d,1.5+crown,col='#8d9296'); LM.pop()
# Cibeles palace
LM.push(-300,-72,0,0)
def cib(x,y,w,d,h): 
    V=[(x,y),(x+w,y),(x+w,y+d),(x,y+d)]
    for a,b_ in zip(V,V[1:]+V[:1]): L=math.dist(a,b_); LM.add('fac3',[(*a,0),(*b_,0),(*b_,h),(*a,h)],[[0,1,2,3]],None,[(0,0),(round(L/W)/4,0),(round(L/W)/4,.18+.131*round((h-4.8)/3.4)),(0,.18+.131*round((h-4.8)/3.4))],'#f4f0e6')
    LM.box('limestone',x-.5,y-.5,h,w+1,d+1,1.2)
def pinn(x,y,z,s=1): LM.lathe('limestone',x,y,z,[(.9*s,0),(.9*s,1.5*s),(.5*s,2*s),(.6*s,3*s),(.1*s,6*s),(0,7*s)],8)
cib(-42,-34,84,60,24); cib(-14,20,28,14,33)
for x in(-14,14): cib(x-4.5,14,9,9,46); pinn(x,18.5,47,1.6); [pinn(x+a,18.5+b_,47,.7) for a in(-4,4) for b_ in(-4,4)]
cib(-7,-8,14,14,58); pinn(0,-1,59,2.2); [pinn(a,-1+b_,59,.8) for a in(-6.5,6.5) for b_ in(-6.5,6.5)]
for x in np.linspace(-41,41,12): pinn(x,25.5,25,.5)
LM.pop()
# Metropolis
LM.push(-640,34,0,0); cib(-14,-12,28,30,30); LM.lathe('fstonew',10,-6,0,[(9,0),(9,30),(9.6,30.3),(9.6,31.5),(8.6,31.6),(8.4,38),(9,38.3),(9,39)],28); LM.lathe('slate',10,-6,39,[(8.4,0),(8.2,2),(7.2,5),(5,8.4),(2.6,10.4),(2.2,11)],28); LM.lathe('gold',10,-6,50,[(2.3,0),(2.3,.5),(1.4,.8),(1.3,3),(1.6,3.2),(.6,4.2)],16)
[LM.tube('gold',[(10+8.3*math.cos(a),-6+8.3*math.sin(a),39),(10+7.1*math.cos(a),-6+7.1*math.sin(a),44),(10+2.7*math.cos(a),-6+2.7*math.sin(a),49.4)],.18,5) for a in np.linspace(0,6.283,13)[:-1]]; LM.cushion('bronzest',10,-6,56,1.4,1.4,3.2,n=8,p=2.4); [LM.cushion('bronzest',10+s*1.9,-5.6,57.2,3.2,.5,1.6,n=8,p=2.6,ry=-s*28) for s in(-1,1)]; LM.sphere('bronzest',10,-6,58.1,.55,10); LM.pop()
tower(-1050,260,34,34,60,'fac2f','#d9cdb6'); tower(-1050,260,18,18,89,'fac2f','#d9cdb6'); LM.lathe('fstonew',-1050,260,89,[(5,0),(4,6),(1,12),(.3,24)],8)
tower(-1680,560,72,24,95,'fac2f','#b98a6e'); tower(-1680,560,30,22,117,'fac2f','#b98a6e'); tower(-1600,480,38,26,142,'fac2f','#d8cfc0')
for x in(-262,-296): tower(x,520,24,24,108,'towerglass','#8c6a50',0,6)
for x,h,m in((-560,249,0),(-420,236,1),(-290,230,2),(-130,224,3),(40,181,4)): tower(x,4700,46,40,h,'towerglass',['#a9b9c6','#8fa3b4','#b9c2c8','#93a7a9','#c6ccd0'][m],R.uniform(-12,12),4)
tower(-180,2350,44,38,157,'towerglass','#dfe3e2'); tower(-330,2250,40,30,107,'towerglass','#7a4b34'); tower(-60,2200,34,34,98,'fac2f','#cfc6b8')
for s in(-1,1):   # leaning KIO towers
    x=-40+s*70; h=114; k=-s*30; V=np.array([[-18,-18],[18,-18],[18,18],[-18,18]],float)
    for i in range(4): a,b_=V[i],V[(i+1)%4]; LM.add('towerglass',[(x+a[0],3500+a[1],0),(x+b_[0],3500+b_[1],0),(x+b_[0]+k,3500+b_[1],h),(x+a[0]+k,3500+a[1],h)],[[0,1,2,3]],None,[(0,0),(3,0),(3,5.6),(0,5.6)],'#6d7478')
# Torrespana
LM.lathe('concretew',1750,-160,0,[(7,0),(5,10),(4.4,110),(4.4,114),(12,122),(13,124),(13,130),(11,131),(11,136),(8,138),(3,140),(3,176),(1.4,177),(1.2,205),(.5,206),(.3,231)],20); LM.lathe('fglassd',1750,-160,124.5,[(13.1,0),(13.1,4)],20)
# Retiro lake + monument
G.poly('lake',[(330,-300),(420,-300),(420,-200),(330,-200)] if False else rrect(300,-330,110,90,6),.2,0); LM.push(418,-285,0,-90); [LM.lathe('limestone',34*math.cos(a),-14*math.sin(a),0,[(.8,0),(.6,.5),(.5,7),(.7,7.6)],10) for a in np.linspace(0,math.pi,26)]; LM.tube('limestone',[(34*math.cos(a),-14*math.sin(a),8.1) for a in np.linspace(0,math.pi,26)],.75,6); LM.box('limestone',-4,-6,0,8,8,14); LM.box('limestone',-2,-4,14,4,4,10); LM.cushion('bronzest',0,-2,26,4,1.6,4,n=8,p=2.5); LM.pop()
# Cibeles fountain
LM.push(-352,0,0,0); LM.lathe('limestone',0,0,0,[(9,0),(9,1.0),(8.4,1.0),(8.2,.6),(0,.6)],36); LM.cushion('limestone',0,0,2,3.6,2.4,2.4,n=8,p=3,wr=.06); LM.cushion('limestone',.2,0,4,1.2,1.0,2.4,n=8,p=2.4); LM.sphere('limestone',.2,0,5.5,.45,10); LM.pop()
pave(arc(-352,0,14,0,360,40)[:-1])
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
for i in range(26): q=np.array([R.uniform(-.8,.8),R.uniform(-.8,.8),R.uniform(.1,.35)]); s=.12; V=[q+[-s,0,0],q+[0,-s,.03],q+[s,0,0],q+[0,s,.03]]; b.add('petal',np.r_[V,V],[[0,1,2,3],[7,6,5,4]],np.tile([0,0,1.],(8,1)),None)
b.lathe('leafy',0,0,-.05,[(1.1,0),(.9,.18),(0,.26)],10)
b=mod('metro'); b.cyl('ironb',0,0,0,.06,3.4,10); b.push(0,-.05,3.1); b.add('metrosign',[(-.75,0,0),(0,0,-.5),(.75,0,0),(0,0,.5)],[[0,1,2,3],[3,2,1,0]],None,[(0,.5),(.5,0),(1,.5),(.5,1)]); b.pop(); [b.box('fstone',x,0 if False else .6,0,.2,4.4,1.0) for x in(-1.6,1.4)]; b.box('fstone',-1.6,4.8,0,3.2,.2,1.0); b.add('blackhole',[(-1.4,.6,.02),(1.4,.6,.02),(1.4,4.8,.02),(-1.4,4.8,.02)],[[0,1,2,3]])
b=mod('cafe'); import furn as FU; FU.scan(b,'table')
for a in(20,140,260): t=math.radians(a); FU.scan(b,'chair',.68*math.cos(t),.68*math.sin(t),0,a-90)
b=mod('umbrella'); b.cyl('fstone',0,0,0,.25,.08,12); b.cyl('teakc',0,0,0,.025,2.5,6); t=np.linspace(0,2*math.pi,9); b.sheet('awnc',np.array([[(1.6*k*math.cos(a),1.6*k*math.sin(a),2.6-.45*k) for a in t] for k in(.02,.5,1)]),two=True,col='#f0e8d8')
b=mod('busstop'); b.box('ironb',-2,.6,0,.06,.06,2.4); b.box('ironb',1.94,.6,0,.06,.06,2.4); b.box('fglassd',-2,.62,.3,4,.02,1.9); b.box('ironb',-2.1,-.7,2.4,4.2,1.5,.08); b.box('teakc',-1.4,.2,.45,2.2,.35,.04); b.box('shop',1.96,-.5,.4,.08,1.1,1.8)
def tree(name,h,cr,ch,n,trunk=.17,flat=1.,seed=0,far=False):
    """plane tree: forked trunk, limbs, branch tips carrying scanned leaf clusters (2x2 atlas)"""
    b=mod(name); q=np.random.default_rng(seed); zt=h-ch; ax=np.array([cr,cr,ch*.5*flat]); C=np.array([0,0,zt+ch*.52]); tips=[]
    b.tube('bark',[(0,0,-.1),(0,0,.12),(.02,.02,zt*.5),(.07,-.05,zt*1.02),(.1,0,zt+ch*.35)],[trunk*1.7,trunk*1.18,trunk,trunk*.86,trunk*.4],6 if far else 10,cap=False)
    m=5 if far else 9
    for i in range(m):
        a=i*2.39996+q.uniform(-.3,.3); el=q.uniform(-.55,.95) if i<m-2 else q.uniform(.8,1.); e=C+ax*np.array([math.cos(a)*math.sqrt(1-min(el*el,.96)),math.sin(a)*math.sqrt(1-min(el*el,.96)),el])*q.uniform(.6,.82); s0=np.array([.08,-.02,zt*q.uniform(.82,1.)+ch*.22*(i/m)]); mid=(s0+e)/2+[0,0,.05*cr+.25]; b.tube('bark',[s0,mid*.6+s0*.4,mid,e],[trunk*.55,trunk*.42,trunk*.3,trunk*.1],4 if far else 6,cap=False); tips.append((e,q.uniform(.40,.58)))
        if not far:
            for k in range(3): u=q.normal(size=3); u/=np.linalg.norm(u); u[2]=abs(u[2])*.7; e2=e+u*ax*.32; b.tube('bark',[mid+(e-mid)*q.uniform(.1,.6),e2],[trunk*.16,trunk*.04],4,cap=False)
    tips.append((C+[0,0,ch*.12],.62))
    for i in range(n):
        c,rr=tips[i%len(tips)]; u=q.normal(size=3); u/=np.linalg.norm(u); p=c+u*np.array([cr,cr,ch*.42*flat])*rr*q.uniform(.55,1.); e=(p-C)/ax; l=np.linalg.norm(e); 
        if l>1.08: p=C+(p-C)*1.08/l; e=(p-C)/ax; l=1.08
        nn=e/(l+1e-6); nn=nn*.6+u*.55+[0,0,.22]; nn/=np.linalg.norm(nn); t=np.cross(nn,q.normal(size=3)); t/=np.linalg.norm(t); f=nn+q.normal(size=3)*.45; f/=np.linalg.norm(f); t=np.cross(f,t); t/=np.linalg.norm(t); w=np.cross(f,t); s=q.uniform(.8,1.2)*(cr*.33 if not far else cr*.42)
        ao=np.clip(.22+.60*l**1.6+.24*(p[2]-C[2])/ch,.16,1.); U,W_=(q.integers(2)/2,q.integers(2)/2) if q.random()>.0 else (0,0); V=np.array([p-t*s-w*s,p+t*s-w*s,p+t*s+w*s,p-t*s+w*s]); V[:,2]-=.10*s; g=[(U+.004,W_+.496),(U+.496,W_+.496),(U+.496,W_+.004),(U+.004,W_+.004)]
        k=np.tile(np.array([ao*q.uniform(.86,1.12)]*3),(4,1)); vn=nn+0*V; vn=nn*1.+ (V-p)/s*.35; vn/=np.linalg.norm(vn,axis=1,keepdims=True); b.add('leaves',V,[[0,1,2,3]],vn,g,k)
tree('tree0',11.5,3.9,7.4,460,.19,seed=1); tree('tree1',9.6,3.3,6.2,380,.16,seed=2); tree('tree2',7.0,2.3,4.4,240,.11,seed=3); tree('tree3',12,5.2,7.8,120,.24,seed=4,far=True); tree('tree4',11,4.6,4.2,90,.22,flat=.8,seed=5,far=True)
def T(x,y,ks=(0,1),z=.16,s=None): inst(f'tree{R.choice(ks)}',x,y,z,R.uniform(0,360),(s or 1)*R.uniform(.88,1.12),['#ffffff','#e6efcf','#f3e9c4','#dfe8d4'][R.integers(4)])
for x in np.arange(46,410,9.5):
    if x<56: continue
    T(x,12.2); 
    if x>112: T(x+4.5,17.6)
for x in np.arange(40,410,9.5): T(x,-12.4); T(x+4,-18.5)
for x in np.arange(-40,-325,-9.5): T(x,12.2); T(x,-12.2)
for y in np.arange(52,400,9.5): T(10.2,y+4); T(-10.4,y)
for y in np.arange(-44,-400,-9.5): T(10.4,y); T(-10.4,y)
T(33.5,12.4,(2,),s=.95); T(45,12.4,(2,),s=.95); T(10.5,43,(2,),s=.95)
for y in(9,14): [T(BX+34.5,BY+y0,(2,)) for y0 in(4,11,18,25)] if y==9 else [T(BX+x0,BY+27,(2,)) for x0 in(6,14,22,29)]
for _ in range(1500):
    x,y=R.uniform(27,EXT-10),R.uniform(-EXT+10,-28)
    if 292<x<420 and -340<y<-232: continue
    if abs((x-y*-.55)%95-47)<3.5 or abs((x*.4+y)%120-60)<3.0: continue
    if x<60 and y>-42: continue
    T(x,y,(3,3,4) if x*x+y*y>140**2 else (0,3,1),.17)
for _ in range(200): x,y=R.uniform(440,760),R.uniform(-500,-30); T(x,y,(3,4),0,1.3)
for i in range(26): T(-352+R.choice([-19,19])+R.uniform(-1,1),30+i*17,(3,),0); T(-352+R.choice([-19,19]),-30-i*17,(3,),0)
for sg in(1,-1):
    for x in np.arange(48,400,19): inst('lamp',sg*x+4.7,10.9 if sg*x+4.7>58 or sg*x+4.7<0 else 10.9,.16,0); inst('lamp',sg*x,-10.9,.16,0)
    for y in np.arange(48,400,21): inst('lamp',8.9,sg*y,.16,90); inst('lamp',-8.9,sg*y,.16,90)
for a in(35,55,125,145,215,235,305,325): inst('lamp',32.2*math.cos(math.radians(a)),32.2*math.sin(math.radians(a)),.16,a)
for a in range(20,75,4): x,y=31.9*math.cos(math.radians(a)),31.9*math.sin(math.radians(a)); inst('bollard',x,y,.16)
for x,y,r in((36,13,180),(60,13,180),(-46,13,180),(-46,-13.2,0),(46,-14,0),(70,-14,0),(12.6,50,90),(-12.4,-50,-90),(100,13,180)): inst('bench',x,y,.16,r)
for x,y in((40.5,11.3),(-34,-11.3),(9.2,42.5),(-9.2,-42),(80,11.3)): inst('bin',x,y,.16)
for x,y,r in((34.4,10.7,90),(-34.4,-10.7,-90),(-8.7,35.2,0),(8.7,-35.2,180),(39.8,-10.6,-90),(-39.8,10.6,90)): inst('traffic',x,y,.16,r)
inst('metro',-15,-26.8 if False else -30,.16,40); inst('metro',62,14,.16,90); inst('busstop',86,11.8,.16,180); inst('busstop',-86,-11.8,.16,0)
for x,y in((28.6,16.0),(25.4,17.8),(22.6,20.3),(18.9,24.4),(17.3,28.0),(15.6,31.6),(31.8,17.6),(15.4,35.4)): inst('cafe',x,y,.16,R.uniform(0,90)); inst('umbrella',x,y,.16) if R.random()<.75 else None
for x,y in((-28,18),(-24,20),(-32,15.5),(-28,-16.5),(-24,-20)): inst('cafe',x,y,.16,R.uniform(0,90)); inst('umbrella',x,y,.16)
# parked cars along Serrano/Alcala edges
kn=['sedan','hatch','suv','van']; CC=['#e9e9e6','#1a1c1f','#6d7276','#b9bdc1','#7c1a1e','#1f3557','#3a4238','#d8d4c8']
for y in list(np.arange(60,330,5.9))+list(np.arange(-60,-330,-5.9)):
    for x,r in((7.1,90),(-7.1,-90)):
        if R.random()<.62: inst('P'+kn[R.choice(4,p=[.35,.35,.24,.06])],x,y,0,r,1,CC[R.integers(8)])
for x in np.arange(125,330,6.1):
    if R.random()<.6: inst('P'+kn[R.integers(3)],x,111+0,0,0,1,CC[R.integers(8)])
# ------------------------------------------------------------------ vehicles
for k in kn: b=mod('C'+k); cars.car(b,k,nu=44)
b=mod('Ctaxi'); cars.car(b,'sedan',taxi=True,nu=44); b=mod('Cbus'); cars.bus(b); b=mod('Cmoto'); cars.moto(b)
import fast_simplification
for k in [q for q in list(MOD) if q[0]=='C']:   # light versions for distance
    o=mod('L'+k); 
    for (m,lm),(V,N,uv,c,F,l) in MOD[k].merged().items():
        if m in('chrome','plate','busled'): continue
        _,fi,inv=np.unique(np.round(V*5e3).astype(int),axis=0,return_index=True,return_inverse=True); Fw=inv.ravel()[F]; Fw=Fw[(Fw[:,0]!=Fw[:,1])&(Fw[:,1]!=Fw[:,2])&(Fw[:,0]!=Fw[:,2])]; v2,f2=(V[fi],Fw) if len(Fw)<40 else fast_simplification.simplify(V[fi].astype("f4"),Fw.astype("i4"),target_count=max(24,int(len(Fw)*(.07 if m in("alloy","rubber") else .16))),agg=5)
        if len(f2): v2=v2.astype(float); o.add(m,v2,f2,smoothn(v2,f2) if m!='carglass' else 's')
if __name__=='__main__':
    mode=sys.argv[2] if len(sys.argv)>2 else 'all'
    if mode=='strips':   # render facade strips for far buildings
        st=int(sys.argv[3]); b=Bucket(); fr=[]
        for i in range(4):
            fl=[(f'G{st}{int(i==2)}',0)]+[(f'F{st}{(1 if i%3==1 else 0) if st==1 else (0 if f<2 else 1) if st==0 else int((i*7+f*3)%5<2) if st==2 else 0}',4.8+3.4*f) for f in range(6)]+[(f'T{st}',25.2)]
            for nme,z in fl:
                b.push(i*W,0,z)
                for (m,_),v in MOD[nme].p.items():
                    for a in v: b.add(m,a[0],a[4],a[1],a[2],a[3])
                b.pop()
        BASE.update(fwall=('#ffffff',.9,0),fstone=('#e2d8c4',.9,0),fframe=('#ffffff',.6,0),ironb=('#141516',.5,0),iron=('#141516',.5,0),fglass=('#1b2126',.1,0),shop=('#20262b',.1,0),fdoor=('#3b2a1e',.6,0),awnc=('#ffffff',.9,0))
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
    for n,x,y,z,r,sc,c in FACES: INST.setdefault(n,[]).append([round(x,2),round(y,2),round(z,2),round(r,2),round(sc,3),c])
    pr=[]
    for grp,bk in(('ground',G),('ground',M),('city',static),('lm',LM)):
        for q in bucket_prims(bk): q['name']=f"{grp}|{q['mat']}"; pr.append(q)
    for n,bk in MOD.items():
        for q in bucket_prims(bk): q['name']=f"{n}|{q['mat']}"; pr.append(q)
    write_glb(f'{OUT}/city.glb',pr); json.dump(INST,open(f'{OUT}/city.json','w'),separators=(',',':'))
    tr={n:sum(len(a[4]) for v in b.p.values() for a in v) for n,b in MOD.items()}; print({k:(len(INST.get(k,[])),v) for k,v in tr.items()}); print('static',sum(len(a[4]) for v in static.p.values() for a in v),'inst tris',sum(len(INST.get(k,[]))*v for k,v in tr.items())); print('MB',os.path.getsize(f'{OUT}/city.glb')/1e6 if 'os' in globals() else '')
