import bpy,bmesh,os,math,json
from mathutils import Vector,Matrix
root=r'D:\Desktop\한고미v2'; out=os.path.join(root,'output','Hangomi_v2_Restored');os.makedirs(out,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(root,'work','render_scene.blend'))
# Native shader projection of unchanged source art; the final textures are Blender emission bakes.
source=bpy.data.images.load(os.path.join(root,'6.png'),check_existing=True)
WHITE=(1,1,1,1)
def lin(c):return c/12.92 if c<.04045 else ((c+.055)/1.055)**2.4
LAV=tuple(lin(v/255) for v in (218,214,234))+(1,)
PUR=tuple(lin(v/255) for v in (88,73,145))+(1,)
def mat_start(name):
 m=bpy.data.materials.new(name);m.use_nodes=True;ns=m.node_tree.nodes;ns.clear();lk=m.node_tree.links
 geo=ns.new('ShaderNodeNewGeometry');sep=ns.new('ShaderNodeSeparateXYZ');lk.new(geo.outputs['Position'],sep.inputs[0])
 return m,ns,lk,[sep.outputs[x] for x in 'XYZ']
def mathn(op,a,b=0):
 n=ns.new('ShaderNodeMath');n.operation=op
 for i,v in enumerate((a,b)):
  if isinstance(v,(int,float)):n.inputs[i].default_value=v
  else:lk.new(v,n.inputs[i])
 return n.outputs[0]
def mix(base,color,mask):
 n=ns.new('ShaderNodeMixRGB');n.blend_type='MIX';lk.new(mask,n.inputs[0])
 for i,v in enumerate((base,color),1):
  if isinstance(v,tuple):n.inputs[i].default_value=v
  else:lk.new(v,n.inputs[i])
 return n.outputs[0]
def box(v,lo,hi):return mathn('MULTIPLY',mathn('GREATER_THAN',v,lo),mathn('LESS_THAN',v,hi))
def project(base,cx,cy,x0,z0,scale,bounds,ymax):
 px=mathn('ADD',mathn('MULTIPLY',mathn('SUBTRACT',X,x0),scale),cx)
 py=mathn('SUBTRACT',cy,mathn('MULTIPLY',mathn('SUBTRACT',Z,z0),scale))
 co=ns.new('ShaderNodeCombineXYZ');lk.new(mathn('DIVIDE',px,source.size[0]),co.inputs[0]);lk.new(mathn('SUBTRACT',1,mathn('DIVIDE',py,source.size[1])),co.inputs[1])
 tex=ns.new('ShaderNodeTexImage');tex.image=source;tex.extension='EXTEND';tex.interpolation='Linear';lk.new(co.outputs[0],tex.inputs[0])
 mask=mathn('MULTIPLY',box(px,bounds[0],bounds[1]),box(py,bounds[2],bounds[3]));mask=mathn('MULTIPLY',mask,mathn('LESS_THAN',Y,ymax))
 return mix(base,tex.outputs['Color'],mask)
for o in [x for x in bpy.context.scene.objects if x.type=='MESH']:
 idx=int(o.name.rsplit('_',1)[1]);m,ns,lk,(X,Y,Z)=mat_start('SourceProjection_'+str(idx));col=WHITE
 if idx==0:
  col=project(col,208.5,203,0,.674,450,(128,282,180,270),-.16)
  col=project(col,117,109,-.228,.903,350,(92,144,81,138),-.015)
  col=project(col,302,110,.228,.903,350,(277,329,81,138),-.015)
 elif idx==1:
  col=project(col,211,320,0,.425,440,(152,272,296,356),-.05)
 elif idx in (4,5):
  ang=mathn('ARCTAN2',mathn('DIVIDE',mathn('SUBTRACT',Z,.438),.063),mathn('DIVIDE',mathn('SUBTRACT',Y,.012),.058))
  wave=mathn('MULTIPLY',mathn('COSINE',mathn('MULTIPLY',ang,3)),.011)
  boundary=mathn('ADD',.337,wave);dist=mathn('SUBTRACT',mathn('ABSOLUTE',X),boundary)
  col=mix(col,PUR,mathn('GREATER_THAN',dist,0));col=mix(col,LAV,mathn('GREATER_THAN',dist,.0045))
 elif idx in (2,3):
  cx=.09 if idx==2 else -.09
  ang=mathn('ARCTAN2',mathn('DIVIDE',mathn('SUBTRACT',X,cx),.082),mathn('DIVIDE',mathn('SUBTRACT',Y,.012),.13))
  wave=mathn('MULTIPLY',mathn('COSINE',mathn('MULTIPLY',ang,6)),.007)
  top=mathn('ADD',.043,wave);dist=mathn('SUBTRACT',top,Z)
  col=mix(col,PUR,mathn('GREATER_THAN',dist,0));col=mix(col,LAV,mathn('GREATER_THAN',dist,.004))
 bs=ns.new('ShaderNodeBsdfPrincipled');bs.inputs['Roughness'].default_value=.8;bs.inputs['Specular'].default_value=.22
 if isinstance(col,tuple):bs.inputs['Base Color'].default_value=col
 else:lk.new(col,bs.inputs['Base Color'])
 output=ns.new('ShaderNodeOutputMaterial');lk.new(bs.outputs[0],output.inputs['Surface']);o.data.materials.clear();o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 # Only remove triangulation shading artifacts, retain the original silhouette.
 o.data.use_auto_smooth=False
 bpy.context.view_layer.objects.active=o
 if o.data.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
scene=bpy.context.scene;scene.view_settings.look='Medium High Contrast';scene.view_settings.exposure=-.7
scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.72,.75,.82,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.55
scene.render.filepath=os.path.join(root,'work','restored_draft.png');bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'work','textured_draft.blend'));bpy.ops.render.render(write_still=True)
