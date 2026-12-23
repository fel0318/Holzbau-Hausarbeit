"""Sculpture for the Puerta de Alcala from CC0 scans (Poly Haven): glTF -> decimated, closed stone meshes.
usage: gate_scans.py <cache with one folder per model> <out.npz>"""
import bpy,bmesh,sys,numpy as np
C,OUT=sys.argv[1:3]; D={}
# name: model, triangles, lowest height kept (cuts pedestals off), part names to keep
M=dict(lion=('lion_head',1700,.052,None),robe=('gothic_statue',6000,-1,None),shield=('kite_shield',500,-9,('body','trim')))
for k,(n,tris,zmin,keep) in M.items():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{C}/{n}/{n}.gltf'); bpy.context.view_layer.update(); VV=[];FF=[];o0=0
    for o in bpy.data.objects:
        if o.type!='MESH' or keep and not any(q in o.name for q in keep): continue
        bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
        if zmin>-1: bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<zmin],context='VERTS'); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0)
        me=bpy.data.meshes.new('q'); bm.to_mesh(me); q=bpy.data.objects.new('q',me); bpy.context.scene.collection.objects.link(q); t=tris if not keep else tris//2
        if len(me.polygons)>t: d=q.modifiers.new('d','DECIMATE'); d.ratio=t/sum(len(p.vertices)-2 for p in me.polygons); d.use_collapse_triangulate=True
        e=q.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); v=np.empty(len(e.vertices)*3); e.vertices.foreach_get('co',v); f=np.empty(len(e.loop_triangles)*3,int); e.loop_triangles.foreach_get('vertices',f); VV.append(v.reshape(-1,3)); FF.append(f.reshape(-1,3)+o0); o0+=len(e.vertices)
    V=np.concatenate(VV); F=np.concatenate(FF); lo,hi=V.min(0),V.max(0); V=(V-[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]])/(hi[2]-lo[2]); D[k+'V']=V.astype('f4'); D[k+'F']=F.astype('i4'); print(k,len(F),V.min(0).round(2),V.max(0).round(2))
np.savez_compressed(OUT,**D)
