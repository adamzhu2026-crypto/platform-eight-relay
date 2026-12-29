"""Verify the native RELAY timeline. Blender 4.5.18 LTS, no add-ons."""
import bpy, os, sys, json, math, hashlib, csv, struct
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene
root=Path(bpy.data.filepath).resolve().parents[1]
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
alter=argv[0] if len(argv)==1 and argv[0].startswith('test-') else ''
def ok(b,m):
    if not b:raise RuntimeError(m)
    print('PASS',m,flush=True)
if alter=='test-cut':s.timeline_markers.remove(s.timeline_markers[1])
if alter=='test-format':s.render.image_settings.color_depth='8'
if alter=='test-short':s.frame_end=472
if alter=='test-grip':bpy.data.objects['PLUM . grip.L'].location.x+=.2
if alter=='test-spin':bpy.data.objects['SPANNER | centre'].delta_rotation_euler.y=.4
if alter=='test-arc':
    tool=bpy.data.objects['SPANNER | centre']
    tool.animation_data.action.fcurves.find('location',index=2).keyframe_points[308].co.y+=.11
ok(s.name.startswith('RELAY') and bpy.app.version[:2]==(4,5) and s.frame_start==1 and s.frame_end==720 and s.render.fps==24 and s.render.fps_base==1 and s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1,'01 timeline and units')
im=s.render.image_settings
print('SETTINGS',im.file_format,im.color_depth,im.color_mode,s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.render.engine,s.eevee.taa_render_samples,s.view_settings.view_transform,s.render.filepath,flush=True)
ok(im.file_format=='PNG' and im.color_depth=='16' and im.color_mode=='RGB' and (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1280,720,100) and s.render.engine=='BLENDER_EEVEE_NEXT' and s.eevee.taa_render_samples==8 and s.view_settings.view_transform=='Standard' and s.render.filepath.replace(chr(92),"/")=='//../04_render/SH01/####','02 RGB16 and EEVEE settings')
ok(not bpy.data.libraries and not list(bpy.utils.blend_paths(absolute=False,packed=False)) and not any(a.animation_data and len(a.animation_data.drivers) for a in s.objects) and not any(z.type in {'CLOTH','SOFT_BODY','FLUID','NODES','DYNAMIC_PAINT'} for o in s.objects for z in o.modifiers) and not s.rigidbody_world,'03 self contained and keyed')
shots=list(csv.DictReader((root/'shotlist.csv').open(encoding='utf8')))
markers=sorted(s.timeline_markers,key=lambda m:m.frame)
ok(len(shots)==len(markers)==4 and len(bpy.data.cameras)==4 and all(m.frame==i*180+1 and m.camera and m.camera.name==r['camera'] and m.name.startswith(r['shot']) and int(r['frame_in'])==m.frame and int(r['frame_out'])==m.frame+179 and m.camera.animation_data for i,(m,r) in enumerate(zip(markers,shots))),'04 bound cameras vs shotlist')
def byname(n):return s.objects[n]
arms=[byname('RIG_'+n) for n in ['MOSS','PLUM']]
ok(len(bpy.data.armatures)==2 and all(len(a.pose.bones)==15 and a.animation_data and sum(1 for b in a.pose.bones if b.parent)==14 for a in arms) and all(sum(1 for x in s.objects if x.parent==a and x.parent_type=='BONE')==15 for a in arms),'05 two 15-bone rigs with bound geometry')
def matrix(tag,n):return byname(tag+' . '+n).matrix_world
def point(tag,n):return matrix(tag,n).translation
tool=byname('SPANNER | centre')
switches=[(140,166,0,1),(294,324,1,-2),(462,486,0,1)]
contact=[];flight=[];visible=[];feet=[];take=[];rads=[];mins=[];screen=[];touch=[];vec=[]
marks=[];qprev=None;dprev=None;rot=[];steps=[];pprint=[]
names=[a.name+" "+b.name for a in arms for b in a.pose.bones]
tags=['MOSS','PLUM']
for f in range(1,721):
    s.frame_set(f);cam=s.camera;i=(f-1)//180
    if cam!=markers[i].camera:raise RuntimeError('Camera mismatch at '+str(f))
    if f in [i*180+1,(i+1)*180]:take.append(cam.matrix_world.translation.copy())
    for j,t in enumerate(tags):
        p=world_to_camera_view(s,cam,point(t,'head'))
        if (j==0 and 181<=f<=272) or (j==1 and 361<=f<=448):pass
        else:visible.append((f,j,p.z>0 and .017<p.x<.983 and .024<p.y<.976,p.x,p.y))
        for side in 'RL':
            low=min((matrix(t,'shoe.'+side)@Vector((x,y,-.108))).z for x in [-.110,.206]for y in [-.084,.084])
            feet.append((low,t,f,side))
    handle=tool.matrix_world.translation
    vec.append(handle.copy());rads.append(tool.rotation_euler.y+tool.delta_rotation_euler.y)
    for x in (-.124,.124):
        for z in (-.335,.337):
            q=world_to_camera_view(s,cam,tool.matrix_world@Vector((x,0,z)))
            screen.append((min(q.x,q.y,1-q.x,1-q.y),f))
    owner=0
    for a,b,j,n in switches:
        if a<f<b:owner=None;break
        if f>=b:owner=1-j
    if owner!=None:
        contact.append(((handle-point(tags[owner],['grip.R','grip.L'][owner])).length,f))
    armsNear=[(handle-point(t,'grip.'+k)).length for t in tags for k in 'LR']
    if owner==None:mins.append((min(armsNear),f))
    if f in [1,140,153,166,294,309,324,462,474,486,720]:
        pprint.append((f,*[round(v,4) for v in handle],round(rads[-1]/(math.pi*2),3)))
    marks.append((byname('READY 1 0').scale.x,byname('CORAL | subway').matrix_world.translation.x,byname('DAYBREAK | subway').matrix_world.translation.x))
    mats=[bone.matrix.to_quaternion() for a in arms for bone in a.pose.bones]
    if qprev:rot.extend((min(360-deg,deg),f,names[k]) for k,deg in enumerate(math.degrees(v.rotation_difference(w).angle) for v,w in zip(qprev,mats)))
    vloc=[a.matrix_world@b.head for a in arms for b in a.pose.bones]
    if dprev:steps.extend(((v-w).length,f,names[k]) for k,(v,w) in enumerate(zip(vloc,dprev)))
    dprev=vloc;qprev=mats
for a,b,j,n in switches:
    p=vec[a-1];q=vec[b-1]
    for f in range(a+1,b):
        u=(f-a)/(b-a);v=p.lerp(q,u)
        v.z+=.5*9.81*((b-a)/24)**2*u*(1-u)
        flight.append(((v-vec[f-1]).length,f))
    touch.append((a,b,(q.x-p.x)*(1-2*j),vec[(a+b)//2-1].z,abs(rads[a-1]%(2*math.pi)-math.pi),abs(rads[b-1]-rads[a-1]-2*math.pi*n)))
print('META',len(bpy.data.objects),len(bpy.data.materials),len(bpy.data.actions),len(visible),[a for a in visible if not a[2]][:3],min(feet),min(screen),flush=True)
print('READ',pprint,flush=True)
print('EXTREMES',sorted(rot,reverse=True)[:5],sorted(steps,reverse=True)[:3],flush=True)
print('CATCH',len(contact),max(contact),'ARC',len(flight),max(flight),'FREE',min(mins),touch,flush=True)
ok(len(contact)==643 and max(contact)[0]<.0001,'06 marked handle follows switching hands')
ok(len(flight)==77 and max(flight)[0]<.0001 and min(mins)[0]>.065 and all(h>2.48 and d>2.5 for a,b,d,h,u,v in touch),'07 left, right, left launches and ballistic paths')
ok(all(a[2]for a in visible) and min(screen)[0]>.006 and all((take[j]-take[j+1]).length>.03 for j in range(0,8,2)),'08 framing during passes and moving cameras')
ok(min(feet)[0]>.003 and marks[553][0]<.01 and marks[554][0]>.99 and marks[0][1]<-10 and marks[310][1]>30 and marks[540][2]<-20 and marks[-1][2]>-12,'09 shoe clearance, signal change and two trains')
ok(max(rot)[0]<65 and max(steps)[0]<.32,'10 joint rotation and displacement per frame')
ok(all(abs(math.pi-u)<.0001 and v<.0001 for a,b,d,h,u,v in touch) and all(abs(rads[f-1]-rads[a-1]-2*math.pi*n*(f-a)/(b-a))<.0001 for a,b,j,n in switches for f in range(a+1,b)),'11 full turns and upright transfer at both ends')
if argv==['images']:
    images=sorted((root/'04_render').glob('SH*/*.png'))
    ok(len(images)==720 and all(p.relative_to(root).as_posix()=='04_render/SH%02d/%04d.png'%((i-1)//180+1,i) and p.open('rb').read(26)==b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR'+struct.pack('>IIBB',1280,720,16,2)for i,p in enumerate(images,1)),'12 720 numbered RGB16 PNG frames')
s.frame_set(1)
print('VERIFIED RELAY')
