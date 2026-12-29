"""Build the film, shot proxies and contact sheets. Supply the FFmpeg path."""
from pathlib import Path
import sys,os,subprocess as sp,shutil,struct,hashlib,json
ff=sys.argv[1];root=Path(__file__).resolve().parents[1]
prev=root/'08_preview';pics=root/'04_render'
seq=sorted(pics.glob('SH*/*.png'))
assert len(seq)==720
def head(file):
    with file.open('rb')as s:return s.read(26)
def run(frames,out,extra):
    args=[ff,'-nostdin','-loglevel','error','-xerror','-y','-f','image2pipe','-framerate','24','-c:v','png','-i','pipe:0','-an','-map_metadata','-1']+extra+[str(out)]
    p=sp.Popen(args,stdin=sp.PIPE)
    try:
        for f in frames:p.stdin.write(f.read_bytes())
    finally:
        p.stdin.close()
    assert p.wait()==0 and out.exists(),out
def movie(frames,out,w,quality):
    run(frames,out,['-vf',f'scale={w}:-2:out_color_matrix=bt709:flags=lanczos,format=yuv420p','-c:v','libx264','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-crf',str(quality),'-preset','medium','-threads','5','-g','60','-movflags','+faststart'])
    args=[ff,'-nostdin','-v','error','-xerror','-i',str(out),'-map','0:v:0','-f','framehash','-hash','sha256','-']
    verify=sp.check_output(args).decode()
    checks=[l for l in verify.splitlines() if l and not l.startswith('#')]
    assert len(checks)==len(frames) and '1/24' in verify and f'{w}x{w*9//16}' in verify
    assert len(set(l.split(',')[-1] for l in checks))==len(frames)
    print('DECODE',out.name,w,len(checks),len(frames)/24,'s',out.stat().st_size,flush=True)
for index,f in enumerate(seq):
    assert f.name=='%04d.png'%(index+1) and f.parent.name=='SH%02d'%(index//180+1)
    assert head(f)==b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR'+struct.pack('>IIBB',1280,720,16,2)
movie(seq,root/'07_output'/'RELAY.mp4',1280,18)
for i in range(4):
    code='SH%02d'%(i+1);part=seq[180*i:180*i+180]
    movie(part,prev/(code+'_proxy.mp4'),640,27)
    key=[part[0],part[89],part[-1]]
    run(key,prev/(code+'_contact.png'),['-vf','scale=640:360:flags=lanczos,tile=3x1:padding=4:margin=4:color=0x29233A','-pix_fmt','rgb24','-frames:v','1','-update','1'])
    print('SHEET',code,[x.name for x in key],flush=True)
    shutil.copyfile(key[1],prev/(code+'_match.png'))
print('FINISHED')
