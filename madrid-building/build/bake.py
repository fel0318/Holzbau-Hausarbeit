"""Bake GI for one storey with Cycles: day (sky + sun bounce) and lamps, lightmap for flat surfaces, vertex light for objects."""
import sys,os,time; from prev import *; import levels2 as L2; from PIL import Image; from scipy import ndimage
K=sys.argv[1]; OUT=sys.argv[2]; Q=float(sys.argv[3]) if len(sys.argv)>3 else 1.; os.makedirs(OUT,exist_ok=True); t0=time.time()
Z=dict(s1=-4,p0=0,p1=5,ra=16.2,rb=12.6,p7=27,p8=30.8)[K]; CLR=dict(s1=3.4,p0=4.4,p1=3.4,ra=3.1,rb=3.1,p7=3.3,p8=9)[K]; STO=dict(s1=4,p0=5,p1=4,ra=3.6,rb=3.6,p7=3.8,p8=0)[K]
ALB=dict(wall='#eee9df',wallx='#6f7a6d',wallk='#c9d6d3',wallc='#2a2428',ceiling='#f4f1ea',floor='#a47c55',floor_k='#cfc6b6',floor_h='#d8d0c2',floor_cafe='#b59b7c',marble='#e6e3dd',marble_l='#d9d2c4',marble_d='#1d1d1f',hydraulic='#b9b3a5',tile='#dfe3df',stone='#d9cdb6',stone2='#c9bda8',stone2f='#c9bda8',granite='#a8a49c',travertine='#d3c5ad',carpet='#4a3c3a',deck='#a08c74',deck2='#ab8a67',soffit='#e9e2d4',concrete='#a9a7a2',epoxy='#8b8e90',counter='#e4dfd5',cab='#9a978c',wood='#6b4a30',oakp='#b98f5f',teak='#a5794a',linen='#f3efe7',cloth='#ffffff',fab_sofa='#cfc6b6',fab_a='#55645a',fab_b='#a4582f',fab_c='#8a6a4c',leatherc='#6a3d22',leather='#ffffff',rug='#c4b79f',rug2='#cbb9a4',bronze='#4a3a2a',brass='#b08d57',pooltile='#7fb6bd',rubberm='#454545',rubberc='#4d7f8f',foliage='#ffffff',k_leaf='#3f6132',k_pot='#6d6258',k_brown='#6b4a35',k_paisley='#8a7a60',k_frame='#5a3a24',k_ffab='#7a6a58',k_fringe='#8a6a4a',solar='#0e1626',awn='#e9dfc9',curtain='#f6f1e6',emis='#ffe8c4',rattan='#b48a58',carp='#ffffff',screen='#224466',tv='#0a0a0a',cinema='#1c2430',art='#a08c74',k_flower='#b05a6a',black='#111111')
for k,v in ALB.items(): BASE[k]=(v,.8,0)
# scanned materials: the light bounces off the measured mean colour of each scan (times its tint)
TX=os.environ['TEX']; NEU={'wall':'#f3efe6','wallx':'#8c9284','wallk':'#cfdad6','ceiling':'#f7f4ee','fab_sofa':'#d8cfbf','fab_a':'#46574c','fab_b':'#a4693f','fab_c':'#8b6c50','leatherc':'#7a4627','rug':'#cfc1a8','carpet':'#5b4844','epoxy':'#a6a9ab'}
def mean(f): a=np.asarray(Image.open(f'{TX}/{f}.webp').convert('RGB').resize((64,64)),float)/255; return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).reshape(-1,3).mean(0)
def srgb(c): c=np.clip(c,0,1); c=np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055); return '#%02x%02x%02x'%tuple(int(v*255+.5) for v in c)
for k,(f,t) in dict(floor=('x_oakh','#ffffff'),stone=('x_ashlar','#fffaf0'),granite=('x_slabs','#ffffff'),concrete=('x_concrete','#ffffff'),deck=('x_oak','#d2ac8c'),deck2=('x_oak','#c99b73'),wood=('x_walnut','#ffffff'),oakp=('x_oakp','#ffffff'),teak=('x_teak','#ffffff')).items(): BASE[k]=(srgb(mean(f)*np.array(hexc(t))),.8,0)
for k,v in NEU.items(): BASE[k]=(v,.8,0)
import glob
for f in glob.glob(TX+'/m_*.webp'):
    n=os.path.basename(f)[:-5]
    if not n.endswith(('_n','_r')): BASE[n]=(srgb(mean(n)),.8,0)
BASE['m_tree']=(srgb(mean('x_leaf')*1.6),.8,0)
SKIP={'glass','glassy','water','water2','carglass','mirror'}; SEMI={'m_tree':.6,'curtain':.55,'emis':.5,'awn':.25,'rattan':.3}
s=L2.ALL[K]()
# ---- pack charts
ch=np.array(s.charts,float); PAD=3; SZ=2048 if K in('ra','rb','p7','p0','p1','s1') else 1024
def pack(d):
    wh=np.ceil(ch*d).astype(int)+2*PAD; rot=wh[:,1]>wh[:,0]; w=np.where(rot,wh[:,1],wh[:,0]); h=np.where(rot,wh[:,0],wh[:,1]); o=np.argsort(-h); x=y=row=0; P=np.zeros((len(ch),2),int)
    for i in o:
        if w[i]>SZ: return None
        if x+w[i]>SZ: x=0; y+=row; row=0
        if y+h[i]>SZ: return None
        P[i]=(x,y); x+=w[i]; row=max(row,h[i])
    return P,rot
d=60.
while pack(d) is None: d*=.985
P,rot=pack(d); print(K,'density px/m',round(d,1),'charts',len(ch))
def lmuv(l):
    i=l[:,2].astype(int); a=l[:,:2]*d+PAD; a=np.where(rot[i][:,None],a[:,::-1],a); return (P[i]+a)/SZ
# ---- tessellate big faces that are lit per vertex
def tess(V,N,uv,c,F,Lm=.7,Amin=.03):
    V,N,uv,c=[list(map(tuple,x)) if False else x for x in(V,N,uv,c)]
    for _ in range(9):
        e=np.stack([np.linalg.norm(V[F[:,(k+1)%3]]-V[F[:,k]],axis=1) for k in range(3)],1); ar=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)/2; k=e.argmax(1); m=(e.max(1)>Lm)&(ar>Amin)
        if not m.any(): break
        f=F[m]; kk=k[m]; i=np.arange(len(f)); a,b,g=f[i,kk],f[i,(kk+1)%3],f[i,(kk+2)%3]; key=np.sort(np.c_[a,b],1); u,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); n0=len(V)
        V=np.r_[V,(V[u[:,0]]+V[u[:,1]])/2]; nn=N[u[:,0]]+N[u[:,1]]; N=np.r_[N,nn/(np.linalg.norm(nn,axis=1,keepdims=True)+1e-9)]; uv=np.r_[uv,(uv[u[:,0]]+uv[u[:,1]])/2]; c=np.r_[c,(c[u[:,0]]+c[u[:,1]])/2]; M=inv+n0
        F=np.r_[F[~m],np.c_[a,M,g],np.c_[M,b,g]]
    return V,N,uv,c,F
prims=[]
for (m,lm),(V,N,uv,c,F,l) in s.merged().items():
    mat_,layer=m.split('@')
    if lm: prims.append(dict(mat=mat_,layer=layer,V=V,N=N,uv=uv,col=c,F=F,lm=lmuv(l)))
    else:
        if mat_ not in SKIP and mat_ not in('pooltile','curtain'): N,F,nf=fixflip(V,N,F); print(K,mat_,'turned',nf) if nf[0] or nf[1] else None
        if mat_ not in SKIP: V,N,uv,c,F=tess(V,N,uv,c,F,.9 if layer=='shell' else .34 if mat_.startswith(('fab','linen','leather','rug','cloth')) else .5,.03 if layer=='shell' else .012)
        prims.append(dict(mat=mat_,layer=layer,V=V,N=N,uv=uv,col=c,F=F,lm=None))
# ---- blender scene
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.max_bounces=6; sc.cycles.diffuse_bounces=6; sc.cycles.use_light_tree=True; sc.cycles.sample_clamp_indirect=4; sc.cycles.caustics_reflective=False; sc.cycles.caustics_refractive=False
img=bpy.data.images.new('lm',SZ,SZ,float_buffer=True); mats={}
def bmat(n):
    if n in mats: return mats[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); D=nt.nodes.new('ShaderNodeBsdfDiffuse'); at=nt.nodes.new('ShaderNodeVertexColor'); at.layer_name='Col'; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[6].default_value=(*hexc(BASE.get(n,('#cccccc',))[0]),1)
    nt.links.new(at.outputs[0],mx.inputs[7]); nt.links.new(mx.outputs[2],D.inputs[0]); out=D
    if n in SEMI: T=nt.nodes.new('ShaderNodeBsdfTransparent'); X=nt.nodes.new('ShaderNodeMixShader'); X.inputs[0].default_value=SEMI[n]; nt.links.new(D.outputs[0],X.inputs[1]); nt.links.new(T.outputs[0],X.inputs[2]); out=X
    nt.links.new(out.outputs[0],o.inputs[0]); ti=nt.nodes.new('ShaderNodeTexImage'); ti.image=img; nt.nodes.active=ti; mats[n]=m; return m
def join(name,ps,shrink=0):
    V=[];N=[];C=[];F=[];U=[];mi=[];o=0; ms=[]
    for p in ps:
        v,n,c,f=p['V'],p['N'],p['col'],p['F']
        if shrink: T=v[f]; ce=T.mean(1,keepdims=True); T=ce+(T-ce)*(1-shrink); fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12; v=(T+fn[:,None]*.0015).reshape(-1,3); n=n[f].reshape(-1,3); c=c[f].reshape(-1,3); f=np.arange(len(v)).reshape(-1,3)
        if p['mat'] not in ms: ms.append(p['mat'])
        V.append(v);N.append(n);C.append(c);F.append(f+o);mi.append(np.full(len(f),ms.index(p['mat'])));o+=len(v)
        if p['lm'] is not None: U.append(p['lm'][p['F']].reshape(-1,2))
    V,N,C,F,mi=map(np.concatenate,(V,N,C,F,mi)); me=tomesh(name,V,N,None,C,F)
    for m in ms: me.materials.append(bmat(m))
    me.polygons.foreach_set('material_index',mi.astype('i'))
    if U and not shrink: ul=me.uv_layers.new(name='LM'); ul.data.foreach_set('uv',np.concatenate(U).astype('f').ravel()); ul.active=True
    ob=bpy.data.objects.new(name,me); sc.collection.objects.link(ob); return ob
LMp=[p for p in prims if p['lm'] is not None]; VX=[p for p in prims if p['lm'] is None and p['mat'] not in SKIP]
olm=join('LM',LMp) if LMp else None; ovx=join('VX',VX); opx=join('PX',VX,.22); ca=opx.data.color_attributes.new('L','FLOAT_COLOR','CORNER'); opx.data.color_attributes.active_color=ca
# surroundings: storey above, storeys below, street
def blocker(z,h,inset=-.1,name='blk',col='stone',holes=()):
    t=Bucket(); t.poly(col,L2.fp(inset)[:-1]+[(inset,22.)],z,h); me_=t.merged(); 
    for (m,_),(V,N,uv,c,F,l) in me_.items(): o=bpy.data.objects.new(name,tomesh(name,V,N,None,c,F)); o.data.materials.append(bmat(m)); sc.collection.objects.link(o)
if K not in('p8',): blocker(STO-.38 if K!='s1' else 3.5,.36); blocker(STO+3.0,.4) if K in('ra','rb','p1') else None
if K not in('s1',): blocker(-.5-.35 if K!='p0' else -.6,.3,4.2 if K=='p8' else .3)
g=bpy.data.meshes.new('g'); g.from_pydata([(-300,-300,-Z-.02),(300,-300,-Z-.02),(300,300,-Z-.02),(-300,300,-Z-.02)],[],[(0,1,2,3)]) ; go=bpy.data.objects.new('g',g); 
gc=g.color_attributes.new('Col','FLOAT_COLOR','POINT'); gc.data.foreach_set('color',np.ones(16,'f')); g.materials.append(bmat('granite')); 
if K!='s1' : sc.collection.objects.link(go)
from mathutils import Vector
sun=bpy.data.lights.new('sun','SUN'); sun.energy=7.6; sun.color=(1,.863,.694); sun.angle=.01; so=bpy.data.objects.new('sun',sun); so.rotation_euler=(-Vector((-.605,-.508,.613))).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(so)
lamps=[]
for i,l in enumerate(s.lights):
    a=bpy.data.lights.new('l','SPOT' if l['kind']=='s' else 'POINT'); a.energy=l['pw']*(2.2 if l['kind']=='s' else 1.); a.color=l['col']; a.shadow_soft_size=min(l['size'],.35); 
    if l['kind']=='s': a.spot_size=2.1; a.spot_blend=.8
    o=bpy.data.objects.new('l',a); o.location=l['p']; sc.collection.objects.link(o); lamps.append(o)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background'] if 'Background' in nt.nodes else nt.nodes.new('ShaderNodeBackground')
SK=np.load(os.environ['SKY']).astype('f4'); SK=SK[::-1,:,:3]; im_=bpy.data.images.new('sky',SK.shape[1],SK.shape[0],float_buffer=True); im_.pixels.foreach_set(np.dstack([SK,np.ones(SK.shape[:2],'f4')]).ravel()); env=nt.nodes.new('ShaderNodeTexEnvironment'); env.image=im_; nt.links.new(env.outputs[0],bg.inputs[0])
def bake(ob,target,flt,spp):
    sc.cycles.samples=max(8,int(spp*Q)); bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob; t=time.time()
    if target=='I': bpy.ops.object.bake(type='DIFFUSE',pass_filter=flt,margin=4,use_clear=True); a=np.empty(SZ*SZ*4,'f'); img.pixels.foreach_get(a); r=a.reshape(SZ,SZ,4)[:,:,:3].copy()
    else: bpy.ops.object.bake(type='DIFFUSE',pass_filter=flt,target='VERTEX_COLORS'); a=np.empty(len(ca.data)*4,'f'); ca.data.foreach_get('color',a); r=a.reshape(-1,4)[:,:3].copy()
    print(K,target,sorted(flt),'mean',r.mean(0).round(4),'t',round(time.time()-t,1),flush=True); return r
A={'DIRECT','INDIRECT'}; res={}
def passes(tag,sunon,skyon,lampon,flt,spp):
    so.hide_render=not sunon; bg.inputs[1].default_value=1. if skyon else 0.
    for l in lamps: l.hide_render=not lampon
    if olm: opx.hide_render=True; res[tag,'I']=bake(olm,'I',flt,spp); opx.hide_render=False
    res[tag,'V']=bake(opx,'V',flt,spp*1.6)
RE=os.environ.get('RE') and os.path.exists(f'{OUT}/{K}_raw.npz')   # RE=1: reuse the raw light of the last bake, only filter and write again
if not RE and K!='s1': passes('sun',1,0,0,{'INDIRECT'},56); passes('sky',0,1,0,A,72)
if not RE: passes('lamp',0,0,1,A,48)
out={}
for t in('I','V'):
    if ('lamp',t) not in res: continue
    z=np.zeros_like(res['lamp',t]); out['d',t]=res.get(('sun',t),z)+res.get(('sky',t),z); out['l',t]=res['lamp',t]
if RE: z=np.load(f'{OUT}/{K}_raw.npz'); out={tuple(k.split('_')):z[k].astype('f4') for k in z}
MAX=dict(d=2.4,l=1.2)
if not RE: np.savez(f'{OUT}/{K}_raw.npz',**{a+'_'+b:v.astype('f2') for (a,b),v in out.items()})
# mask of used texels, denoise inside charts
if olm:
    ids=np.full((SZ,SZ),-1); 
    for i,(x,y) in enumerate(P): a,b=np.ceil(ch[i]*d).astype(int)+2*PAD; a,b=(b,a) if rot[i] else (a,b); ids[y:y+b,x:x+a]=i
    from denoise import den,valid; okm=valid(out['d','I'],out['l','I'])
    for t in('d','l'):
        im=den(out[t,'I'],ids,okm); e=np.cbrt(np.clip(im/MAX[t],0,1)); Image.fromarray((e*255+rng.uniform(0,1,e.shape)).clip(0,255).astype('u1')).save(f'{OUT}/{K}_{t}.webp',quality=97,method=6)
# corners that sit inside another part are black and would smear over the whole face: lift them towards their neighbours on the same surface
from scipy.spatial import cKDTree
def lift(acc,V,N,inv):
    n=len(acc); P=np.zeros((n,3)); M=np.zeros((n,3)); P[inv]=V; M[inv]=N; k=min(24,n)
    if k<4: return acc
    d,i=cKDTree(P).query(P,k=k,distance_upper_bound=.7); ok=np.isfinite(d); i=np.where(ok,i,0); D=P[i]-P[:,None]
    ok&=((M[i]*M[:,None]).sum(2)>.8)&(np.abs((D*M[:,None]).sum(2))<.012+.12*np.where(np.isfinite(d),d,0)); L=np.where(ok,acc.mean(1)[i],np.nan)
    ref=np.nanpercentile(L,65,axis=1); w=ok/(np.where(np.isfinite(d),d,9)+.04); good=w*(L>=.6*ref[:,None]); good=np.nan_to_num(good); m=(acc[i]*good[...,None]).sum(1)/np.maximum(good.sum(1),1e-9)[:,None]
    l=acc.mean(1); t=np.clip((.62*ref-l)/(.35*ref+1e-6),0,1)[:,None]*(ok.sum(1)>3)[:,None]*(good.sum(1)>0)[:,None]; t=np.nan_to_num(t); return acc*(1-t)+m*.85*t
# back to vertices: average corners, then weld equal position+normal
gp=[]; o=0
for p in prims:
    q=dict(name=f"{p['layer']}|{p['mat']}|{'lm' if p['lm'] is not None else 'v'}",mat=p['mat'],V=p['V'],N=p['N'],uv=p['uv'],col=p['col'],F=p['F'])
    if p['lm'] is not None: q['uv1']=p['lm']
    elif p['mat'] not in SKIP:
        n=len(p['F'])*3; f=p['F'].ravel(); cus={}
        key=np.round(np.c_[p['V']*500,p['N']*6]).astype(int); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel()[f]; cnt=np.bincount(inv)
        for t,nm in(('d','_DAY'),('l','_LAMP')):
            x=np.clip(out[t,'V'][o:o+n],0,8); acc=np.zeros((len(cnt),3)); [np.add.at(acc[:,k],inv,x[:,k]) for k in range(3)]; acc/=np.maximum(cnt,1)[:,None]; 
            e=np.unique(np.sort(np.r_[np.c_[inv[0::3],inv[1::3]],np.c_[inv[1::3],inv[2::3]],np.c_[inv[2::3],inv[0::3]]],1),axis=0); nn=np.zeros((len(cnt),3)); nn[inv]=p['N'][f]; e=e[(e[:,0]!=e[:,1])&((nn[e[:,0]]*nn[e[:,1]]).sum(1)>.8)]
            for _ in range(3):
                q_=acc*1.5; w_=np.full(len(cnt),1.5); la=np.log(acc.mean(1)+.01); k_=np.exp(-((la[e[:,0]]-la[e[:,1]])/.6)**2)
                for i_,j_ in((0,1),(1,0)): np.add.at(w_,e[:,i_],k_); [np.add.at(q_[:,c_],e[:,i_],acc[e[:,j_],c_]*k_) for c_ in range(3)]
                acc=q_/w_[:,None]
            acc=lift(acc,p['V'][f],p['N'][f],inv)
            vv=np.zeros((len(p['V']),3)); vv[f]=acc[inv]; cus[nm]=np.cbrt(np.clip(vv/MAX[t],0,1))
        q['custom']=cus; o+=n
    gp.append(q)
write_glb(f'{OUT}/{K}.glb',gp,dict(max=MAX)); json.dump(dict(rooms=s.rooms,z=Z,clear=CLR,h=STO,lm=bool(olm),mirrors=[[round(float(v),3) for v in m] for m in s.mirrors],lights=[[*map(lambda v:round(float(v),2),l['p']),l['pw']] for l in s.lights]),open(f'{OUT}/{K}.json','w'),ensure_ascii=False)
print(K,'done',round(time.time()-t0,1),'tris',sum(len(p['F']) for p in gp),'MB',os.path.getsize(f'{OUT}/{K}.glb')/1e6)
