"""FORM. Dimensions are millimetres. The film uses ten Blender units per metre."""
import bpy, bmesh, math, os
from math import sin,cos,pi,tau,sqrt
from mathutils import Vector, Matrix
from collections import defaultdict

web = bool(os.getenv('GLB'))
groups=defaultdict(list)
def material(name,color,metal=0,rough=.4,grain=0,sheen=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    n=m.node_tree.nodes
    link=m.node_tree.links.new
    p=n.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=rough
    p.inputs['Sheen Weight'].default_value=sheen
    if grain and not web:
        co=n.new('ShaderNodeTexCoord')
        noise=n.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=grain
        noise.inputs['Detail'].default_value=2
        coord=co.outputs['Object']
        if metal:
            stretch=n.new('ShaderNodeVectorMath')
            stretch.operation='MULTIPLY'
            stretch.inputs[1].default_value=(1,.042,1)
            link(coord,stretch.inputs[0])
            coord=stretch.outputs[0]
        link(coord,noise.inputs[0])
        bump=n.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.21 if metal else .42
        bump.inputs['Distance'].default_value=.00055 if metal else .0015
        link(noise.outputs[0],bump.inputs['Height'])
        link(bump.outputs[0],p.inputs['Normal'])
    return m

ti=material('Satin titanium',(.44,.436,.421),.86,.33,720)
edge=material('Diamond cut',(.67,.67,.68),.98,.17)
smoke=material('Ruthenium',(.095,.107,.123),.82,.285,460)
black=material('Basalt',(.015,.018,.023),.32,.34,330)
rubber=material('Seal',(.005,.006,.008),0,.55)
skin=material('Nappa',(.017,.019,.023),0,.5,410,.13)
cloth=material('Spacer knit',(.022,.024,.03),0,.69,310,.19)
thread=material('Warp',(.042,.046,.054),0,.64,320,.2)
copper=material('Voice coil',(.65,.27,.112),.86,.225)
pcb=material('Ceramic PCB',(.012,.036,.038),.38,.35)
gold=material('Contact',(.64,.42,.18),.8,.26)
foil=material('Membrane',(.12,.15,.19),.73,.27,490)
light=material('Pilot',(.55,.78,.96))
lamp=light.node_tree.nodes.get('Principled BSDF')
lamp.inputs['Emission Color'].default_value=(.48,.78,1,1)
lamp.inputs['Emission Strength'].default_value=3
I=Matrix.Identity(3)
def mesh(group,name,mat,v,f,smooth=True):
    data=bpy.data.meshes.new(name)
    data.from_pydata([Vector(x)*.01 for x in v],[],f)
    data.materials.append(mat)
    if smooth: data.polygons.foreach_set('use_smooth',[True]*len(f))
    bm=bmesh.new();bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(data);bm.free()
    obj=bpy.data.objects.new(group+'_'+name,data)
    bpy.context.collection.objects.link(obj)
    groups[group].append(obj)
    return obj

def bevel(obj,width):
    b=obj.modifiers.new('Milled radius','BEVEL')
    b.width=.01*width;b.segments=3 if web else 6;b.harden_normals=True
    obj.modifiers.new('Face normals','WEIGHTED_NORMAL')
    return obj

def block(g,n,m,c,d,r,rot=I):
    verts=[rot@Vector((i*d[0]/2,j*d[1]/2,k*d[2]/2))+Vector(c) for i in [-1,1] for j in [-1,1] for k in [-1,1]]
    obj=mesh(g,n,m,verts,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],False)
    return bevel(obj,r) if r else obj

def pipe(g,n,m,points,r,count=8,closed=False):
    vs=[];fs=[];axis=Vector((0,1,0))
    p=[Vector(x) for x in points];N=len(p)
    for i,pt in enumerate(p):
        t=(p[(i+1)%N if closed else min(i+1,N-1)]-p[i-1 if closed or i else 0]).normalized()
        if abs(axis.dot(t))>.99: axis=Vector((0,0,1)) if abs(t.z)<.9 else Vector((1,0,0))
        v=t.cross(axis).normalized();axis=v.cross(t).normalized()
        for j in range(count):
            a=tau*j/count
            vs.append(pt+r*(axis*cos(a)+v*sin(a)))
            if i or closed:
                a0=(i-1)%N*count;b=i*count;k=(j+1)%count
                fs.append((a0+j,a0+k,b+k,b+j))
    return mesh(g,n,m,vs,fs)

def sp(v,p):return math.copysign(abs(v)**p,v)
def rim(a,ry,rz,p=.86):
    return sp(cos(a),p)*ry,sp(sin(a),p)*rz

tilt=.17
C=cos(tilt);S=sin(tilt)
def cup(s,x,y=0,z=0): return Vector((s*(74+C*x+S*z),y,-55-S*x+C*z))
def section(s,g,n,m,profile,p=.86,closed=False,count=144,wrinkle=0):
    if web:count=min(count,64)
    vs=[];fs=[]
    for i,(x,ry,rz) in enumerate(profile):
        for j in range(count):
            a=tau*j/count
            y,z=rim(a,ry,rz,p)
            w=wrinkle*(.12*sin(49*a+.17*x)+.07*sin(87*a+.2*x)+.065*sin(133*a-.14*x))*(.5+.5*cos(.22*x))
            vs.append(cup(s,x+w,y+w*cos(a),z+w*sin(a)))
            if i or closed:
                h=(i-1)%len(profile)*count;k=(j+1)%count;l=i*count
                fs.append((h+j,h+k,l+k,l+j))
    if not closed: fs.extend([tuple(range(count)),tuple(range(len(vs)-count,len(vs)))])
    return mesh(g,n,m,vs,fs)

def disc(s,g,n,m,x,y,z,r,h,b=.1,count=32,axis=(1,0,0)):
    if web: count=min(count,20)
    rot=Vector((1,0,0)).rotation_difference(Vector(axis)).to_matrix()
    vs=[cup(s,*(rot@Vector((a,r*cos(tau*j/count),r*sin(tau*j/count)))+Vector((x,y,z)))) for a in [-h/2,h/2] for j in range(count)]
    fs=[(j,(j+1)%count,(j+1)%count+count,j+count) for j in range(count)]
    fs.extend([tuple(range(count)),tuple(range(count,2*count))])
    ob=mesh(g,n,m,vs,fs,False)
    return bevel(ob,b) if b else ob

def cupset(s):
    pre='R_' if s>0 else 'L_'
    shell,body,ear,driver,board,hinge=[pre+a for a in ('Shell','Body','Cushion','Driver','Electronics','Hinge')]
    def layer(g,n,m,profile,**kw): return section(s,g,n,m,profile,**kw)
    def ring(g,n,m,x,r,w,h):
        return layer(g,n,m,[(a,b,b) for a,b in [(x-h,r-w),(x-h,r),(x,r),(x+.1,r-.15),(x+.1,r-w+.15),(x,r-w)]],p=1,closed=True,count=96)
    def pin(*args,**kw):return disc(s,*args,**kw)
    rot=Matrix.Rotation(s*tilt,3,'Y')
    layer(shell,'Cover',ti,[(6.6,39.6,48.6),(6.6,40.8,49.8),(6.85,41.05,50.05),(7.2,41.1,50.1),(8.2,41,50),(10.2,40.4,49.4),(12,39.25,48.25),(13.8,37.4,46.4),(15,35,44),(15.8,32,41),(16.65,26,34),(17.25,18,24),(17.5,12,16),(17.5,4,6)])
    layer(shell,'Hairline',edge,[(6.2,40,49),(6.31,41,50),(6.56,41.12,50.12),(6.65,40.9,49.9)])
    layer(body,'Shadow gap',rubber,[(4.9,40.7,49.7),(6.28,40.7,49.7),(6.28,36.5,45.5),(4.9,36.5,45.5)],closed=True)
    layer(body,'Rim',smoke,[(-8,39,48),(-8,41.2,50.2),(-7.8,41.5,50.5),(-7.3,41.65,50.65),(4.5,41.65,50.65),(5.15,41.4,50.4),(5.35,41.1,50.1),(5.35,37,46),(4.9,36.5,45.5),(-7.4,36.5,45.5),(-8,37,46)],closed=True)
    layer(body,'Lip',edge,[(4.94,41.52,50.52),(5.1,41.48,50.48),(5.31,41.3,50.3),(5.31,40.8,49.8),(4.94,40.8,49.8)],closed=True)
    layer(ear,'Mount',black,[(-11,41.2,50.2),(-10,41.9,50.9),(-8.6,41.9,50.9),(-8.24,41.6,50.6),(-8.24,39,48),(-11,38,47)],closed=True)
    layer(ear,'Scrim',cloth,[(-12,39,48),(-10.8,39,48)])
    leather=[(-10.4,39,48),(-10.9,41.1,50.1),(-12,42,51),(-14,42.6,51.6),(-18,43,52),(-23,43,52),(-27,42.6,51.6),(-30,41.7,50.7),(-32,40,49),(-33.7,37,46),(-34.4,33,42),(-34,29,38),(-33,26,35),(-31,23.5,32.5),(-27,22,31),(-21,21.5,30.5),(-14,22,31),(-11,24,33),(-10.4,27,36)]
    layer(ear,'Pad',skin,leather,closed=True,count=400,wrinkle=1)
    for x,ry,rz,r in [(-27,42.6,51.6,.33),(-12.4,42.2,51.2,.29)]:
        pipe(ear,'Welt',black,[cup(s,x,*rim(tau*j/144,ry,rz)) for j in range(144)],r,closed=True)
    # Bespoke geometric mark on the tangent patch
    letters=[[(0,0),(0,4),(2.8,4)],[(0,2.1),(2.25,2.1)],[(5.95+1.94*cos(tau*i/48),2+2*sin(tau*i/48)) for i in range(49)],[(9.6,0),(9.6,4),(11.3,4)]+[(11.3+1.13*sin(pi*i/20),2.88+1.12*cos(pi*i/20)) for i in range(1,21)]+[(9.6,1.76)],[(11,1.76),(12.48,0)],[(14.3,0),(14.3,4),(16.32,1.26),(18.34,4),(18.34,0)]]
    for path in letters:pipe(shell,'Signature',black,[cup(s,17.51,s*(y-9.17),z-2) for y,z in path],.219,10)
    # Driver basket, suspension and spun diaphragm, negative X is inboard.
    layer(driver,'Bridge',black,[(-9.8,35,44),(-9.8,39.4,48.4),(-9.4,40.4,49.4),(-8.3,40.4,49.4),(-7.96,39.6,48.6),(-7.96,33,42)],closed=True)
    ring(driver,'Frame',ti,-7.55,32.5,4.7,2.1)
    for i in range(16):
        a=tau*i/16
        block(driver,'Spoke',smoke,cup(s,-8.7,33.5*cos(a),33.5*sin(a)),(1.7,11.5 if i%8 else 7,3),.54,rot@Matrix.Rotation(a,3,'X'))
        pin(driver,'Screw',edge,-9.78,30.2*cos(a),30.2*sin(a),.83,.4,.1,16)
        pin(driver,'Socket',black,-10,30.2*cos(a),30.2*sin(a),.43,.05,0,6)
    ring(driver,'Voice',copper,-7,27.7,1.23,1.8)
    layer(driver,'Surround',rubber,[(-7.8,26.6,26.6),(-9.2,26,26),(-9.95,25,25),(-10.15,24,24),(-9.9,23,23),(-8.5,21.7,21.7),(-7.5,21,21),(-5,21,21),(-5,26.6,26.6)],p=1,closed=True)
    layer(driver,'Cone',foil,[(-5,22,22),(-8.3,22,22),(-8.3,21,21),(-6,13,13),(-6,11,11),(-7.6,9,9),(-9,6,6),(-9.4,4,4),(-9.6,1,1)],p=1)
    for j in range(6):ring(driver,'Groove',smoke,-6.5-.32*j,13.7+1.27*j,.32,.6)
    ring(driver,'Former',edge,-5.95,11,.65,.6)
    pin(driver,'Magnet',smoke,-2.9,0,0,16.3,4,.5,72)
    layer(board,'Circuit',pcb,[(.2,34,41),(.2,35,42),(.4,35.2,42.2),(1.6,35.2,42.2),(1.8,35,42),(1.8,34,41)])
    for i in range(24):
        a=tau*i/24
        for sign,x in [(1,2.3),(-1,-.28)]:
            if web and sign<0:continue
            block(board,'IC',black,cup(s,x,26*cos(a),32*sin(a)),(.9,5 if i%3 else 8,3.8),.19,rot@Matrix.Rotation(a,3,'X'))
            pin(board,'Via',gold,x-.42 if sign<0 else x+.42,30*cos(a),37*sin(a),.68,.2,0,10)
    block(board,'Cell',black,cup(s,3.56),(3.4,34,42),1.48,rot)
    for k in range(8):
        block(board,'Flex',gold,cup(s,4.1,-19+k*.8,22),(.3,.48,10),0,rot)
    # Knurled dial and oblong rocker on the front rail
    for z in [1,-17]:
        y=-41.65*(1-(abs(z)/50.65)**(2/.86))**(.86/2)
        if z==1:
            for d,r,h,m in [(0,5.1,1.25,rubber),(-1,4.36,2.35,ti),(-2.2,3.62,.24,smoke)]:
                pin(body,'Dial',m,-1.35,y+d,z,r,h,.09,64,(0,1,0))
            if not web:
                for i in range(54):
                    a=tau*i/54
                    pin(body,'Flute',smoke,-1.35+4.32*cos(a),y-1.23,z+4.32*sin(a),.115,1.38,0,8,(0,1,0))
        else:
            for w,h,l,m in [(5,2.8,13,rubber),(4,3.6,12,ti)]:
                block(body,'Rocker',m,cup(s,-1.36,y,z),(w,h,l),1.25,rot@Matrix.Rotation(.257,3,'X'))
    pin(body,'Status',light,-1.35,-41.37,9,.58,.52,.09,18,(0,1,0))
    for j in range(-4,5):
        a=3.79+.045*j
        y,z=rim(a,40.5,49.5)
        pin(shell,'Vent',rubber,9.3,y,z,.53,.82,.04,16,(0,y,z))
    # Top swivel and a recessed, telescoping tang
    block(body,'Seat',black,(s*81.6,0,-5.0),(10,22,7),2.65)
    block(hinge,'Clevis',smoke,(s*81.8,0,.4),(10.4,21.2,9),3.7)
    for y in [-1,1]:
        for depth,r,m in [(10.5,3.7,edge),(10.87,2.9,smoke),(11.06,1.65,black)]:
            pin(hinge,'Trunnion',m,-1.6,depth*y,55.8,r,.44,.12,48,(0,1,0))
    block(hinge,'Slider',ti,(s*82,0,12.5),(5.3,15.2,22),2.39)
    for k in range(4):block(hinge,'Index',smoke,(s*84.65,0,7+k*2.7),(.1,5.7 if k==0 else 3,.32),.04)
    block(hinge,'Ferrule',black,(s*82,0,20.7),(10.6,22.4,8.2),3.18)
    block(hinge,'Collar',edge,(s*82,0,22.38),(10.68,22.54,.9),.43)
    block(hinge,'Collar base',smoke,(s*82,0,18.35),(10.45,22.2,1.9),.9)

def bandpoint(a,h,y):
    t=max(0,cos(a))
    return Vector(((82+h)*sin(a),y*(.68+.32*t**.56),23+(85+h)*cos(a)))
def crown():
    def loft(group,n,m,profile):
        vs=[];fs=[];N=96 if web else 220
        M=len(profile)
        for i in range(N+1):
            a=pi*(i/N-.5)
            for j,(h,y) in enumerate(profile):
                vs.append(bandpoint(a,h*(.58+.42*cos(a)**.65) if h<0 else h,y))
                if i:
                    k=(j+1)%M;l=i*M
                    fs.append((l-M+j,l-M+k,l+k,l+j))
        fs.extend([tuple(range(M)),tuple(range(len(vs)-M,len(vs)))])
        mesh(group,n,m,vs,fs)
    loft('Arch','Spring',smoke,[(.6,-15.5),(1,-16.2),(2.6,-16.25),(3.2,-15.5),(3.2,15.5),(2.6,16.25),(1,16.2),(.6,15.5)])
    loft('Crown','Knit',cloth,[(2.8,-15.5),(3.6,-16),(4.9,-15.3),(5.6,-13),(6.1,-9),(6.4,0),(6.1,9),(5.6,13),(4.9,15.3),(3.6,16),(2.8,15.5)])
    loft('Sling','Padding',skin,[(1,-15),(.3,-16),(-2,-16.25),(-5.5,-15.5),(-8.3,-13.75),(-10.2,-10),(-11.4,-5),(-11.6,0),(-11.4,5),(-10.2,10),(-8.3,13.75),(-5.5,15.5),(-2,16.25),(.3,16),(1,15)])
    for s in [-1,1]:
        pipe('Arch','Inlay',ti,[bandpoint(pi*(i/160-.5),2.1,s*16.19) for i in range(161)],.245)
        pipe('Sling','Seam',black,[bandpoint(pi*(i/160-.5),-2*(.58+.42*sin(pi*i/160)**.65),s*16.25) for i in range(161)],.328)
    if web:return
    # Corrugated yarn with offset courses over the fabric base
    for j in range(-27,28):
        y=j*.51
        h=6.49-.034*abs(y)-.00265*y*y
        points=[]
        for i in range(881):
            a=pi*(i/880-.5)
            points.append(bandpoint(a,h+.085*sin(.5*pi*i+pi*j),y+.116*cos(i*.5*pi+pi*j)))
        pipe('Crown','Course',thread,points,.177,5)

def build():
    for s in [1,-1]:cupset(s)
    crown()
    for g,obs in groups.items():
        bpy.ops.object.select_all(action='DESELECT')
        for ob in obs:ob.select_set(True)
        bpy.context.view_layer.objects.active=obs[0]
        bpy.ops.object.convert(target='MESH')
        bpy.ops.object.join()
        ob=bpy.context.object
        ob.name=g+'_Assembly'
        groups[g]=ob
        print(ob.name,len(ob.data.vertices),tuple(round(x,3) for x in ob.dimensions))
