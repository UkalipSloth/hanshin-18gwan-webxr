import bpy,os
from mathutils import Vector
root=r'D:\Desktop\한고미v2';out=os.path.join(root,'output','Hangomi_v2_Restored')
bpy.ops.wm.open_mainfile(filepath=os.path.join(out,'Hangomi_v2_Restored_Unrigged.blend'))
with bpy.data.libraries.load(os.path.join(root,'work','textured_draft.blend'),link=False) as (src,dst):dst.materials=['SourceProjection_0']
o=bpy.data.objects['Hangomi_Head'];old=o.data.materials[0];mat=dst.materials[0];ns=mat.node_tree.nodes;lk=mat.node_tree.links
for n in list(ns):
 if n.type=='MATH' and n.operation=='LESS_THAN' and not n.inputs[1].is_linked and abs(n.inputs[1].default_value+.015)<.00001:
  destinations=[l.to_socket for l in n.outputs[0].links];y=n.inputs[0].links[0].from_socket
  gate=ns.new('ShaderNodeMath');gate.operation='GREATER_THAN';lk.new(y,gate.inputs[0]);gate.inputs[1].default_value=-.085
  mult=ns.new('ShaderNodeMath');mult.operation='MULTIPLY';lk.new(n.outputs[0],mult.inputs[0]);lk.new(gate.outputs[0],mult.inputs[1])
  geo=ns.new('ShaderNodeNewGeometry'); sep=ns.new('ShaderNodeSeparateXYZ');lk.new(geo.outputs['Normal'],sep.inputs[0]);ng=ns.new('ShaderNodeMath');ng.operation='LESS_THAN';lk.new(sep.outputs['Y'],ng.inputs[0]);ng.inputs[1].default_value=-.60; mm=ns.new('ShaderNodeMath');mm.operation='MULTIPLY';lk.new(mult.outputs[0],mm.inputs[0]);lk.new(ng.outputs[0],mm.inputs[1])
  for dest in destinations:lk.new(mm.outputs[0],dest)
o.data.materials[0]=mat
scene=bpy.context.scene;cam=scene.camera;cam.location=(3,0,.60);cam.rotation_euler=(Vector((0,0,.5))-cam.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=os.path.join(root,'work','ear_correction_side2.png');scene.cycles.samples=24;bpy.ops.render.render(write_still=True)
# Bake corrected source projection into the existing final UVs.
bs=next(n for n in ns if n.type=='BSDF_PRINCIPLED');output=next(n for n in ns if n.type=='OUTPUT_MATERIAL');em=ns.new('ShaderNodeEmission');lk.new(bs.inputs['Base Color'].links[0].from_socket,em.inputs[0]);lk.new(em.outputs[0],output.inputs[0])
im=next(n.image for n in old.node_tree.nodes if n.type=='TEX_IMAGE');im.unpack(method='REMOVE');tex=ns.new('ShaderNodeTexImage');tex.image=im;ns.active=tex
bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;scene.cycles.samples=1;bpy.ops.object.bake(type='EMIT');im.filepath_raw=os.path.join(out,'Textures','Hangomi_Head_BaseColor.png');im.save();o.data.materials[0]=old;im.pack()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'work','ear_corrected2.blend'))

