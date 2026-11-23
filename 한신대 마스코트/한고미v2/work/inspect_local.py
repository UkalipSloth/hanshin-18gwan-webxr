import bpy,bmesh,json,os
from mathutils import Vector
root=r'D:\Desktop\한고미v2'
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.fbx(filepath=os.path.join(root,'한고미v2','tripo_convert_64dd27f8-e1b1-4b20-ae9b-e5ef892ed33e.fbx'),use_image_search=False)
report=[]
for o in bpy.context.scene.objects:
 if o.type!='MESH': continue
 bpy.context.view_layer.objects.active=o;o.select_set(True)
 bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
 bm=bmesh.new();bm.from_mesh(o.data)
 coords=[o.matrix_world@v.co for v in o.data.vertices]
 report.append(dict(name=o.name,verts=len(o.data.vertices),faces=len(o.data.polygons),bounds=[[min(v[i] for v in coords),max(v[i] for v in coords)] for i in range(3)],boundary=sum(e.is_boundary for e in bm.edges),nonmanifold=sum(not e.is_manifold for e in bm.edges),materials=[m.name for m in o.data.materials],images=[n.image.filepath for m in o.data.materials if m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image]))
 bm.free();o.select_set(False)
print(json.dumps(report,indent=2));open(os.path.join(root,'work','original_report.json'),'w').write(json.dumps(report,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'work','original.blend'))

