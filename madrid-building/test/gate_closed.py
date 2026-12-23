"""Look at the gate from thousands of directions: nobody may ever see the back of a face (that would be a hole on the page).
usage: gate_closed.py   (GATE=path to gate.npz)"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../build'))
from gate import *; from mathutils.bvhtree import BVHTree; from mathutils import Vector; from collections import Counter
B=Bucket(); gate(B); V=[];F=[];Ma=[];o=0
for (m,_),v in B.merged().items():
    if m=='inscr': continue
    V.append(v[0]);F.append(v[4]+o);o+=len(v[0]);Ma+=[m]*len(v[4])
V=np.concatenate(V);F=np.concatenate(F); T=BVHTree.FromPolygons(V.tolist(),F.tolist()); R=np.random.default_rng(4); hits=back=0; C=Counter(); n=int(os.environ.get('N',220000)); c=V[F].mean(1); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12
for i in range(n):
    # eye: anywhere a visitor can fly to, or standing under the arches; target: a random face
    if i%4: a=R.uniform(0,TAU); q=np.array([math.cos(a)*R.uniform(24,60),math.sin(a)*R.uniform(8,50),R.uniform(1.2,45)])
    else: k=OPS[R.integers(5)]; q=np.array([k[0]+R.uniform(-.45,.45)*k[1],R.uniform(-6,6),R.uniform(1,4.5)])
    d=c[R.integers(len(c))]-q; h=T.ray_cast(Vector(q),Vector(d).normalized())
    if h[0] is None: continue
    hits+=1; dn=d/np.linalg.norm(d)
    if fn[h[2]]@dn>.02:
        # two solids that share a plane: the front face lies within 3 mm, so nothing is open
        k=T.find_nearest_range(h[0],.004); 
        if any(fn[j[2]]@dn<0 for j in k): continue
        back+=1; C[(Ma[h[2]],)+tuple(float(round(abs(q),1)) for q in h[0])]+=1
print(f'{hits} looks, {back} at the back of a face'); print(C.most_common(14)); sys.exit(back>hits*2e-4)
