from pathlib import Path
import json
import struct
import sys

import bpy
from mathutils import Matrix, Vector

stage, file, output = map(Path,sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene


def xyz(v):
    return Vector((v[2],v[0],v[1]))


def mat(name,diffuse=None,metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    bsdf=m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Roughness'].default_value=.43
    bsdf.inputs['Metallic'].default_value=metal
    if diffuse is None:
        vc=m.node_tree.nodes.new('ShaderNodeVertexColor');vc.layer_name='PackedColor'
        m.node_tree.links.new(vc.outputs['Color'],bsdf.inputs['Base Color'])
    else:
        bsdf.inputs['Base Color'].default_value=(*diffuse,1)
    return m


def srgb_linear(c):
    return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4


materials={3:mat('Steel',(.43,.48,.54),.65),4:mat('Dark',(.037,.045,.055),.2),
           5:mat('Cab glass',(.041,.064,.089),.50),10:mat('Packed vertex color')}


def unpack(path):
    data=path.read_bytes()
    _,_,n,p,v,i=struct.unpack_from('<4s5I',data)
    first_primitive=24+64*n
    first_vertex=first_primitive+20*p
    first_index=first_vertex+28*v
    nodes=[struct.unpack_from('<32si7f',data,24+64*k) for k in range(n)]
    prims=[struct.unpack_from('<5I',data,first_primitive+20*k) for k in range(p)]
    vertices=[struct.unpack_from('<6f4B',data,first_vertex+28*k) for k in range(v)]
    indices=struct.unpack_from(f'<{i}I',data,first_index)
    names=[];positions=[]
    for node in nodes:
        name, parent, x,y,z, *_ = node
        names.append(name.rstrip(b'\0').decode())
        positions.append(Vector((x,y,z))+(positions[parent] if parent>=0 else Vector()))
    return names,positions,prims,vertices,indices


def draw(path, shovel=False):
    names,positions,prims,verts,indices=unpack(path)
    for node,slot,first,count,base in prims:
        name=names[node]
        local_ids=indices[first:first+count]
        verts_used=list(dict.fromkeys(local_ids))
        mapped={value:i for i,value in enumerate(verts_used)}
        faces=[tuple(mapped[q] for q in local_ids[i:i+3]) for i in range(0,count,3)]
        key='bracket' if shovel else name
        coords=[]; normals=[]
        for i in verts_used:
            px,py,pz,nx,ny,nz,*_=verts[base+i]
            coords.append(xyz((px,py,pz)))
            normals.append(xyz((nx,ny,nz)).normalized())
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(coords,[],faces)
        obj=bpy.data.objects.new(name,mesh);scene.collection.objects.link(obj)
        objects.append((obj,key))
        mesh.materials.append(materials[slot])
        for face in mesh.polygons:face.use_smooth=True
        mesh.use_auto_smooth=True;mesh.normals_split_custom_set_from_vertices(normals)
        if slot==10:
            layer=mesh.color_attributes.new(name='PackedColor',type='FLOAT_COLOR',domain='POINT')
            for entry,i in zip(layer.data,verts_used):
                entry.color=tuple(srgb_linear(c/255) for c in verts[base+i][6:9])+(1,)


objects=[]


def ram_bindings(rows):
    other_eye, across, sleeves = {}, {}, {}
    for row in rows:
        barrel, rod = row['barrel'], row['rod']
        other_eye[barrel], other_eye[rod] = rod, barrel
        across[barrel] = across[rod] = row['across']
        if 'sleeve' in row:
            sleeves[row['sleeve']] = (barrel, rod)
    return other_eye, across, sleeves


def update(frames):
    locations = {key: Vector(frame[0]) for key, frame in frames.items()}
    for obj, key in objects:
        # Native pinned_ram moves a free sleeve to the midpoint of the two
        # articulated pins, not the sleeve node's unposed storage position.
        ram_part = sleeves[key][0] if key in sleeves else key
        position = locations[ram_part]
        _, yaw, pitch = frames[ram_part]
        rotation = Matrix.Rotation(yaw,3,'Y') @ Matrix.Rotation(pitch,3,'X')
        x, y, z = rotation.col
        if key in sleeves:
            barrel, rod = sleeves[key]
            position = locations[barrel].lerp(locations[rod], .5)
        if ram_part in other_eye:
            x = rotation.col['xyz'.index(across[ram_part])]
            z = (locations[other_eye[ram_part]] - locations[ram_part]).normalized()
            y = z.cross(x).normalized()
            x = y.cross(z).normalized()
        basis = Matrix((xyz(z),xyz(x),xyz(y))).transposed().to_4x4()
        basis.translation = xyz(position)
        obj.matrix_world = basis

bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-.055))
bpy.context.object.data.materials.append(mat('Floor',(.20,.24,.28)))


def point(ob,pos):
    ob.rotation_euler=(Vector(pos)-ob.location).to_track_quat('-Z','Y').to_euler()


scene.world=bpy.data.worlds.new('Studio');scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.24,.27,.33,1)
scene.world.node_tree.nodes.get('Background').inputs[1].default_value=1.0
for location,power,size,rgb in [((3,-4,8),1550,6,(1,.9,.76)),((-4,3,7),2200,5,(.63,.8,1)),((2,6,5),1300,5,(.86,.94,1))]:
    l=bpy.data.lights.new('Area','AREA');l.energy=power;l.size=size;l.color=rgb
    ob=bpy.data.objects.new('Area',l);scene.collection.objects.link(ob)
    ob.location=location;point(ob,(.1,0,1.3))
ob=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));scene.collection.objects.link(ob)
scene.camera=ob
ob.data.type='ORTHO'
scene.render.engine='BLENDER_EEVEE'
scene.eevee.taa_render_samples=12
scene.eevee.use_gtao=True
scene.render.resolution_x=1500
scene.render.resolution_y=720
scene.render.resolution_percentage=100
data=json.loads(file.read_text())
other_eye, across, sleeves = ram_bindings(data['rams'])
views={
    'carry': ((1,-15,2.7),(0,0,1.7),8.35),
    'dump': ((0,-15,2.45),(-1.12,0,1.56),9.9),
    'reach': ((-5,-14,5),(-1.96,0,1.36),12.25),
    'swing': ((-8,-10,5),(-.65,.5,1.42),10.45),
    'base': ((-6,0,.24),(-1.90,0,.58),1.95),
}
draw(stage / data.get('mesh', 'jcb_3cx.mesh'))
draw(stage/'jcb_3cx_shovel.mesh',True)
for label,frames in data['views'].items():
    update(frames)
    cam,focus,ob.data.ortho_scale=views[label]
    ob.location=cam
    point(ob,focus)
    scene.render.filepath=str(output.resolve()/(label+'.png'))
    bpy.ops.render.render(write_still=True)

if 'motion' in data:
    scene.render.fps=24
    scene.frame_start=1
    scene.frame_end=len(data['motion'])
    scene.render.resolution_x=1440
    scene.eevee.taa_render_samples=8
    scene.render.image_settings.file_format='FFMPEG'
    scene.render.ffmpeg.format='MPEG4'
    scene.render.ffmpeg.codec='H264'
    scene.render.ffmpeg.constant_rate_factor='HIGH'
    scene.render.filepath=str(output.resolve()/'3cx-motion.mp4')
    ob.data.ortho_scale=12.65
    ob.location=(-2,-18,3.8)
    point(ob,(-2,0,1.66))

    def apply_frame(scene):
        update(data['motion'][scene.frame_current-1])

    bpy.app.handlers.frame_change_pre.append(apply_frame)
    bpy.ops.render.render(animation=True)

