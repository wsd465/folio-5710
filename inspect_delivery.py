import bpy as b,json,sys
from pathlib import Path

root=Path(sys.argv[sys.argv.index('--')+1]).resolve()
report=[]
for j in range(1,7):
 n=f'SH0{j}0'
 b.ops.wm.open_mainfile(filepath=str(root/'01_project'/(n+'.blend')))
 s=b.context.scene;r=s.render;c=s.rigidbody_world.point_cache
 assert (s.frame_start,s.frame_end,r.fps,r.fps_base)==(1,240,24,1)
 assert (r.resolution_x,r.resolution_y,r.resolution_percentage)==(1920,1080,100)
 assert r.engine=='CYCLES' and s.cycles.samples==24 and s.cycles.use_denoising
 assert r.image_settings.file_format=='PNG' and r.image_settings.color_mode=='RGB' and r.image_settings.color_depth=='16'
 assert Path(b.path.abspath(r.filepath)).resolve()==root/'04_render'/n
 assert s.view_settings.view_transform=='AgX' and s.view_settings.look=='AgX - Medium High Contrast'
 assert not b.data.libraries and not list(b.utils.blend_paths(absolute=True))
 assert c.is_baked and (c.frame_start,c.frame_end)==(-35,240) and not c.use_disk_cache
 arm=s.objects['FOLIO | binding controls']
 assert len(arm.pose.bones)==20 and len(arm.animation_data.drivers)==16
 assert len([o for o in s.objects if o.name.startswith('Fold ')])==16
 assert s.camera.animation_data.action and len([o for o in s.objects if o.type=='LIGHT'])>=2
 for f in [1,120,240]:
  s.frame_set(f)
  assert all(d.driver.is_valid for d in arm.animation_data.drivers)
 report.append(dict(shot=n,objects=len(s.objects),bones=len(arm.pose.bones),animated_camera=s.camera.name,lights=sum(o.type=='LIGHT' for o in s.objects),cache=[c.frame_start,c.frame_end],dependencies=list(b.utils.blend_paths()),output=r.filepath.replace(chr(92),'/')))
for n in ['FOLIO_60s','FOLIO_PNG_Master']:
 project=root/'05_edit'/(n+'.blend')
 if not project.exists() and n=='FOLIO_PNG_Master':continue
 b.ops.wm.open_mainfile(filepath=str(project));s=b.context.scene
 assert s.frame_start==1 and s.frame_end==1440 and s.render.fps==24
 assert len(s.sequence_editor.strips)==8
 for st in s.sequence_editor.strips:
  if st.type=='SOUND':
   assert st.frame_final_start==1 and st.frame_final_duration==1440
   paths=[st.sound.filepath]
  else:
   j=int(st.name[2:5])//10
   assert st.frame_final_start==(j-1)*240+1 and st.frame_final_duration==240
   if st.type=='SCENE':
    assert st.scene.camera and st.scene.rigidbody_world.point_cache.is_baked
    paths=[st.scene.library.filepath]
   else:
    assert st.type=='IMAGE' and [el.filename for el in st.elements]==[f'{i:04d}.png' for i in range(1,241)]
    paths=[st.directory+el.filename for el in st.elements]
  for p in paths:
   path=Path(b.path.abspath(p)).resolve()
   assert p.startswith('//') and path.is_relative_to(root) and path.is_file(),(p,path)
 report.append(dict(timeline=n,strips=len(s.sequence_editor.strips),frames=s.frame_end,missing_files=0))
print('INSPECTED',json.dumps(report),flush=True)
