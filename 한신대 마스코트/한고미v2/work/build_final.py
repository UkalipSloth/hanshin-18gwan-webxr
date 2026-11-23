import bpy,bmesh,os,math,json
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
root=r'D:\Desktop\한고미v2';out=os.path.join(root,'output','Hangomi_v2_Restored');os.makedirs(os.path.join(out,'Textures'),exist_ok=True);os.makedirs(os.path.join(out,'Previews'),exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(root,'work','textured_draft.blend'))
parts={int(o.name.rsplit('_',1)[1]):o for o in bpy.context.scene.objects if o.type=='MESH'}
names={0:'Head',1:'Body',2:'Leg_L',3:'Leg_R',4:'Arm_R',5:'Arm_L',6:'Tail'}
connectors={0:((0,.012,.490),(.104,.104,.082)),1:((0,.012,.507),(.106,.106,.083)),2:((.090,.013,.177),(.075,.100,.087)),3:((-.090,.013,.177),(.075,.100,.087)),4:((-.143,.012,.443),(.063,.059,.062)),5:((.143,.012,.443),(.063,.059,.062)),6:((0,.165,.215),(.042,.061,.045))}
report=[]
for idx,o in sorted(parts.items()):
 print('GEOMETRY',idx,flush=True)
 o.name='Hangomi_'+names[idx];o['source_part']=idx;o['connection']='Closed rounded overlap; no rig or weights'
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 # Smooth small surface noise while retaining the existing silhouette.
 smooth=o.modifiers.new('Surface_cleanup','SMOOTH');smooth.factor=.18;smooth.iterations=3;bpy.ops.object.modifier_apply(modifier=smooth.name)
 loc,scale=connectors[idx];bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,radius=1,location=loc);cap=bpy.context.object;cap.name='Internal_overlap';cap.scale=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 cap.data.materials.clear();cap.data.materials.append(o.data.materials[0]);bpy.context.view_layer.objects.active=o
 mod=o.modifiers.new('Rounded_joint_union','BOOLEAN');mod.operation='UNION';mod.solver='EXACT';mod.object=cap;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cap,do_unlink=True)
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
 o.select_set(True);bpy.context.view_layer.objects.active=o
 sub=o.modifiers.new('Joint_surface_finish','SUBSURF');sub.levels=1;sub.render_levels=1;bpy.ops.object.modifier_apply(modifier=sub.name)
 for p in o.data.polygons:p.use_smooth=True;p.material_index=0
 # Single non-overlapping UV set for standard FBX materials.
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 while o.data.uv_layers:o.data.uv_layers.remove(o.data.uv_layers[0])
 o.data.uv_layers.new(name='UVMap')
 bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.015,area_weight=.3);bpy.ops.object.mode_set(mode='OBJECT')
 bm=bmesh.new();bm.from_mesh(o.data)
 report.append(dict(part=o.name,vertices=len(o.data.vertices),polygons=len(o.data.polygons),boundary_edges=sum(e.is_boundary for e in bm.edges),nonmanifold_edges=sum(not e.is_manifold for e in bm.edges),signed_volume=bm.calc_volume(signed=True),connector_center=loc,connector_radii=scale));bm.free()
 # Bake the reference projection/procedural surface colours, without lighting.
 mat=o.data.materials[0];ns=mat.node_tree.nodes;lk=mat.node_tree.links;bs=next(n for n in ns if n.type=='BSDF_PRINCIPLED');outnode=next(n for n in ns if n.type=='OUTPUT_MATERIAL')
 em=ns.new('ShaderNodeEmission')
 if bs.inputs['Base Color'].is_linked:lk.new(bs.inputs['Base Color'].links[0].from_socket,em.inputs[0])
 else:em.inputs[0].default_value=bs.inputs['Base Color'].default_value
 lk.new(em.outputs[0],outnode.inputs['Surface'])
 res=2048 if idx in (0,1) else (512 if idx==6 else 1024)
 im=bpy.data.images.new('Hangomi_'+names[idx]+'_BaseColor',width=res,height=res,alpha=False);im.generated_color=(1,1,1,1);im.colorspace_settings.name='sRGB'
 tex=ns.new('ShaderNodeTexImage');tex.image=im
 for n in ns:n.select=False
 tex.select=True;ns.active=tex
 scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=1;scene.render.bake.margin=16;scene.render.bake.use_clear=True
 print('BAKE',o.name,res,flush=True);bpy.ops.object.bake(type='EMIT')
 im.filepath_raw=os.path.join(out,'Textures',im.name+'.png');im.file_format='PNG';im.save()
 # Replace authoring graph with ordinary Principled/image nodes for FBX export.
 ns.clear();tex=ns.new('ShaderNodeTexImage');tex.image=im;bs=ns.new('ShaderNodeBsdfPrincipled');bs.inputs['Roughness'].default_value=.82;bs.inputs['Specular'].default_value=.18;bs.inputs['Alpha'].default_value=1
 outnode=ns.new('ShaderNodeOutputMaterial');lk.new(tex.outputs['Color'],bs.inputs['Base Color']);lk.new(bs.outputs[0],outnode.inputs['Surface']);ns.active=tex;mat.name='Hangomi_'+names[idx]+'_Material';mat.blend_method='OPAQUE';mat.use_backface_culling=True
open(os.path.join(out,'geometry_validation.json'),'w',encoding='utf-8').write(json.dumps(report,indent=2))
scene=bpy.context.scene;scene.cycles.samples=48;scene.view_settings.look='Medium High Contrast';scene.view_settings.exposure=-.4
for o in scene.objects:
 if o.type=='LIGHT':o.data.energy*=.25
scene.render.resolution_x=1000;scene.render.resolution_y=1100
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'work','finished_baked.blend'))
scene.render.filepath=os.path.join(out,'Previews','01_Front.png');bpy.ops.render.render(write_still=True)
