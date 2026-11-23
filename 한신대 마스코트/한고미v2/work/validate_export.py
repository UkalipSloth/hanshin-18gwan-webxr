import bpy,os,math,json,bmesh
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
root=r'D:\Desktop\한고미v2';out=os.path.join(root,'output','Hangomi_v2_Restored')
bpy.ops.wm.open_mainfile(filepath=os.path.join(root,'work','finished_baked.blend'))
# Refine the paw scallops to match the three rounded lobes in the turnaround.
with bpy.data.libraries.load(os.path.join(root,'work','textured_draft.blend'),link=False) as (src,dst):dst.materials=['SourceProjection_4','SourceProjection_5']
for idx,nm in [(4,'Arm_R'),(5,'Arm_L')]:
 o=bpy.data.objects['Hangomi_'+nm];old=o.data.materials[0];mat=next(m for m in dst.materials if m and m.name.startswith('SourceProjection_'+str(idx)));ns=mat.node_tree.nodes;lk=mat.node_tree.links
 for n in ns:
  if n.type=='MATH' and n.operation=='MULTIPLY' and not n.inputs[1].is_linked and abs(n.inputs[1].default_value-3)<.001:n.inputs[1].default_value=6
 o.data.materials[0]=mat
 bs=next(n for n in ns if n.type=='BSDF_PRINCIPLED');output=next(n for n in ns if n.type=='OUTPUT_MATERIAL');em=ns.new('ShaderNodeEmission');lk.new(bs.inputs['Base Color'].links[0].from_socket,em.inputs[0]);lk.new(em.outputs[0],output.inputs[0])
 im=next(n.image for n in old.node_tree.nodes if n.type=='TEX_IMAGE');tex=ns.new('ShaderNodeTexImage');tex.image=im;ns.active=tex
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.context.scene.cycles.samples=1;bpy.ops.object.bake(type='EMIT');im.save();o.data.materials[0]=old
# Put each origin at its anatomical connection without adding bones or weights.
pivots={'Head':(0,.012,.49),'Body':(0,0,0),'Leg_L':(.09,.013,.177),'Leg_R':(-.09,.013,.177),'Arm_R':(-.143,.012,.443),'Arm_L':(.143,.012,.443),'Tail':(0,.165,.215)}
parts={n:bpy.data.objects['Hangomi_'+n] for n in pivots}
for n,o in parts.items():
 p=Vector(pivots[n]);o.data.transform(Matrix.Translation(-p));o.location=p;o['pivot_for_future_rig']=list(p)
scene=bpy.context.scene;scene.cycles.samples=48;cam=scene.camera
scene.render.image_settings.file_format='PNG';scene.render.resolution_x=1000;scene.render.resolution_y=1100
# Keep all render setup outside the export collection.
model=bpy.data.collections.new('HANGOMI_MODEL_UNRIGGED');scene.collection.children.link(model)
for o in parts.values():
 for c in list(o.users_collection):c.objects.unlink(o)
 model.objects.link(o)
def aim(pos,target=(0,0,.50)):
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();bpy.context.view_layer.update()
def render(name,pos):
 aim(pos);scene.render.filepath=os.path.join(out,'Previews',name+'.png');bpy.ops.render.render(write_still=True)
for nm,pos in [('01_Front',(0,-3,.60)),('02_Back',(0,3,.60)),('03_Left',(3,0,.60)),('04_Right',(-3,0,.60)),('05_ThreeQuarter',(2,-3,.85))]:render(nm,pos)
def bvh(o):
 return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons],all_triangles=False,epsilon=1e-6)
bodytree=bvh(parts['Body']);tests=[]
angles={'Head':[('Z',v) for v in [-45,-30,0,30,45]]+[('X',v) for v in [-20,20]]+[('Y',v) for v in [-20,20]],'Arm_L':[('Y',v) for v in [-45,0,30,60,75]],'Arm_R':[('Y',v) for v in [-75,-60,-30,0,45]],'Leg_L':[('X',v) for v in [-45,-30,0,30,45]]+[('Y',v) for v in [-30,30]],'Leg_R':[('X',v) for v in [-45,-30,0,30,45]]+[('Y',v) for v in [-30,30]],'Tail':[('Z',v) for v in [-30,0,30]]}
for name,cases in angles.items():
 o=parts[name]
 for axis,deg in cases:
  o.rotation_euler=(0,0,0);o.rotation_euler['XYZ'.index(axis)]=math.radians(deg);bpy.context.view_layer.update();overlap=len(bodytree.overlap(bvh(o)));tests.append(dict(part=name,axis=axis,degrees=deg,surface_overlap_pairs=overlap,overlap=overlap>0))
 o.rotation_euler=(0,0,0);bpy.context.view_layer.update()
# Visual pose checks are object rotations only; no animation/rig exported.
for name,rot in {'Head':(10,0,25),'Arm_L':(0,60,0),'Arm_R':(0,-60,0),'Leg_L':(-25,0,0),'Leg_R':(20,0,0),'Tail':(0,0,25)}.items():parts[name].rotation_euler=tuple(math.radians(v) for v in rot)
render('06_Joint_Check_Front',(1.5,-3,.7));render('07_Joint_Check_Back',(1.5,3,.7))
for o in parts.values():o.rotation_euler=(0,0,0)
bpy.context.view_layer.update();aim((2,-3,.85))
open(os.path.join(out,'rotation_validation.json'),'w',encoding='utf-8').write(json.dumps(tests,indent=2))
# Opaque materials with embedded FBX images plus a separate texture directory.
bpy.ops.object.select_all(action='DESELECT')
for o in parts.values():o.select_set(True)
bpy.context.view_layer.objects.active=parts['Body']
scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
fbx=os.path.join(out,'Hangomi_v2_Restored_Unrigged.fbx')
bpy.ops.export_scene.fbx(filepath=fbx,use_selection=True,object_types={'MESH'},use_mesh_modifiers=True,add_leaf_bones=False,bake_anim=False,path_mode='COPY',embed_textures=True,axis_forward='-Z',axis_up='Y',mesh_smooth_type='FACE')
# Remove unused source images/materials so the editable deliverable contains only final dependencies.
for m in list(bpy.data.materials):
 if m.users==0:bpy.data.materials.remove(m)
for im in list(bpy.data.images):
 if im.users==0:bpy.data.images.remove(im)
for im in bpy.data.images:
 if im.source=='FILE' or im.name.startswith('Hangomi_'):
  try:im.pack()
  except:pass
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,'Hangomi_v2_Restored_Unrigged.blend'))
print('ROTATION CHECKS',len(tests),'FAILED',[r for r in tests if not r['overlap']],flush=True)
