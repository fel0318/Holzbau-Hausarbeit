"""Quick Cycles preview of a bucket."""
from geo import *
import os
BASE=dict(black=('#111111',.4,0),brass=('#b08d57',.3,1),carpaint=('#b9bdc4',.25,0),carglass=('#0c1013',.05,0),rubber=('#0c0c0c',.8,0),alloy=('#c9ccd0',.25,1),chrome=('#dddddd',.1,1),steel=('#b9b9b9',.3,1),wood=('#6b4a30',.5,0),oakp=('#b98f5f',.5,0),teak=('#a5794a',.6,0),counter=('#e6e1d8',.2,0),cab=('#8d8a80',.4,0),fab_sofa=('#cfc6b6',.9,0),fab_a=('#4d5b4f',.9,0),fab_b=('#a4532f',.9,0),fab_c=('#8a6a4c',.9,0),linen=('#ffffff',.9,0),emis=('#ffe2b0',.9,0),mirror=('#eeeeee',.02,1),taill=('#7a0a0a',.3,0),headl=('#f4f4f4',.1,0),buspaint=('#1c4fa0',.3,0),stone=('#d8ccb4',.8,0),stone2=('#cfc4b0',.8,0),fire=('#ff7a20',.9,0),taxired=('#c01818',.4,0),leather=('#ffffff',.5,0),art=('#997755',.8,0),rug=('#b9ab95',1,0),screen=('#224466',.3,0),tv=('#0a0a0a',.2,0),water2=('#9cc8cf',.05,0),floor=('#a8845c',.4,0),wall=('#ece6da',.9,0),ceiling=('#ffffff',.9,0),k_leaf=('#3f6132',.6,0),piano=('#050505',.05,0))
def mat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; p=n['Principled BSDF']; c,r,mt=BASE.get(name,('#ffffff',.7,0)); at=n.new('ShaderNodeVertexColor'); at.layer_name='Col'; mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[6].default_value=(*hexc(c),1)
    m.node_tree.links.new(at.outputs[0],mx.inputs[7]); m.node_tree.links.new(mx.outputs[2],p.inputs['Base Color']); p.inputs['Roughness'].default_value=r; p.inputs['Metallic'].default_value=mt
    if name in('glassy','curtain'): p.inputs['Alpha'].default_value=.25
    if os.environ.get('BACK'):    # show every face seen from behind in red: the page culls those
        t=m.node_tree; g=t.nodes.new('ShaderNodeNewGeometry'); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,0,0,1); e.inputs[1].default_value=3; x=t.nodes.new('ShaderNodeMixShader'); t.links.new(g.outputs['Backfacing'],x.inputs[0]); t.links.new(p.outputs[0],x.inputs[1]); t.links.new(e.outputs[0],x.inputs[2]); t.links.new(x.outputs[0],t.nodes['Material Output'].inputs[0])
    return m
def tomesh(name,V,N,uv,c,F,lm=None):
    me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype('f').ravel()); me.loops.add(len(F)*3); me.loops.foreach_set('vertex_index',F.astype('i').ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,len(F)*3,3)); me.update(); 
    me.normals_split_custom_set_from_vertices(N.astype('f').tolist() if False else N.astype('f')); a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype('f').ravel()); return me
def shot(b,path,cam,tgt,res=(900,600),spp=24,lens=35,ground=True,hide=()):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    for (m,*_),(V,N,uv,c,F,l) in b.merged().items():
        if m in hide: continue
        me=tomesh(m,V,N,uv,c,F); me.materials.append(mat(m)); s.collection.objects.link(bpy.data.objects.new(m,me))
    if ground: bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.002))
    from mathutils import Vector
    C=bpy.data.cameras.new('c'); C.lens=lens; o=bpy.data.objects.new('c',C); o.location=cam; o.rotation_euler=(Vector(tgt)-Vector(cam)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(o); s.camera=o
    l=bpy.data.lights.new('s','SUN'); l.energy=4; l.angle=.02; lo=bpy.data.objects.new('s',l); lo.rotation_euler=Vector((.45,.62,-.64)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(lo)
    w=bpy.data.worlds.new('w'); s.world=w; w.color=(.6,.7,.85)
    try: w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.7,.85,1)
    except Exception as e: print(e)
    s.render.engine='CYCLES'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.render.resolution_x,s.render.resolution_y=res; s.render.filepath=path; s.view_settings.view_transform='AgX'; bpy.ops.render.render(write_still=True)
