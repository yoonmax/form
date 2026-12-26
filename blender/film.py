import os,sys,bpy,time
from pathlib import Path
from mathutils import Quaternion
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'blender'))
bpy.ops.wm.read_factory_settings(use_empty=True)
from product import *
build()
if web:
    bpy.ops.export_scene.gltf(filepath=str(root/'web/public/form.glb'),export_format='GLB',export_animations=False,export_texcoords=False,export_tangents=False,export_yup=True)
    sys.exit(0)
sc=bpy.context.scene
r=sc.render;r.engine='CYCLES'
cy=sc.cycles
prefs=bpy.context.preferences.addons['cycles'].preferences
if sys.platform=='darwin' and not os.getenv('CPU'):
    prefs.compute_device_type='METAL';prefs.refresh_devices()
    for dev in prefs.devices:dev.use=(dev.type=='METAL')
    cy.device='GPU'
cy.samples=int(os.getenv('SPP','6'))
cy.use_denoising=True
cy.max_bounces=3;cy.glossy_bounces=2;cy.diffuse_bounces=1
cy.sample_clamp_indirect=3
cy.use_adaptive_sampling=False
r.use_persistent_data=True
r.use_motion_blur=True;r.motion_blur_shutter=.36
r.resolution_x=int(os.getenv('WIDTH','768'));r.resolution_y=r.resolution_x*9//16;r.resolution_percentage=100
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.compression=15
r.fps=30
sc.frame_start=1;sc.frame_end=1050
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Studio');w=sc.world;w.use_nodes=True
nodes=w.node_tree.nodes
link=w.node_tree.links.new
def nd(t):return nodes.new('ShaderNode'+t)
bg=nodes.get('Background')
gradient=nd('TexGradient');gradient.gradient_type='QUADRATIC_SPHERE'
coord=nd('TexCoord');offset=nd('VectorMath');offset.operation='SUBTRACT';offset.inputs[1].default_value=(.605,.45,0)
link(coord.outputs['Window'],offset.inputs[0]);link(offset.outputs[0],gradient.inputs[0])
shade=nd('MixRGB');link(gradient.outputs[0],shade.inputs[0])
mix=nd('MixRGB');link(nd('LightPath').outputs[0],mix.inputs[0]);link(shade.outputs[0],mix.inputs[2])
link(mix.outputs[0],bg.inputs[0])
def add(t,n):
    ob=bpy.data.objects.new(n,t);bpy.context.collection.objects.link(ob);return ob
cam=add(bpy.data.cameras.new('Optics'),'Camera');sc.camera=cam
cam.data.clip_start=.005;cam.data.dof.use_dof=True;cam.data.dof.aperture_blades=9
cam.rotation_mode='QUATERNION'
def point(ob,pos,aim,roll=0):
    ob.location=pos
    q=(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y')@Quaternion((0,0,1),math.radians(roll))
    if ob.rotation_mode=='QUATERNION':
        if q.dot(ob.rotation_quaternion)<0:q.negate()
        ob.rotation_quaternion=q
    else:ob.rotation_euler=q.to_euler()
def area(n,pos,power,x,y,c=(1,1,1),rot=0):
    data=bpy.data.lights.new(n,'AREA')
    data.shape='RECTANGLE';data.size=x;data.size_y=y;data.energy=power;data.color=c
    ob=add(data,n);point(ob,pos,(0,0,0),rot)
    return ob
key=area('Silk',(3.4,-3.3,4),490,3,4,(1,.964,.92),35)
rimlight=area('Blade',(-1,2.4,1.3),510,.4,4,(.65,.795,1))
strip=area('Strip',(2.5,2,.8),310,.54,4,(.86,.919,1),20)
top=area('Crown softbox',(-1.3,-.4,3.8),290,4,1.1)
fill=area('Bounce',(-3,-2,.2),130,2.8,3,(.72,.84,1))
under=area('Low card',(2.1,-.8,-2.5),80,2.8,.85,(1,.91,.79))
diode=area('Diaphragm silk',(.56,-.28,-.35),0,.23,.55,(.77,.88,1))
point(diode,(.52,-.27,-.37),(.84,0,-.55),31)
def clamp(x):return min(1,max(0,x))
def ease(t,a,b):
    v=clamp((t-a)/(b-a));return v*v*(3-2*v)
def blend(a,b,t):return a+(b-a)*t
def keyframe(ob,*fields):
    for field in fields:ob.keyframe_insert(data_path=field,frame=frame)
def pose(t):
    intro=ease(t,0,1.3)
    diode.data.energy=4.2*ease(t,13.3,15)*(1-ease(t,23.6,24.5))
    keyframe(diode.data,'energy')
    on=ease(t,2.45,4)
    warm=ease(t,26.8,29.8)
    shade.inputs[1].default_value=(*[intro*blend(v*on,u,warm) for v,u in zip((.002,.003,.006),(1.25,1.2,1.09))],1)
    shade.inputs[2].default_value=(*[intro*blend(v*on,u,warm) for v,u in zip((.041,.055,.074),(2.4,2.29,2.11))],1)
    mix.inputs[1].default_value=(intro*on*(.054+.21*warm),)*3+(1,)
    for ob in [shade.inputs[1],shade.inputs[2],mix.inputs[1]]:keyframe(ob,'default_value')
    for ob,power in [(key,290+45*warm),(strip,198),(top,155),(fill,92),(under,39)]:
        ob.data.energy=power*on
        keyframe(ob.data,'energy')
    point(rimlight,(-3.3+5*ease(t,.35,4),2.1,2.1-2*ease(t,.3,4)),(0,0,0),-24)
    rimlight.data.energy=intro*(437-183*on)
    keyframe(rimlight.data,'energy');keyframe(rimlight,'location','rotation_euler')
    def part(a,b,done):return ease(t,a,b)*(1-ease(t,done-1.42,done))
    gap=part(9,11.3,27.5)
    pcbgap=part(9.4,11.7,26.5)
    bodygap=part(9.75,12.25,25.5)
    drivergap=part(10,12.3,25.5)
    padgap=ease(t,9.62,12.4)*(1-ease(t,23.98,24.5))
    hang=part(9,11.25,28.5)
    lift=part(9.16,11.8,28.5)
    for name,obj in groups.items():
        side=1 if name[0]=='R' else -1
        role=name.split('_')[-1]
        d={'Cushion':-.30*padgap+.18*drivergap*(1-padgap),'Driver':.18*drivergap,'Body':.18*drivergap+.36*bodygap,
           'Electronics':.18*drivergap+.36*bodygap+.32*pcbgap,'Shell':.18*drivergap+.36*bodygap+.32*pcbgap+.37*gap}.get(role,0)
        z={'Hinge':.21*lift,'Crown':.42*lift+.305*hang,'Arch':.42*lift+.15*hang,'Sling':.42*lift}.get(role,0)
        obj.location=(side*C*d,0,z-S*d)
        keyframe(obj,'location')
    def shoot(target,angle,elev,width,lens,roll,stop=4,focus=0):
        az,el=map(math.radians,(angle,elev))
        distance=width*lens/36
        pos=Vector(target)+distance*Vector((sin(az)*cos(el),-cos(az)*cos(el),sin(el)))
        point(cam,pos,target,roll)
        cam.data.lens=lens;cam.data.dof.focus_distance=distance+focus;cam.data.dof.aperture_fstop=stop
    if t<4:
        shoot((0,0,-.035),-30+t*12,8,4.91-.115*t,68,-13+2*t,5,-.35)
    elif t<6:
        v=(t-4)/2
        shoot(bandpoint(.25+.65*v,6,-6)*.01,30+12*v,33+13*v,.84+.12*v,67,-25,2.7)
    elif t<7.5:
        v=(t-6)/1.5
        shoot((.812,-.115,.103-.25*v),42-21*v,7-10*v,.82+.31*v,72,23-6*v,2.8)
    elif t<9:
        v=(t-7.5)/1.5
        shoot(cup(1,17,-15+24*v,0)*.01,43+30*v,-2-10*v,.89-.24*v,68,-21+8*v,2.3)
    elif t<29.5:
        u=ease(t,9,12.85)
        entry=t<20
        v=ease(t,12.85,16.33) if entry else 1-ease(t,22.79,25.42)
        turn=ease(v,.22,1)
        a=blend(41,-19,u) if entry else blend(-19,26,ease(t,24.85,29.5))
        aim=Vector((0,0,blend(-.08,.244,u) if entry else .244*lift-.035*(1-lift)))
        end=cup(1,-9)*.01+Vector((C*.18,0,-S*.18))
        center=aim.lerp(end,ease(v,.015,.86))
        wide=blend(3.1,6.98,u) if entry else 4.93+2.05*max(gap,.76*lift)
        shoot(aim,a,10,wide,63,blend(-2 if entry else 5,0,v),6)
        start=cam.location.copy()
        finish=end-Vector((.32*C,0,-S*.32))
        x=blend(start.x,finish.x,ease(v,0,.79))
        y=start.y*(1-v)**2.12
        z=blend(start.z,finish.z,1-(1-v)**2)
        pos=Vector((x,y,z))
        point(cam,pos,center,blend(-2 if entry else 5,0,v))
        distance=(pos-center).length
        cam.data.lens=36*distance/blend(wide,1.355,1-(1-v)**2.35)
        cam.data.dof.focus_distance=distance-.2*(1-v)**2
    else:
        v=ease(t,29.5,34.9)
        shoot((0,0,-.035),26+28*v,10+6*v,4.93+.09*v,63,5-18*v,6,-.26)
    cam.data.shift_x=-.194*ease(t,29.95,32.1)
    if os.getenv('STILLS') or os.getenv('ART'):
        cam.data.shift_x=0
        if frame==91 or frame==1000 or frame==94:
            shoot((0,0,-.025),48,14,4.96,72,-14,9,-.35)
        if frame in (91,94):
            shade.inputs[1].default_value=(.0006,.001,.002,1)
            shade.inputs[2].default_value=(.027,.033,.044,1)
            for sock in [shade.inputs[1],shade.inputs[2]]:keyframe(sock,'default_value')
            for ob,powr in [(key,300),(strip,240),(top,165),(fill,102),(under,49)]:
                ob.data.energy=powr
                keyframe(ob.data,'energy')
    r.motion_blur_shutter=.001 if os.getenv('ART') or frame in (120,121,180,181,225,226,270,271) else .34
    keyframe(sc,'render.motion_blur_shutter')
    keyframe(cam,'location','rotation_quaternion')
    keyframe(cam.data,'lens','shift_x');keyframe(cam.data.dof,'focus_distance','aperture_fstop')

for frame in sorted(set(range(1,1051,3))|{120,180,225,270,1050}):
    pose((frame-1)/30)
for name,frame in [('Outline',1),('Weave',121),('Pivot',181),('Signature',226),('Separation',271),('Pressure',481),('Return',691),('Portrait',871)]:sc.timeline_markers.new(name,frame=frame)
sc.frame_set(886)
if os.getenv('SAVE'):
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'delivery/FORM.blend'),compress=True)
if os.getenv('STILLS'):
    for name,f in [('poster',91),('hero',1000),('exploded',379),('macro',202)]:
        path=root/'delivery'/(name+'.png')
        if path.exists(): continue
        sc.frame_set(f)
        r.use_motion_blur=False
        r.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(str(path))
        im.scale(2560,1440)
        im.file_format='WEBP'
        im.filepath_raw=str(root/'web/public'/(name+'.webp'))
        im.save(quality=94)
        bpy.data.images.remove(im)
for f in os.getenv('TEST','').split():
    sc.frame_set(int(f))
    r.filepath=str(root/('tmp/'+f+'.png'))
    bpy.ops.render.render(write_still=True)
if os.getenv('RANGE'):
    sc.frame_start,sc.frame_end=map(int,os.getenv('RANGE').split('-'))
    r.filepath=str(root/'tmp/plates/f####')
    r.image_settings.file_format='JPEG';r.image_settings.quality=98
    r.use_overwrite=False
    bpy.ops.render.render(animation=True)
if os.getenv('METAL_BAKE'):
    from metal_export import bake
    bake(root,sc,cam,groups,[key,strip,top,fill,under,rimlight,diode],shade)
