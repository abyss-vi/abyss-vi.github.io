import bpy as b
s=b.context.scene
assert b.data.images.get('57 | 六处落脚点 · 软影').packed_file
assert b.data.objects['56 · 三人登岸'].data.lens==24
assert s.camera.name.startswith('56')
assert not b.utils.blend_paths()
print('OK',s.camera.name)
