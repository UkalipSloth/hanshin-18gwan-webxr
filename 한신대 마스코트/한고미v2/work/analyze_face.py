import bpy,os,json,numpy as np
from mathutils import Vector
root=r'D:\Desktop\한고미v2'
bpy.ops.wm.open_mainfile(filepath=os.path.join(root,'work','render_scene.blend'))
o=bpy.data.objects['tripo_part_0']; im=bpy.data.images.load(os.path.join(root,'한고미v2','tripo_convert_64dd27f8-e1b1-4b20-ae9b-e5ef892ed33e.fbm','한고미v3_tripo_part_0_basecolor.png'));a=np.array(im.pixels[:]).reshape(im.size[1],im.size[0],4);hits=[]
for p in o.data.polygons:
 uv=sum((o.data.uv_layers.active.data[i].uv for i in p.loop_indices),Vector((0,0)))/len(p.loop_indices)
 c=a[min(1023,int(uv.y*1024)),min(1023,int(uv.x*1024)),:3]
 if max(c)<.12:
  pos=o.matrix_world@p.center
  if pos.y<-.1:hits.append(list(pos))
print('dark coords',json.dumps(hits));print('matrix',o.matrix_world)
