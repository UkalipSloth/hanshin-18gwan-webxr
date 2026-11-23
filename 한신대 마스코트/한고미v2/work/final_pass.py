import bpy,os,math,json,bmesh,shutil
from mathutils import Vector
root=r'D:\Desktop\한고미v2';out=os.path.join(root,'output','Hangomi_v2_Restored')
bpy.ops.wm.open_mainfile(filepath=os.path.join(root,'work','ear_corrected2.blend'))
scene=bpy.context.scene;scene.cycles.samples=48;cam=scene.camera;parts={o.name.replace('Hangomi_',''):o for o in scene.objects if o.type=='MESH'}
def render(name,pos):
 cam.location=pos;cam.rotation_euler=(Vector((0,0,.5))-cam.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=os.path.join(out,'Previews',name+'.png');bpy.ops.render.render(write_still=True)
for nm,pos in [('01_Front',(0,-3,.60)),('02_Back',(0,3,.60)),('03_Left',(3,0,.60)),('04_Right',(-3,0,.60)),('05_ThreeQuarter',(2,-3,.85))]:render(nm,pos)
for name,rot in {'Head':(10,0,25),'Arm_L':(0,60,0),'Arm_R':(0,-60,0),'Leg_L':(-25,0,0),'Leg_R':(20,0,0),'Tail':(0,0,25)}.items():parts[name].rotation_euler=tuple(math.radians(v) for v in rot)
render('06_Joint_Check_Front',(1.5,-3,.7));render('07_Joint_Check_Back',(1.5,3,.7))
for o in parts.values():o.rotation_euler=(0,0,0)
bpy.context.view_layer.update();cam.location=(2,-3,.85);cam.rotation_euler=(Vector((0,0,.5))-cam.location).to_track_quat('-Z','Y').to_euler()
for m in list(bpy.data.materials):
 if m.users==0:bpy.data.materials.remove(m)
for im in list(bpy.data.images):
 if im.users==0:bpy.data.images.remove(im)
for im in bpy.data.images:
 if im.name.startswith('Hangomi_'):
  im.filepath='//Textures/'+im.name+'.png'
  if not im.packed_file:im.pack()
bpy.ops.object.select_all(action='DESELECT')
for o in parts.values():o.select_set(True)
bpy.context.view_layer.objects.active=parts['Body']
fbx=os.path.join(out,'Hangomi_v2_Restored_Unrigged.fbx')
bpy.ops.export_scene.fbx(filepath=fbx,use_selection=True,object_types={'MESH'},use_mesh_modifiers=True,add_leaf_bones=False,bake_anim=False,path_mode='COPY',embed_textures=True,axis_forward='-Z',axis_up='Y',mesh_smooth_type='FACE')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,'Hangomi_v2_Restored_Unrigged.blend'))
# Reload exported file in isolation so validation never borrows the authoring textures.
checkdir=os.path.join(root,'work','fbx_roundtrip');os.makedirs(checkdir,exist_ok=True);checkfile=os.path.join(checkdir,os.path.basename(fbx));shutil.copy2(fbx,checkfile)
for o in list(scene.objects):
 if o.type=='MESH':bpy.data.objects.remove(o,do_unlink=True)
for m in list(bpy.data.materials):bpy.data.materials.remove(m)
for im in list(bpy.data.images):
 if im.name not in ('Render Result','Viewer Node'):bpy.data.images.remove(im)
bpy.ops.import_scene.fbx(filepath=checkfile,use_image_search=False)
report={'meshes':[],'images':[],'armatures':sum(o.type=='ARMATURE' for o in scene.objects),'actions':len(bpy.data.actions)}
for o in scene.objects:
 if o.type!='MESH':continue
 bm=bmesh.new();bm.from_mesh(o.data);o.data.calc_loop_triangles()
 report['meshes'].append(dict(name=o.name,verts=len(o.data.vertices),triangles=len(o.data.loop_triangles),boundary_edges=sum(e.is_boundary for e in bm.edges),nonmanifold_edges=sum(not e.is_manifold for e in bm.edges),signed_volume=bm.calc_volume(signed=True)));bm.free()
for im in bpy.data.images:
 if im.name in ('Render Result','Viewer Node'):continue
 report['images'].append(dict(name=im.name,size=list(im.size),loaded=im.has_data,packed=bool(im.packed_file),exists=os.path.exists(bpy.path.abspath(im.filepath))))
report['pass']=len(report['meshes'])==7 and report['armatures']==0 and report['actions']==0 and all(r['boundary_edges']==0 and r['nonmanifold_edges']==0 and r['signed_volume']>0 for r in report['meshes']) and len(report['images'])==7 and all(r['loaded'] for r in report['images'])
open(os.path.join(out,'fbx_roundtrip_validation.json'),'w',encoding='utf-8').write(json.dumps(report,indent=2))
print('ROUNDTRIP',json.dumps(report),flush=True)
cam.location=(0,-3,.60);cam.rotation_euler=(Vector((0,0,.5))-cam.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=os.path.join(root,'work','fbx_roundtrip_front.png');bpy.ops.render.render(write_still=True)
assert report['pass'],'FBX roundtrip verification failed'
