"""The real neighbourhood: Overture Maps (OpenStreetMap contributors, ODbL) outlines, heights, streets and parks of Madrid, laid around our plaza.
usage: realcity.py <folder with *.parquet> <out.pkl>      (fetch.py loads the parquet files)
World frame: x along Calle de Alcala, y along Serrano, metres, origin = centre of the Puerta de Alcala. The real streets leave the plaza at slightly
different angles than our straight axes, so a smooth thin-plate warp bends the map by a few degrees until they lie on top of each other."""
import sys,os,pickle,math,collections,numpy as np,shapely,pyarrow.parquet as pq
from shapely.geometry import Polygon,Point,LineString,box
from pyproj import Transformer
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
SRC,OUT=sys.argv[1:3]; R=np.random.default_rng(5); T=Transformer.from_crs(4326,25830,always_xy=True); GX,GY=T.transform(-3.68873,40.41997)
def load(n,cols): t=pq.read_table(f'{SRC}/{n}.parquet',columns=['geometry']+cols); return shapely.transform(shapely.from_wkb(t['geometry'].to_numpy(zero_copy_only=False)),lambda A:np.c_[T.transform(A[:,0],A[:,1])]-[GX,GY]),{c:t[c].to_pylist() for c in cols}
name=lambda n:(n or {}).get('primary') or ''
# ---------------------------------------------------------------- warp
PHI=math.radians(-6.); rot=lambda p:np.c_[p[:,0]*math.cos(PHI)-p[:,1]*math.sin(PHI),p[:,0]*math.sin(PHI)+p[:,1]*math.cos(PHI)]
seg,sa=load('segment',['class','subtype','names']); cls=sa['class']; nms=[name(n) for n in sa['names']]
A,B=[],[]
def pair(a,b): A.append(a);B.append(b)
def arm(key,ang,ds,ax,wl,wr,ml,mr):
    L=[q for q,n,c in zip(seg,nms,cls) if key in n and c in('primary','secondary','tertiary','residential','trunk','unclassified')]
    for d in ds:
        ar=LineString([(d*math.cos(t),d*math.sin(t)) for t in np.radians(np.linspace(ang-20,ang+20,60))]); P=[p for q in L for p in shapely.get_parts(q.intersection(ar)) if p.geom_type=='Point']
        if not P: continue
        m=np.mean([(p.x,p.y) for p in P],0); u=m/np.hypot(*m); n=np.array([-u[1],u[0]]); u2=np.array(ax,float); n2=np.array([-u2[1],u2[0]]); pair(m,u2*d); pair(m+n*wl,u2*d+n2*ml); pair(m-n*wr,u2*d-n2*mr)
arm('Calle de Alcalá',15,(85,130,180,240,300,360,430,520),(1,0),20,20,23.3,23.3); arm('Calle de Alcalá',189,(85,130,180,240,300),(-1,0),20,20,23.3,23.3)
arm('Calle de Serrano',84,(85,130,180,240,300,360,430,520),(0,1),14,16,17,17); arm('Alfonso XII',268,(85,130,180,240,300,360,430,520),(0,-1),17,17.2,17,17)
for a in range(0,360,45): p=np.array([24*math.cos(math.radians(a)),24*math.sin(math.radians(a))]); pair(p,p)
for r in(1300,2200,3600,7500):
    for a in range(0,360,20): p=np.array([[r*math.cos(math.radians(a)),r*math.sin(math.radians(a))]]); pair(p[0],rot(p)[0])
A,B=np.array(A),np.array(B); F=RBFInterpolator(A,B-A,kernel='thin_plate_spline',smoothing=2.)
def warp0(P): return P+F(P)
def warp(P):
    P=np.asarray(P,float).reshape(-1,2); Q=warp0(P); r=np.hypot(*Q.T); r2=np.where(r>3300,3300+(r-3300)*.42,r); return Q*(r2/np.maximum(r,1e-6))[:,None]      # the far north moves closer (and shrinks with it)
W=lambda g:shapely.transform(g,warp)
if __name__=='__main__':
    EXT=700.; print('warp max shift <450 m',round(float(np.abs(F(np.random.default_rng(1).uniform(-450,450,(3000,2)))).max())))
    g,ba=load('building',['names','height','num_floors','has_parts','roof_color','facade_color','class']); CA=OUT+'.warp'; g=pickle.load(open(CA,'rb')) if os.path.exists(CA) else shapely.make_valid(W(g)); pickle.dump(g,open(CA,'wb')); c=shapely.centroid(g); C=np.c_[shapely.get_x(c),shapely.get_y(c)]; D=np.hypot(*C.T); area=shapely.area(g)
    h=np.array(ba['height'],float); nf=np.array(ba['num_floors'],float); fl=np.where(np.isfinite(nf),nf,np.round((h-1.4)/3.4)); ok=np.isfinite(fl)&(fl>0); t=cKDTree(C[ok&(area>110)]); vv=fl[ok&(area>110)]
    dd,ii=t.query(C,k=7); est=np.median(vv[ii],1)+np.round(R.normal(0,.8,len(C))); est=np.where(area<60,np.minimum(est,1+R.integers(0,2,len(C))),est); est=np.where(D<900,np.clip(est,4,9),np.clip(est,1,10)); est=np.where((D<900)&(area<45),1,est); fl=np.where(ok,fl,est).astype(int); nm=[name(n) for n in ba['names']]
    print('buildings',len(g),'with known height',round(float(ok.mean()),2),'near',round(float(ok[D<450].mean()),2))
    # our own ground: axes, ring, plot
    plot=box(19.5,19.5,64,59); roads=shapely.union_all([box(20,-10,EXT,10),box(-EXT,-10,-20,10),box(-8,20,8,EXT),box(-8,-EXT,8,-20),Point(0,0).buffer(31,quad_segs=24),Point(-374,0).buffer(29,quad_segs=20),LineString([(-40,27),(-20,13.5)]).buffer(3.9)]); corr=shapely.union_all([box(20,-22.9,EXT,22.9),box(-EXT,-22.9,-20,22.9),box(-16.6,20,16.6,EXT),box(-16.6,-EXT,16.6,-20),Point(0,0).buffer(60)])
    lu,la=load('land_use',['class','subtype','names']); lu=shapely.make_valid(W(lu)); wa,wb=load('water',['class','names']); wa=W(wa)
    parks=[(q,name(n)) for q,k,s,n in zip(lu,la['class'],la['subtype'],la['names']) if (k in('park','garden','village_green','recreation_ground','cemetery','golf_course','nature_reserve') or s=='park') and q.area>900 and 'olygon' in q.geom_type]
    ret=max((q for q,n in parks if 'Retiro' in n),key=lambda q:q.area); print('Retiro ha',round(ret.area/1e4),[ (n,round(q.area/1e4,1)) for q,n in sorted(parks,key=lambda k:-k[0].area)[:12]])
    corner=Polygon([(22,-24.05),(30.4,-24.05),(22,-34)]); ret=shapely.union(ret,Polygon([(22,-24.05),(430,-24.05),(430,-300),(22,-300)])).intersection(box(22,-3000,3000,-24.05)).difference(corner)
    lakes=[q for q in wa if 'olygon' in q.geom_type and q.area>250 and q.centroid.distance(Point(0,0))<4500]; est_=max((q for q in lakes if ret.contains(q.centroid)),key=lambda q:q.area); print('Estanque',est_.area,est_.centroid)
    # streets inside the detailed square
    side=[]; walk=[]; blvd=[]
    WID=dict(primary=6.8,secondary=5.6,tertiary=5.,trunk=6.8,residential=3.9,unclassified=3.9,living_street=2.9,service=2.2)
    Sg=W(seg)
    for q,k,n,s in zip(Sg,cls,nms,sa['subtype']):
        if s!='road' or q.length<4 or q.distance(Point(0,0))>EXT*1.35: continue
        mid=q.interpolate(.5,normalized=True); 
        if k in WID and not ret.contains(mid):
            if any(k_ in n for k_ in('Recoletos','Castellana','del Prado','Cibeles','Lealtad')): blvd.append(q)
            if corr.contains(mid) and ('Alcal' in n or 'Serrano' in n or 'Alfonso XII' in n or 'Independencia' in n): continue
            if k=='service' and q.length<40: continue
            side.append((q,WID[k],k,n))
        elif k in('footway','path','pedestrian','track','service','living_street','unclassified') and ret.contains(mid): walk.append((q,{'pedestrian':4.2,'service':3.2,'track':3.,'living_street':3.5,'unclassified':3.5}.get(k,1.7)))
    print('side streets',len(side),'park paths',len(walk),'boulevard',len(blvd))
    cw=shapely.union_all([q.buffer(w,quad_segs=4) for q,w,_,_ in side]).difference(box(19,19,66,62)); sq=box(-EXT,-EXT,EXT,EXT); cw=shapely.union(cw,roads).intersection(sq).buffer(-.6).buffer(.6)
    big=[q for q,n in parks if q.intersects(sq)]; paths=shapely.union_all([q.buffer(w,quad_segs=3) for q,w in walk]).intersection(ret); lk=shapely.union_all([q for q in lakes if q.intersects(sq)])
    near=np.where((D<1100)&(shapely.area(g)>8))[0]; allb=shapely.union_all(shapely.simplify(g[near],.4)); 
    greens=shapely.union_all([q for q in big]+[ret]); greens=shapely.union(greens.difference(box(22,-3000,3000,-24.05)).difference(allb.buffer(2)).difference(corr.buffer(1)).difference(cw.buffer(2.6)),ret).intersection(sq); greens=greens.difference(Point(0,0).buffer(34))
    grass=greens.difference(paths).difference(lk.buffer(2.2)).buffer(-.5).buffer(.5); pave=sq.difference(cw).difference(greens).buffer(-.35).buffer(.35)
    # ---- buildings by distance
    base=box(0,0,1,1); out=dict(A=[],B=[],C=[],D=[]); clipz=shapely.union(corr,plot.buffer(2.)); parts,pa=load('building_part',['building_id','height','min_height','num_floors','min_floor']); CP=OUT+'.parts'; parts=pickle.load(open(CP,'rb')) if os.path.exists(CP) else shapely.make_valid(W(parts)); pickle.dump(parts,open(CP,'wb')); pt=shapely.STRtree(parts)
    skip=('Puerta de Alcalá','Palacio de Cibeles','San Manuel y San','Edificio Metrópolis','Torrespaña','Torre de Valencia','Puerta de Europa Este','Puerta de Europa Oeste','Torres de Colón'); LMK={}
    for k in skip+('Banco de España','Círculo de Bellas','Palacio Real','Catedral de la Almudena','San Francisco el Gr','Torre de Madrid','Edificio España','Palacio de Cristal','Biblioteca y Mus','Palacio de Linares','Torre Picasso','Torre Europa','Edificio BBVA','Torre de Cristal','Torre Moeve','Torre PwC','Torre Emperador','Torre Caleido','Telefónica'):
        for i in range(len(g)):
            if k in nm[i]: LMK.setdefault(k,[]).append(dict(name=nm[i],poly=max(shapely.get_parts(g[i]),key=lambda q:q.area),h=float(h[i]) if np.isfinite(h[i]) else None))
    drop=np.array([any(k in n for k in skip) and 'Hotel' not in n and 'H10' not in n for n in nm]); used=0
    def polys(q,mi):
        q=q if q.is_valid else shapely.make_valid(q); return [p for p in shapely.get_parts(q) if p.geom_type=='Polygon' and p.area>mi]
    for i in np.where(~drop&(area>9)&(D<1350))[0]:
        q=g[i]; d=D[i]
        if ret.contains(c[i]) and area[i]<80: continue
        if shapely.intersects(q,clipz): q=q.difference(clipz); 
        if plot.buffer(9).contains(q.centroid): continue
        for p in polys(q,14 if d<500 else 30):
            sp=p.simplify(.35 if d<450 else .7); 
            if not sp.is_valid or sp.area<10: continue
            holes=[k for k in sp.interiors if Polygon(k).area>(6 if d<450 else 22)]; sp=Polygon(sp.exterior,holes).buffer(0)
            for sp in polys(sp,10): 
                P2=[]
                if ba['has_parts'][i] and d>70:
                    for j in pt.query(sp):
                        a=parts[j].intersection(sp).area
                        if a>.6*parts[j].area and parts[j].area>12: H_=pa['height'][j] or (pa['num_floors'][j] or 0)*3.4+1; P2.append((parts[j],pa['min_height'][j] or (pa['min_floor'][j] or 0)*3.4 or 0,H_))
                out['A' if d<450 else 'B'].append(dict(p=sp,f=int(fl[i]),n=nm[i],parts=[x for x in P2 if x[2]>x[1]+1]))
    # further out: whole blocks, only as fine as the eye can tell
    for lo,hi,cell,s,hole,key in((1350,2500,150,1.6,70,'C'),(2500,7000,240,6.,500,'D')):
        I=np.where(~drop&(area>40)&(D>=lo)&(D<hi)&~(fl>13))[0]; G_=collections.defaultdict(list)
        for i in I: G_[(int(C[i,0]//cell),int(C[i,1]//cell),min(3,int(fl[i])//(3 if key=='C' else 6)))].append(i)
        for L in G_.values():
            u=shapely.union_all(shapely.buffer(g[L],s*.4,quad_segs=1,join_style='mitre')).buffer(-s*.4,join_style='mitre')
            for p in polys(u,90 if key=='C' else 260):
                sp=p.simplify(s); 
                if not sp.is_valid: sp=sp.buffer(0)
                for sp in polys(sp,80): sp=Polygon(sp.exterior,[k for k in sp.interiors if Polygon(k).area>hole]); out[key].append(dict(p=sp,f=int(round(np.average(fl[L],weights=area[L]))),n='',parts=[]))
    for i in np.where(~drop&(fl>13)&(D>=1350))[0]:
        r0=np.hypot(*warp0(np.array([[0.,0.]]))[0]) ; k=1. if D[i]<3300 else D[i]/((D[i]-3300)/.42+3300); P2=[]
        if ba['has_parts'][i]:
            for j in pt.query(g[i]):
                if parts[j].intersection(g[i]).area>.6*parts[j].area and parts[j].area>25*k*k: P2.append((parts[j],(pa['min_height'][j] or 0)*k,(pa['height'][j] or (pa['num_floors'][j] or 0)*3.4)*k))
        for p in polys(g[i],60*k*k): out['C'].append(dict(p=p.simplify(1.),f=int(max(3,fl[i]*k)),n=nm[i],tower=1,k=k,parts=[x for x in P2 if x[2]>x[1]+2]))
    # trees in every park that can be seen, thinner with distance; street trees
    tr=[]; far=[(q,n) for q,n in parks if q.centroid.distance(Point(0,0))<5200 and q.area>1800]; far.append((ret.difference(sq),'Retiro'))
    def scatter(q,n,ok,r=R):
        x0,y0,x1,y1=q.bounds; o=[]; k=0; shapely.prepare(q)
        while len(o)<n and k<12: p=np.c_[r.uniform(x0,x1,n*2),r.uniform(y0,y1,n*2)]; m=shapely.contains_xy(q,p[:,0],p[:,1])&ok(p); o+=list(p[m]); k+=1
        return o[:n]
    bt=allb.buffer(1.8); shapely.prepare(bt); pg=paths.buffer(1.1); shapely.prepare(pg); lb=lk.buffer(3.5); shapely.prepare(lb); inner=greens.buffer(-1.2)
    parkt=scatter(inner,3300,lambda p:~shapely.contains_xy(bt,p[:,0],p[:,1])&~shapely.contains_xy(pg,p[:,0],p[:,1])&~shapely.contains_xy(lb,p[:,0],p[:,1])&~((p[:,0]<62)&(p[:,1]>-44)&(p[:,1]<0)))
    # keep them apart
    keep=[]; tk=set()
    for p in parkt:
        k=(int(p[0]//4.2),int(p[1]//4.2)); 
        if k in tk: continue
        tk.add(k); keep.append((round(float(p[0]),1),round(float(p[1]),1)))
    farT=[]; fgreen=[]
    for q,n in far:
        q=q.difference(sq) if q.intersects(sq) else q
        if q.area<1500: continue
        d=q.centroid.distance(Point(0,0)); fgreen+=polys(q.simplify(3 if d<1500 else 10),1200); farT+=scatter(q,int(min(q.area/(75 if d<1600 else 230 if d<3000 else 700),2600 if 'Retiro' in n else 700)),lambda p:np.ones(len(p),bool))
    st=[]; cb=cw.buffer(.7); shapely.prepare(cb); shapely.prepare(greens); taken=cKDTree(np.array(keep)); spots=[]; pr=R
    def alongs(q,off,step):
        L=q.offset_curve(off); 
        for l in shapely.get_parts(L):
            if l.length<step: continue
            for s in np.arange(step*.5,l.length,step): a=l.interpolate(s); b_=l.interpolate(min(s+.5,l.length)); yield a.x,a.y,math.degrees(math.atan2(b_.y-a.y,b_.x-a.x))
    for q,w,k,n in side:
        if k=='service': continue
        for sd in(1,-1):
            for x,y,a in alongs(q,sd*(w+1.15),10.5):
                if abs(x)<EXT-4 and abs(y)<EXT-4 and not shapely.contains_xy(cb,x,y) and not shapely.contains_xy(bt,x,y) and not corr.contains(Point(x,y)) and not plot.buffer(3).contains(Point(x,y)): st.append((round(x,1),round(y,1)))
        if k in('residential','unclassified','living_street','tertiary'):
            for x,y,a in alongs(q,w-1.05,5.7):
                p=Point(x,y)
                if p.distance(Point(0,0))<360 and not corr.buffer(5).contains(p) and pr.random()<.72 and not shapely.contains_xy(bt,x,y): 
                    if sum(1 for u in side if u[0].distance(p)<u[1]-.4)>1: continue
                    spots.append((round(x,2),round(y,2),round(a,1)))
    def thin(L,d):
        o=[]; G_={}
        for p in L:
            k=(int(p[0]//d),int(p[1]//d))
            if any(math.hypot(p[0]-u[0],p[1]-u[1])<d for a in(-1,0,1) for b in(-1,0,1) for u in G_.get((k[0]+a,k[1]+b),())): continue
            G_.setdefault(k,[]).append(p); o.append(p)
        return o
    st=thin(st,6.5); spots=thin(spots,5.2); bl=[]
    for q in blvd:
        for off in(-9.5,9.5): bl+=[(round(x,1),round(y,1)) for x,y,a in alongs(q,off,9.)]
    bl=[p for p in thin(bl,7.) if not(abs(p[0])<EXT and abs(p[1])<EXT and shapely.contains_xy(cb,*p)) and not shapely.contains_xy(bt,*p)]
    # three walks through the park on its real paths
    J=shapely.line_merge(shapely.union_all([q for q,w in walk if q.distance(Point(60,-60))<330])); rt=sorted([l for l in shapely.get_parts(J) if 60<l.length<400],key=lambda l:l.distance(Point(40,-45))+.0*l.length)[:9]; walkers=[[(round(x,1),round(y,1)) for x,y in l.simplify(.8).coords] for l in rt]
    cibf=np.array([-374.,0.]); XY={k:warp(np.array([T.transform(*v)])-[GX,GY])[0].tolist() for k,v in dict(telefonica=(-3.70165,40.42025),almudena=(-3.71455,40.41568),sanfrancisco=(-3.71435,40.41035),realpal=(-3.71425,40.41795),monumento=(-3.68262,40.41737),colon=(-3.68990,40.42505),cristal=(-3.68205,40.41360)).items()}; print(XY)
    print({k:len(v) for k,v in out.items()},'trees',len(keep),len(farT),len(st),len(bl),'parked',len(spots),'walks',[len(w) for w in walkers],'Cibeles',np.round(cibf)); print({k:[(v['name'][:22],np.round(v['poly'].centroid.coords[0]).tolist(),v['h']) for v in L][:3] for k,L in LMK.items()})
    pickle.dump(dict(b=out,cw=cw,pave=pave,grass=grass,sand=greens.difference(lk),lake=lk,paths=paths,park=keep,fart=farT,fgreen=fgreen,street=st,blvd=bl,spots=spots,walkers=walkers,lm=LMK,xy=XY,side=[(q,w,k) for q,w,k,n in side],allb=allb,est=est_,cib=cibf.tolist(),ext=EXT,ret=ret),open(OUT,'wb'))
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(14,14))
    def dr(q,**k):
        for p in shapely.get_parts(q):
            if p.geom_type=='Polygon':
                ax.fill(*np.array(p.exterior.coords).T,**k)
                for h_ in p.interiors: ax.fill(*np.array(h_.coords).T,fc='w',ec='none')
    ax.set_facecolor('#555')
    for q in shapely.get_parts(pave): p=shapely.get_parts(shapely.constrained_delaunay_triangles(q)); [ax.fill(*np.array(t_.exterior.coords).T,fc='#d8d4ca',ec='none') for t_ in p]
    for q in shapely.get_parts(shapely.constrained_delaunay_triangles(grass)): ax.fill(*np.array(q.exterior.coords).T,fc='#8fae6a',ec='none')
    dr(lk,fc='#6aa',ec='none')
    for k in'AB':
        for q in out[k]: ax.fill(*np.array(q['p'].exterior.coords).T,fc=plt.cm.OrRd(.2+q['f']/14),ec='k',lw=.3); [ax.fill(*np.array(h_.coords).T,fc='#ccc',ec='k',lw=.2) for h_ in q['p'].interiors]
    ax.scatter(*np.array(keep).T,s=3,c='g'); ax.scatter(*np.array(st).T,s=3,c='lime'); ax.scatter(*np.array(bl).T,s=3,c='c'); ax.scatter(*np.array(spots)[:,:2].T,s=2,c='b'); [ax.plot(*np.array(w).T,'m-') for w in walkers]
    ax.fill([22,52,52,22],[23,23,45,45],fc='m'); ax.add_patch(plt.Circle((0,0),31,fc='none',ec='r')); L=450; ax.set_xlim(-L,L); ax.set_ylim(-L,L); ax.set_aspect('equal'); plt.tight_layout(); plt.savefig(OUT.replace('.pkl','.png'),dpi=100)
