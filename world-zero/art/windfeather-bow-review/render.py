"""Offline studio projection with exact rotated cuboids; not client footage."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import render_cistern_fitting as r
if not bpy.app.background:raise SystemExit('Use a fresh Blender background process')
args=sys.argv[sys.argv.index('--')+1:]
if len(args) not in (2,3) or (len(args)==3 and args[2] not in ('idle','draw')):raise SystemExit('Pass source directory, output directory, and optional idle/draw state')
p,out=map(Path,args[:2]);state=args[2] if len(args)==3 else 'idle';out.mkdir(parents=True,exist_ok=False)
doc=json.load(open(p/('windfeather_'+state+'.json')))
bpy.ops.wm.read_factory_settings(use_empty=True)
material=bpy.data.materials.new('Windfeather original atlas');material.use_nodes=True
tex=material.node_tree.nodes.new('ShaderNodeTexImage');tex.interpolation='Closest';tex.image=bpy.data.images.load(str(p/'windfeather.png'))
bsdf=material.node_tree.nodes.get('Principled BSDF');bsdf.inputs['Roughness'].default_value=.9
material.node_tree.links.new(tex.outputs['Color'],bsdf.inputs['Base Color'])
verts=[];faces=[];uvs=[]
for part in doc['elements']:
    a,b=part['from'],part['to'];angle=math.radians(part['rotation']['angle']);c,s=math.cos(angle),math.sin(angle);ox,oy,_=part['rotation']['origin']
    for name in r.SIDES:
        points=r.box_face(a,b,name);v=[]
        for x,y,z in points:
            X=ox+c*(x-ox)-s*(y-oy);Y=oy+s*(x-ox)+c*(y-oy)
            v.append(Vector(((X-8)/4,(z-8)/4,(Y-8)/4)))
        u0,v0,u1,v1=part['faces'][name]['uv'];uv=[(u/16,1-w/16) for u,w in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))]
        base=len(verts);verts.extend(v);faces.append(tuple(range(base,base+4)));uvs.extend(uv)
mesh=bpy.data.meshes.new('Windfeather exact rotated elements');mesh.from_pydata(verts,[],faces);mesh.update();uv=mesh.uv_layers.new()
for loop,pnt in zip(uv.data,uvs,strict=True):loop.uv=pnt
obj=bpy.data.objects.new('Windfeather Shears',mesh);bpy.context.collection.objects.link(obj);mesh.materials.append(material)
scene=bpy.context.scene;scene.world=bpy.data.worlds.new('Review');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=False
scene.render.resolution_x=384;scene.render.resolution_y=384;scene.render.resolution_percentage=100
scene.render.threads_mode='FIXED';scene.render.threads=2;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.film_transparent=True
cam=bpy.data.cameras.new('Orthographic');cam.type='ORTHO';cam.ortho_scale=4.6;ob=bpy.data.objects.new(cam.name,cam);bpy.context.collection.objects.link(ob);scene.camera=ob
r.area((-5,-7,8),1200,(1,.89,.76),6);r.area((5,6,5),1000,(.72,.79,1),5);r.area((4,-5,-1),220,(.84,.8,1),4)
for name,loc in [('front',(0,-12,0)),('oblique-right',(-5,-10,3)),('oblique-left',(5,-10,3)),('rear',(5,10,3))]:
    ob.location=loc;r.aim(ob,(0,0,0));scene.render.filepath=str((out/(name+'.png')).resolve());bpy.ops.render.render(write_still=True)
