"""Private original-only orthographic and source-facing studio views. No Anvil context."""
import bpy,math,json,sys
from pathlib import Path
from mathutils import Vector,Matrix
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent))
from render_rift_scepter import box_face,SIDES,aim,area
root,out=map(Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(exist_ok=False)
def xyz(p):return Vector((p[0]/16,p[2]/16,p[1]/16))
def geometry(model,tex):
    material=bpy.data.materials.new('Original authored pixel atlas');material.use_nodes=True
    texture=material.node_tree.nodes.new('ShaderNodeTexImage');texture.interpolation='Closest';texture.image=bpy.data.images.load(str(tex))
    bsdf=material.node_tree.nodes.get('Principled BSDF');bsdf.inputs['Roughness'].default_value=.88
    material.node_tree.links.new(texture.outputs['Color'],bsdf.inputs['Base Color'])
    verts=[];quads=[];uvs=[]
    for p in model['elements']:
        r=p.get('rotation');center=Vector(tuple((a+b)/2 for a,b in zip(p['from'],p['to'])))
        if r:
            o=Vector(r['origin']);R=Matrix.Rotation(math.radians(r['angle']),3,r['axis'].upper());center=o+R@(center-o)
        for side in SIDES:
            V=[]
            for q in box_face(p['from'],p['to'],side):
                v=Vector(q)
                if r:v=o+R@(v-o)
                V.append(xyz(v))
            u0,v0,u1,v1=p['faces'][side]['uv'];u=[(a/16,1-b/16) for a,b in [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]]
            direction=sum(V,Vector((0,0,0)))/4-xyz(center)
            if (V[1]-V[0]).cross(V[2]-V[0]).dot(direction)<0:V.reverse();u.reverse()
            n=len(verts);verts.extend(V);quads.append(tuple(range(n,n+4)));uvs.extend(u)
    mesh=bpy.data.meshes.new('Original exact Siltbud model');mesh.from_pydata(verts,[],quads);mesh.update();uv=mesh.uv_layers.new()
    for loop,p in zip(uv.data,uvs,strict=True):loop.uv=p
    ob=bpy.data.objects.new('Siltbud visual candidate',mesh);bpy.context.collection.objects.link(ob);mesh.materials.append(material)
for state in ('available','recovering'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    geometry(json.loads(next((root/state).rglob('form.json')).read_text()),next((root/state).rglob('atlas.png')))
    # Neutral studio slab only. Actual native moss block texture or adjacent terrain not asserted.
    bpy.ops.mesh.primitive_cube_add(size=1,location=(.5,.5,-.11));slab=bpy.context.object;slab.scale=(1,1,.22)
    m=bpy.data.materials.new('Neutral reference footprint');m.diffuse_color=(.22,.28,.21,1);slab.data.materials.append(m)
    scene=bpy.context.scene;scene.world=bpy.data.worlds.new('Review');scene.world.use_nodes=True
    scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.55
    scene.render.engine='CYCLES';scene.cycles.samples=16;scene.cycles.use_denoising=False;scene.cycles.device='CPU';scene.render.threads_mode='FIXED';scene.render.threads=2
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.film_transparent=True
    scene.render.resolution_x=320;scene.render.resolution_y=320;scene.render.resolution_percentage=100
    area((3,-4,5),240,(1,.94,.85),4);area((-2,3,4),110,(.88,.93,1),3)
    for label,pos,target,orth in [('threequarter',(2.7,-3.2,2.7),(.5,.5,.35),1.65),('reverse',(-2.7,3.2,2.7),(.5,.5,.35),1.65),('source_facing',(1.5,.5,1.62),(.5,.5,.38),None)]:
        data=bpy.data.cameras.new('Review');data.type='ORTHO' if orth else 'PERSP'
        if orth:data.ortho_scale=orth
        else:data.lens=27
        cam=bpy.data.objects.new('Review',data);bpy.context.collection.objects.link(cam);cam.location=pos;aim(cam,target);scene.camera=cam
        scene.render.filepath=str((out/(state+'-'+label+'.png')).resolve());bpy.ops.render.render(write_still=True)
