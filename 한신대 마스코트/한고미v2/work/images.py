import bpy,os,json
bpy.ops.wm.open_mainfile(filepath=r'D:\Desktop\한고미v2\work\render_scene.blend')
for m in bpy.data.materials:
 if m.use_nodes:
  print(m.name,[(n.image.name,n.image.filepath,n.image.size[:]) for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image])
