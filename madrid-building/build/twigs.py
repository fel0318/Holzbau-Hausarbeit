"""Foliage atlas (2x2 branch clusters, colour+alpha and normals) rendered from the Poly Haven jacaranda (CC0). usage: twigs.py <cache> <out>"""
import bpy,numpy as np,os,sys,json,urllib.request; from mathutils import Vector,Matrix; from PIL import Image; from scipy import ndimage as nd
C,OUT=sys.argv[1:3]; K='jacaranda_tree'; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(f'{C}/m/{K}/{K}.gltf')); ob=[o for o in bpy.data.objects if o.type=='MESH'][0]; me=ob.data; n=len(me.vertices); V=np.empty(n*3,'f'); me.vertices.foreach_get('co',V); V=V.reshape(-1,3)@np.array(ob.matrix_world.to_3x3()).T+np.array(ob.matrix_world.translation)
me.calc_loop_triangles(); T=np.empty(len(me.loop_triangles)*3,'i'); me.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3); L=np.empty(len(T)*3,'i'); me.loop_triangles.foreach_get('loops',L); mi=np.empty(len(T),'i'); me.loop_triangles.foreach_get('material_index',mi); uv=np.empty(len(me.loops)*2,'f'); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)[L].reshape(-1,3,2); names=[m.name for m in me.materials]; mats=list(me.materials); print(names,len(T),V.min(0),V.max(0)); ce=V[T].mean(1); leaf=np.array(['lea' in names[i] for i in mi]); lc=ce[leaf]; c0=V.mean(0)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.render.film_transparent=True; sc.view_settings.view_transform='Raw'; sc.render.resolution_x=sc.render.resolution_y=512; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.image_settings.color_depth='16'; sc.cycles.use_denoising=False; sc.cycles.transparent_max_bounces=32
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; R=.80; R_=.75; cam.ortho_scale=2*R; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
for o in list(bpy.data.objects):
    if o.type=='MESH': bpy.data.objects.remove(o)
def img(p,cs): i=bpy.data.images.load(os.path.abspath(p)); i.colorspace_settings.name=cs; return i
al_=f'{C}/t/{K}_alpha.png'
if not os.path.exists(al_):
    f=json.load(urllib.request.urlopen(urllib.request.Request('https://api.polyhaven.com/files/'+K,headers={'User-Agent':'building-viewer'}))); print([k for k in f]); q=next(k for k in f if 'alpha' in k.lower()); open(al_,'wb').write(urllib.request.urlopen(urllib.request.Request((f[q]['1k'].get('png') or f[q]['1k']['jpg'])['url'],headers={'User-Agent':'building-viewer'})).read())
SW=[]
for m in mats:
    part=m.name.split('_')[-1]; nt=m.node_tree; nt.nodes.clear(); N_=nt.nodes.new; em=N_('ShaderNodeEmission'); t=N_('ShaderNodeTexImage'); t.image=img(f'{C}/m/{K}/textures/{K}_{part}_diff_1k.jpg','sRGB'); o=N_('ShaderNodeOutputMaterial'); g=N_('ShaderNodeNewGeometry'); vm=N_('ShaderNodeVectorTransform'); vm.vector_type='NORMAL'; vm.convert_from='WORLD'; vm.convert_to='CAMERA'; nt.links.new(g.outputs['Normal'],vm.inputs[0]); ma=N_('ShaderNodeVectorMath'); ma.operation='MULTIPLY_ADD'; ma.inputs[1].default_value=(.5,.5,-.5); ma.inputs[2].default_value=(.5,.5,.5); nt.links.new(vm.outputs[0],ma.inputs[0]); tr=N_('ShaderNodeBsdfTransparent'); mx=N_('ShaderNodeMixShader'); mx.inputs[0].default_value=1
    if part=='leaves': ta=N_('ShaderNodeTexImage'); ta.image=img(al_,'Non-Color'); nt.links.new(ta.outputs[0],mx.inputs[0])
    nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(em.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0])
    ao=N_('ShaderNodeAmbientOcclusion'); ao.samples=16; ao.inputs['Distance'].default_value=.45; pw=N_('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=1.5; nt.links.new(ao.outputs['AO'],pw.inputs[0]); mu=N_('ShaderNodeVectorMath'); mu.operation='SCALE'; nt.links.new(t.outputs[0],mu.inputs[0]); nt.links.new(pw.outputs[0],mu.inputs['Scale']); SW.append((nt,em,mu.outputs[0],ma.outputs[0]))
rng=np.random.default_rng(4); A=np.zeros((1024,1024,4)); N=np.zeros((1024,1024,3)); k=0; tries=0; top=np.quantile(lc[:,2],.35)
while k<4 and tries<40:
    tries+=1; p=lc[rng.integers(len(lc))]; d=p-c0; d[2]*=.6; d/=np.linalg.norm(d)
    if p[2]<top or ((np.linalg.norm(lc-(p+d*1.1),axis=1)<R_).sum()>1700): continue
    ctr=p-d*.35; m=np.linalg.norm(ce-ctr,axis=1)<R_; 
    if (m&leaf).sum()<3500: continue
    F=T[m]; u,inv=np.unique(F,return_inverse=True); M=bpy.data.meshes.new('q'); M.from_pydata([tuple(v) for v in V[u]],[],[tuple(f) for f in inv.reshape(-1,3).tolist()]); l=M.uv_layers.new(); l.data.foreach_set('uv',uv[m].ravel()); [M.materials.append(x) for x in mats]; M.polygons.foreach_set('material_index',mi[m]); M.update(); o=bpy.data.objects.new('q',M); sc.collection.objects.link(o)
    side=np.cross(d,[0,0,1.]); side/=np.linalg.norm(side); view=np.cross(side,d); view=view/np.linalg.norm(view)   # look down on the branch, tip pointing up in the picture
    ctr=Vector(ctr); R3=Matrix((Vector(side),Vector(d),Vector(view))).transposed(); co.matrix_world=Matrix.Translation(ctr+Vector(view)*6)@R3.to_4x4()
    y,x=divmod(k,2)
    for which in(0,1):
        for nt,em,src,nn in SW:
            [nt.links.remove(q) for q in list(em.inputs[0].links)]; s=src if which==0 else nn
            if s: nt.links.new(s,em.inputs[0])
        sc.render.filepath='/tmp/claude-0/s/020609065142/scratchpad/work/tw.png'; bpy.ops.render.render(write_still=True); i_=bpy.data.images.load(sc.render.filepath,check_existing=False); i_.colorspace_settings.name='Non-Color'; a=np.empty(512*512*4,'f'); i_.pixels.foreach_get(a); a=a.reshape(512,512,4)[::-1].astype(float); bpy.data.images.remove(i_)
        if which==0: A[y*512:(y+1)*512,x*512:(x+1)*512]=a
        else: N[y*512:(y+1)*512,x*512:(x+1)*512]=a[...,:3]
    print(k,'tris',int(m.sum()),'cover',round(float(A[y*512:(y+1)*512,x*512:(x+1)*512,3].mean()),3)); bpy.data.objects.remove(o); k+=1
a=A[...,3]; rgb=A[...,:3]; ix=nd.distance_transform_edt(a<.6,return_distances=False,return_indices=True); rgb=rgb[ix[0],ix[1]]; N=N[ix[0],ix[1]]; print('mean linear',rgb[a>.6].mean(0))
rgb=rgb*(.105/ (rgb[a>.6].mean(0)@np.array([.2126,.7152,.0722]))); s=np.where(rgb<=.0031308,rgb*12.92,1.055*np.clip(rgb,0,None)**(1/2.4)-.055); Image.fromarray((np.dstack([s,a]).clip(0,1)*255).astype('u1')).save(f'{OUT}/x_leaf.webp',quality=84,method=6); Image.fromarray((N.clip(0,1)*255).astype('u1')).save(f'{OUT}/x_leaf_n.webp',quality=80,method=6)
