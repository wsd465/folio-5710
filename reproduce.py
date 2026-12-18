"""Blender 4.5 verification on extracted FOLIO sources, no original paths required."""
import bpy as b, sys, json
from pathlib import Path
root,dest=[Path(v).resolve() for v in sys.argv[sys.argv.index('--')+1:]]
dest.mkdir(exist_ok=True,parents=True)
prefs=b.context.preferences.addons['cycles'].preferences
try:
 prefs.compute_device_type='OPTIX'
 devices=prefs.get_devices_for_type('OPTIX')
 for d in devices:d.use=d.type=='OPTIX'
 use_gpu=any(d.use for d in devices)
except Exception:use_gpu=False
def render(s,f,n):
 s.frame_set(f)
 s.render.filepath=str(dest/(n+'.png'))
 b.ops.render.render(write_still=True)
 print('RENDERED',n,flush=True)
for j in range(1,7):
 n=f'SH0{j}0'
 b.ops.wm.open_mainfile(filepath=str(root/'01_project'/(n+'.blend')))
 s=b.context.scene
 assert s.rigidbody_world.point_cache.is_baked and not list(b.utils.blend_paths())
 assert s.cycles.samples==24 and s.render.image_settings.color_depth=='16'
 s.cycles.device='GPU' if use_gpu else 'CPU'
 s.cycles.denoiser='OPTIX' if use_gpu else 'OPENIMAGEDENOISE'
 s.render.use_persistent_data=True
 for f in (1,120,240):render(s,f,n+f'_{f:04d}')
 if j==4:
  s.frame_set(120);arm=s.objects['FOLIO | binding controls']
  z0=s.objects['Bind | Gathering 16'].matrix_world.translation.z
  for fc in arm.animation_data.action.fcurves:
   if 'Spread' in fc.data_path and fc.array_index==2:
    for k in fc.keyframe_points:k.co[1]=min(1,k.co[1]*1.17)
    fc.update()
  s.frame_set(119);s.frame_set(120)
  z1=s.objects['Bind | Gathering 16'].matrix_world.translation.z
  assert z1>z0+.05
  render(s,120,'SH040_spacing')
  bs=b.data.materials['01  Juniper   /   cross weave'].node_tree.nodes.get('Principled BSDF')
  ramp=bs.inputs['Base Color'].links[0].from_node.color_ramp
  c0=tuple(ramp.elements[1].color);ramp.elements[1].color=(.7,.02,.02,1)
  assert tuple(ramp.elements[1].color)!=c0
  render(s,120,'SH040_spacing_colour')
  cache=s.rigidbody_world.point_cache;z2=s.objects['Plinth | baked'].matrix_world.translation.z
  with b.context.temp_override(point_cache=cache):b.ops.ptcache.free_bake()
  assert not cache.is_baked
  s.frame_set(-35)
  with b.context.temp_override(point_cache=cache):b.ops.ptcache.bake(bake=True)
  s.frame_set(120);z3=s.objects['Plinth | baked'].matrix_world.translation.z
  assert cache.is_baked and abs(z2-z3)<.001
  (dest/'controls.json').write_text(json.dumps(dict(frame=120,gathering_16_before=z0,gathering_16_after=z1,stage_before=z2,stage_after=z3,colour_changed=True,rebaked=True,original_overwritten=False,denoiser=s.cycles.denoiser),indent=2),'utf8')
 s.render.use_persistent_data=False
print('REPRODUCED 18 + 2',flush=True)
