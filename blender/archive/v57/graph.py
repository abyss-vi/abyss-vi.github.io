import bpy as b
for t in [b.context.scene.node_tree,b.data.materials['岩径'].node_tree]:
 for n in t.nodes:
  if n.type=='TEX_NOISE':continue
  print(n.name,getattr(n,'operation',getattr(n,'blend_type','')),*(k.links[0].from_node.name+'.'+k.links[0].from_socket.name if k.links else round(k.default_value,3) if k.type=='VALUE' else '_' for k in n.inputs[:5]))
