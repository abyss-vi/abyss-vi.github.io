import bpy as b
s=b.context.scene
print(s.view_settings.view_transform,s.view_settings.look,s.render.use_compositing,s.use_nodes)
if s.use_nodes:
 for x in s.node_tree.nodes:print(x.name,x.type,[(i.name,i.links[0].from_node.name) for i in x.inputs if i.links])
print([(g.name,len(g.nodes),g.users) for g in b.data.node_groups][:35])
for i,m in enumerate(b.data.materials):
 if i in (3,7,18,22,34,43,60,74,93,119,128,151,171,200):print(i,m.name,[(x.type,x.name) for x in m.node_tree.nodes][-7:] if m.use_nodes else '')
