"""Re-render any inclusive frame interval, directly from the saved project."""
import bpy,sys
from pathlib import Path
s=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]
a,b=map(int,args[:2])
assert 1<=a<=b<=720 and s.name.startswith('RELAY')
root=Path(bpy.data.filepath).resolve().parents[1]
assert root.name=='5061' or (root/'shotlist.csv').exists()
folder=root/'04_render'
s.render.use_persistent_data=True
s.render.threads_mode='FIXED';s.render.threads=5
s.render.use_stamp=False
s.render.use_stamp_filename=False
for shot in range((a-1)//180+1,(b-1)//180+2):
    lo=max((shot-1)*180+1,a);hi=min(180*shot,b)
    code='SH%02d'%shot
    s.frame_set(lo);s.frame_start=lo;s.frame_end=hi
    s.render.filepath=str(folder/code/'####')
    out=folder/code;out.mkdir(exist_ok=True,parents=True)
    assert s.camera.name=='CAM_'+code
    print('RENDER',code,lo,hi,s.camera.name,flush=True)
    bpy.ops.render.render(animation=True)
    seq=[out/('%04d.png'%f) for f in range(lo,hi+1)]
    assert all(p.is_file()and p.stat().st_size>5000 for p in seq)
    print('COMPLETE',code,len(seq),sum(p.stat().st_size for p in seq),flush=True)
