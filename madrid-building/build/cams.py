"""Start viewpoints: move each room camera to the nearest spot with room to breathe and a clear first look. Writes rooms into <dir>/<level>.json."""
import sys,json,math,os; import numpy as np; from scipy import ndimage; import levels2 as L2
D=sys.argv[1]; S=20; NX,NY=30*S,22*S
def raster(s,z0,z1,skip=()):
    g=np.zeros((NX,NY),bool)
    for (m,_),(V,N,uv,c,F,l) in s.merged().items():
        mat,lay=m.split('@')
        if mat in skip or lay=='ceil': continue
        T=np.r_[F[:,[0,1,2]],F[:,[0,2,3]]] if F.shape[1]==4 else F; P=V[T]; k=(P[:,:,2].max(1)>z0)&(P[:,:,2].min(1)<z1); P=P[k]
        if not len(P): continue
        n=int(min(400,np.ceil(np.linalg.norm(P-np.roll(P,1,1),axis=2).max()*S*1.3)))
        L=np.linalg.norm(P-np.roll(P,1,1),axis=2).max(1)
        for lo,hi in((0,.1),(.1,.4),(.4,1.5),(1.5,60)):
            q=P[(L>=lo)&(L<hi)]
            if not len(q): continue
            r=int(np.ceil(min(hi,30)*S*1.2))+1; u=[(a/r,b/r) for a in range(r+1) for b in range(r+1-a)] if r<40 else [(a/r,b) for a in range(r+1) for b in(0,.5,1) if a/r+b<=1.001]+[(b,a/r) for a in range(r+1) for b in(0,.5) if a/r+b<=1]+[(a/r,1-a/r) for a in range(r+1)]
            for a,b in u:
                p=q[:,0]+(q[:,1]-q[:,0])*a+(q[:,2]-q[:,0])*b; o=(p[:,2]>z0)&(p[:,2]<z1); i=(p[o,0]*S).astype(int); j=(p[o,1]*S).astype(int); w=(i>=0)&(j>=0)&(i<NX)&(j<NY); g[i[w],j[w]]=True
    return g
for k,f in L2.ALL.items():
    p=f'{D}/{k}.json'
    if not os.path.exists(p) or (len(sys.argv)>2 and k not in sys.argv[2:]): continue
    s=f(); low=ndimage.distance_transform_edt(~raster(s,.3,1.5))/S; eye=ndimage.distance_transform_edt(~raster(s,1.15,2.1,('curtain',)))/S; J=json.load(open(p)); out=[]
    for r in s.rooms:
        x0,y0,x1,y1=r['rect']; cx,cy,cz=r['cam']; lx,ly,lz=r['look']; X,Y=np.meshgrid(np.arange(x0+.35,x1-.35,.15),np.arange(y0+.35 if y1-y0>1.5 else y0+.5,y1-.35 if y1-y0>1.5 else y1-.4,.15),indexing='ij'); X=X.ravel();Y=Y.ravel()
        at_=lambda g,x,y: g[np.clip((x*S).astype(int),0,NX-1),np.clip((y*S).astype(int),0,NY-1)]
        c=np.hypot(X-cx,Y-cy)*.55; e=at_(eye,X,Y); lo=at_(low,X,Y); c+=np.maximum(0,.7-e)*7+np.maximum(0,.3-lo)*14; a0=np.arctan2(ly-Y,lx-X)
        for da in(-.6,-.35,-.15,0,.15,.35,.6):
            hit=np.zeros(len(X),bool)   # first thing in the way counts, the nearer the worse; thin doors are not missed
            for t in np.arange(.2,2.8,.1): h_=(at_(eye,X+t*np.cos(a0+da),Y+t*np.sin(a0+da))<.07)&~hit; hit|=h_; c+=h_*(1.6/t)*(1.0-.6*abs(da))
        c+=np.maximum(0,2.2-np.hypot(X-lx,Y-ly))*2; i=c.argmin(); n=[round(float(X[i]),2),round(float(Y[i]),2),cz]
        if math.hypot(n[0]-cx,n[1]-cy)>.4 or at_(low,np.array([cx]),np.array([cy]))[0]<.29:   # also when the start is too tight to walk from
             out.append((r['id'],[cx,cy],n[:2],round(float(at_(eye,np.array([cx]),np.array([cy]))[0]),2)))
        else: n=[cx,cy,cz]
        r['cam']=n
    J['rooms']=s.rooms; J['doors']=s.doors; json.dump(J,open(p,'w'),separators=(',',':'),ensure_ascii=False); print(k,out)
