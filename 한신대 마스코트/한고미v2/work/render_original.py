import bpy,os,math
from mathutils import Vector
root=r'D:\Desktop\한고미v2'
bpy.ops.wm.open_mainfile(filepath=os.path.join(root,'work','original.blend'))
for im in bpy.data.images:
 if 'basecolor' in im.name:
  im.filepath=os.path.join(root,'한고미v2','tripo_convert_64dd27f8-e1b1-4b20-ae9b-e5ef892ed33e.fbm',im.name.split('.001')[0]);im.reload()
for m in bpy.data.materials:
 if not m.use_nodes:continue
 for n in m.node_tree.nodes:
  if n.type=='BSDF_PRINCIPLED':
   n.inputs['Roughness'].default_value=.72
   if n.inputs['Alpha'].is_linked:m.node_tree.links.remove(n.inputs['Alpha'].links[0])
   n.inputs['Alpha'].default_value=1
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=800;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.view_settings.view_transform='Standard';scene.view_settings.look='Medium High Contrast';scene.view_settings.exposure=0;scene.view_settings.gamma=1
scene.world.color=(.7,.7,.7)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(0,-3,.60));cam=bpy.context.object;cam.name='PreviewCamera';cam.data.type='ORTHO';cam.data.ortho_scale=1.18;aim(cam,(0,0,.50));scene.camera=cam
for p,power,size in [((-1.5,-2,3),180,3),((2,-1,1.6),90,2),((0,2,2),130,2)]:
 bpy.ops.object.light_add(type='AREA',location=p);o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;aim(o,(0,0,.5))
scene.render.image_settings.file_format='PNG';scene.render.filepath=os.path.join(root,'work','original_front.png')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'work','render_scene.blend'));bpy.ops.render.render(write_still=True)
