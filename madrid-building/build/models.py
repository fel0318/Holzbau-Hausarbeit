"""Scanned furniture (Poly Haven, CC0): glTF -> decimated parts with intact UVs -> models.npz for furn.py.  usage: models.py <cache> <out.npz>"""
import bpy,sys,numpy as np,glob
CA,OUT=sys.argv[1:3]
# short: (model, triangles, {material key: page material}, objects to keep, rotation about z in degrees, seated on the floor)
M=dict(armc=('modern_arm_chair_01',4200,{'legs':'m_armclegs','pillow':'m_armcpillow'},None),lounge=('mid_century_lounge_chair',3600,{'':'m_lounge'},None),ctab=('coffee_table_round_01',2200,{'':'m_ctab'},None),
 pp1=('potted_plant_01',9500,{'leaves':'m_pp1leaf','pot':'m_pp1pot'},None),pp2=('potted_plant_02',6500,{'leaves':'m_pp2leaf','pot':'m_pp2pot'},None),pp4=('potted_plant_04',2600,{'':'m_pp4'},None),
 pach=('pachira_aquatica_01',9000,{'bark':'m_pachbark','leaves':'m_pachleaf'},('_d',)),pach2=('pachira_aquatica_01',6500,{'bark':'m_pachbark','leaves':'m_pachleaf'},('_c',)),cala=('calathea_orbifolia_01',2600,{'':'m_cala'},('_a',)),anth=('anthurium_botany_01',4200,{'':'m_anth'},('01_b',)),
 cabt=('modern_wooden_cabinet',4200,{'':'m_cabt'},None),chair=('outdoor_table_chair_set_01',1500,{'chair':'m_osetch','table':'m_osettb'},('chair_02',)),table=('outdoor_table_chair_set_01',1300,{'chair':'m_osetch','table':'m_osettb'},('_table',)),
 bust=('marble_bust_01',3800,{'':'m_bust'},None),bowl=('wooden_bowl_01',900,{'':'m_bowl'},None),pears=('food_pears_asian_01',1600,{'':'m_pears'},None),otto=('Ottoman_01',2400,{'':'m_otto'},None),
 v1=('ceramic_vase_01',1100,{'':'m_v1'},None),v2=('ceramic_vase_02',1100,{'':'m_v2'},None),v3=('ceramic_vase_03',1100,{'':'m_v3'},None),v4=('ceramic_vase_04',1100,{'':'m_v4'},None),horse=('horse_statue_01',2600,{'':'m_horse'},None),bvase=('brass_vase_01',1500,{'':'m_bvase'},None))
D={}
for s,(n,tris,ren,keep) in M.items():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{CA}/m/{n}/{n}.gltf')
    ob=[o for o in bpy.data.objects if o.type=='MESH' and (keep is None or any(o.name.split('.')[0].endswith(k) for k in keep))]; assert ob,(s,[o.name for o in bpy.data.objects])
    size=lambda o:len(o.data.polygons)
    # tiny loose parts (pebbles, soil) get a small share, the visible form the rest
    w={o:(.06 if any(k in o.name for k in('pebbles','dirt','ground')) else 1)*size(o)**.75 for o in ob}; tw=sum(w.values()); k=0; dg=bpy.context.evaluated_depsgraph_get(); P=[]
    for o in ob:
        want=tris*w[o]/tw
        # weld seams first so that collapsing cannot open cracks; UVs live on the loops and survive
        import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bm.to_mesh(o.data); bm.free()
        if want<size(o)*.95: m=o.modifiers.new('d','DECIMATE'); m.ratio=want/size(o); m.use_collapse_triangulate=True
        for q in o.data.polygons: q.use_smooth=True
        dg.update(); e=o.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles(); nl=len(me.loops); T=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('loops',T); mi=np.empty(len(me.loop_triangles),int); me.loop_triangles.foreach_get('material_index',mi)
        vi=np.empty(nl,int); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); R=np.array(o.matrix_world); co=co@R[:3,:3].T+R[:3,3]
        nn=np.empty(nl*3); me.corner_normals.foreach_get('vector',nn); nn=nn.reshape(-1,3)@np.linalg.inv(R[:3,:3]); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; uv=np.empty(nl*2); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)*[1,-1]+[0,1]
        T=T.reshape(-1,3)
        for i in np.unique(mi):
            mn=o.material_slots[i].material.name; mat=next(v for q,v in ren.items() if q in mn.split('01')[-1] or q==''); L=T[mi==i].ravel(); key=np.round(np.c_[co[vi[L]]*2e4,nn[L]*50,uv[L]*4096]).astype(int); _,fi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); P.append((mat,co[vi[L]][fi],nn[L][fi],uv[L][fi],inv.reshape(-1,3)))
        e.to_mesh_clear()
    lo=np.min([p[1].min(0) for p in P],0); hi=np.max([p[1].max(0) for p in P],0); c=np.array([(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]])
    if s.startswith('p'): b=np.concatenate([p[1] for p in P]); b=b[b[:,2]<lo[2]+.12]; c[:2]=b[:,:2].mean(0)
    for i,(mat,V,N,U,F) in enumerate(P): 
        for a,b in zip('VNUF',(V-c,N,U,F)): D[f'{s}.{i}.{mat}.{a}']=b.astype('f4') if a!='F' else b.astype('i4')
    print(s,'tris',sum(len(p[4]) for p in P),'size',(hi-lo).round(2),{p[0] for p in P},flush=True)
np.savez_compressed(OUT,**D)
