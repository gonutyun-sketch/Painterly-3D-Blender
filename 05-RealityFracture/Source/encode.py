"""Run from factory Blender in background. Reads native PNGs, no camera rendering."""
from pathlib import Path
import bpy,sys
D=Path(__file__).resolve().parent
mode=sys.argv[-1];test=mode=='test'
s=bpy.context.scene;r=s.render;r.fps=60
s.view_settings.view_transform='Standard';s.view_settings.look='None';r.dither_intensity=0
r.resolution_percentage=100;r.resolution_x=2160;r.resolution_y=3840
s.frame_start=1;s.frame_end=6 if test else 360
files=[D.parent/'Revision'/'Frames'/('%04d.png'%i) for i in range(1,s.frame_end+1)]
if mode=='proof':
 files=[D.parent/'Revision'/'Proof'/f.name for f in files]
 r.resolution_x=360;r.resolution_y=640

if mode=='FINAL_ONLY':
 files=[D.parent/'Revision'/'Solo'/f.name for f in files]
if mode=='hit':
 files=[D.parent/'Revision'/'Proof'/('%04d.png'%i) for i in range(210,316)]
 r.resolution_x=360;r.resolution_y=640;s.frame_end=len(files)
assert all(f.exists() for f in files)
ed=s.sequence_editor_create()
strip=ed.strips.new_image('Frames',str(files[0]),1,1)
for p in files[1:]:strip.elements.append(p.name)
strip.frame_final_duration=len(files)
print('sequence',strip.frame_final_duration,strip.elements[-1].filename,flush=True)
r.image_settings.media_type='VIDEO';r.image_settings.file_format='FFMPEG'
r.ffmpeg.format='MPEG4';r.ffmpeg.codec='H264';r.ffmpeg.audio_codec='NONE';r.ffmpeg.gopsize=60
r.ffmpeg.ffmpeg_preset='REALTIME';r.ffmpeg.constant_rate_factor='PERC_LOSSLESS'
for pct,n in [(100,'hit'),(100,'proof'),(50,'FINAL_1080x1920'),(100,'FINAL_4K'),(100,'FINAL_ONLY')]:
 if n=='FINAL_ONLY' and mode!='FINAL_ONLY':continue
 if n=='hit' and mode!='hit':continue
 if n=='proof' and mode!='proof':continue
 if not test and mode not in ['all',n]:continue
 r.resolution_percentage=pct
 strip.transform.filter='SUBSAMPLING_3x3' if 'SUBSAMPLING_3x3' in strip.transform.bl_rna.properties['filter'].enum_items.keys() else 'BILINEAR'
 r.filepath=str(D.parent/'Revision'/(('test' if test else 'REALITY_FRACTURE_')+('PREVIEW' if n=='proof' else n)+'.mp4'))
 bpy.ops.render.render(animation=True)
