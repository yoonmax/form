"""Bake the evaluated Blender geometry, optical bench and studio to Metal buffers."""
import numpy as np
from mathutils import Vector

def bake(root,sc,cam,groups,lights,shade):
    out=root/'tmp'
    out.mkdir(exist_ok=True)
    with (out/'mesh.bin').open('wb') as file:
        for i,ob in enumerate(groups.values()):
            me=ob.data
            me.calc_loop_triangles()
            def get(items,attr,channels=3,dtype=np.float32):
                data=np.empty(len(items)*channels,dtype=dtype)
                items.foreach_get(attr,data)
                return data.reshape(-1,channels)
            co=get(me.vertices,'co')
            normal=get(me.corner_normals,'vector')
            vert=get(me.loops,'vertex_index',1,np.int32).ravel()
            loops=get(me.loop_triangles,'loops',3,np.int32).ravel()
            faces=get(me.loop_triangles,'material_index',1,np.int32).ravel()
            info=[]
            for m in me.materials:
                p=m.node_tree.nodes.get('Principled BSDF').inputs
                fabric=m.name in ('Spacer knit','Nappa','Warp')
                style=1 if fabric else 2 if m.name=='Pilot' else 3 if m.name in ('Satin titanium','Ruthenium') else 0
                info.append([*p['Base Color'].default_value[:3],style,p['Metallic'].default_value,p['Roughness'].default_value])
            col=np.array(info,np.float32)[faces].repeat(3,axis=0)
            a=np.column_stack((co[vert[loops]],np.full(len(loops),i,np.float32),normal[loops],col[:,4],col[:,:3],col[:,5],col[:,3],np.zeros((len(loops),3),np.float32)))
            a.tofile(file)
    with (out/'stage.bin').open('wb') as file:
        for f in range(sc.frame_start,sc.frame_end+1):
            sc.frame_set(f)
            stage=np.zeros((64,4),np.float32)
            def vec(j,v,w=0):stage[j]=[*v,w]
            def basis(j,obj):
                for k,axis in enumerate(((1,0,0),(0,1,0),(0,0,1))):
                    vec(j+k,obj.matrix_world.to_quaternion()@Vector(axis))
            vec(0,cam.location,cam.data.lens/36)
            basis(1,cam)
            stage[4]=[cam.data.shift_x,cam.data.dof.focus_distance,cam.data.lens*.0005/cam.data.dof.aperture_fstop,sc.render.motion_blur_shutter]
            for i,ob in enumerate(groups.values()):vec(5+i,ob.location)
            for i,l in enumerate(lights):
                j=21+5*i
                vec(j,l.location,l.data.energy)
                basis(j+1,l)
                stage[j+1,3]=l.data.size*.5
                stage[j+2,3]=l.data.size_y*.5
                vec(j+4,l.data.color)
            for i in [1,2]:stage[55+i]=shade.inputs[i].default_value
            stage[58,0]=f
            stage.tofile(file)
