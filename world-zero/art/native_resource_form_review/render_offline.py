"""Actual Blender isolated and native-context review; official textures are private reference only."""
from pathlib import Path
import sys,json,math
from zipfile import ZipFile
from hashlib import sha1
import bpy
from mathutils import Vector,Matrix
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent))
from render_rift_scepter import box_face,SIDES,aim,area
R=Path(sys.argv[sys.argv.index('--')+1]);CLIENT=Path(sys.argv[sys.argv.index('--')+2]);OUT=Path(sys.argv[sys.argv.index('--')+3])
assert sha1(CLIENT.read_bytes()).hexdigest()=='30c73b1c5da787909b2f73340419fdf13b9def88'
OUT.mkdir();stock=OUT/'private-stock-textures';stock.mkdir()
TEX=['stone','dirt','andesite','clay','tuff','polished_tuff','basalt_side','basalt_top','blackstone','blackstone_top','calcite','podzol_top','podzol_side','fern','brown_mushroom']
with ZipFile(CLIENT) as z:
 for k in TEX:
  path='assets/minecraft/textures/block/'+k+'.png'
  if path not in z.namelist():continue
  (stock/(k+'.png')).write_bytes(z.read(path))
CTX=json.loads((HERE/'context.json').read_text())['items']
def mat(name,path,alpha=False,tint=None):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes.new('ShaderNodeTexImage');n.interpolation='Closest';n.image=bpy.data.images.load(str(path));b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Roughness'].default_value=.86
 links=m.node_tree.links
 if tint:
  mix=m.node_tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(*tint,1);links.new(n.outputs['Color'],mix.inputs[1]);links.new(mix.outputs[0],b.inputs['Base Color'])
 else:links.new(n.outputs['Color'],b.inputs['Base Color'])
 if alpha:
  tr=m.node_tree.nodes.new('ShaderNodeBsdfTransparent');mx=m.node_tree.nodes.new('ShaderNodeMixShader');links.new(n.outputs['Alpha'],mx.inputs[0]);links.new(tr.outputs[0],mx.inputs[1]);links.new(b.outputs[0],mx.inputs[2]);links.new(mx.outputs[0],m.node_tree.nodes.get('Material Output').inputs[0])
 return m
def make_mesh(name,verts,quads,uvs,mats,mi):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],quads);mesh.update();d=mesh.uv_layers.new(name='Authored UV')
 for loop,point in zip(d.data,uvs,strict=True):loop.uv=point
 ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
 for m in mats:mesh.materials.append(m)
 for q,i in zip(mesh.polygons,mi,strict=True):q.material_index=i
 return ob
def xyz(q):return Vector((q[0]/16,q[2]/16,q[1]/16))
def geometry(model,material):
 verts=[];quads=[];uvs=[]
 for p in model['elements']:
  r=p.get('rotation')
  for side in SIDES:
   V=[]
   for q in box_face(p['from'],p['to'],side):
    v=Vector(q)
    if r:
     o=Vector(r['origin']);v=o+Matrix.Rotation(math.radians(r['angle']),3,r['axis'].upper())@(v-o)
    V.append(xyz(v))
   u0,v0,u1,v1=p['faces'][side]['uv'];u=[(a/16,1-b/16) for a,b in [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]]
   # box_face orientation already follows its side; correct winding against actual center.
   center=Vector(tuple((a+b)/2 for a,b in zip(p['from'],p['to'])))
   if r:
    o=Vector(r['origin']);center=o+Matrix.Rotation(math.radians(r['angle']),3,r['axis'].upper())@(center-o)
   direction=sum(V,Vector((0,0,0)))/4-xyz(center)
   if (V[1]-V[0]).cross(V[2]-V[0]).dot(direction)<0:V.reverse();u.reverse()
   n=len(verts);verts.extend(V);quads.append(tuple(range(n,n+4)));uvs.extend(u)
 return make_mesh('Original authored cubes',verts,quads,uvs,[material],[0]*len(quads))
def stock_name(block,side):
 k=block.removeprefix('minecraft:')
 if k=='basalt':return 'basalt_top' if side in ('up','down') else 'basalt_side'
 if k=='podzol':return 'podzol_top' if side=='up' else ('dirt' if side=='down' else 'podzol_side')
 if k=='blackstone' and side in ('up','down') and (stock/'blackstone_top.png').exists():return 'blackstone_top'
 return k
def context(key,show_host):
 cells=CTX[key]['relativeCells'];verts=[];quads=[];uv=[];materials=[];indices={};mi=[]
 for x,y,z,b in cells:
  if (x,y,z)==(0,0,0) and (not show_host or b in ('minecraft:fern','minecraft:brown_mushroom')):continue
  for side in SIDES:
   k=stock_name(b,side)
   if k not in indices:
    p=stock/(k+'.png');assert p.is_file(),k;indices[k]=len(materials);materials.append(mat('Private stock '+k,p))
   vs=[xyz(q) for q in box_face((16*x,16*y,16*z),(16*x+16,16*y+16,16*z+16),side)];center=Vector((x+.5,z+.5,y+.5));u=[(0,1),(1,1),(1,0),(0,0)]
   if (vs[1]-vs[0]).cross(vs[2]-vs[0]).dot(sum(vs,Vector((0,0,0)))/4-center)<0:vs.reverse();u.reverse()
   n=len(verts);verts.extend(vs);quads.append(tuple(range(n,n+4)));uv.extend(u);mi.append(indices[k])
 make_mesh('Private exact Anvil context',verts,quads,uv,materials,mi)
 if show_host and key in ('stormfern','sootcap'):
  k='fern' if key=='stormfern' else 'brown_mushroom';m=mat('Private stock crossed '+k,stock/(k+'.png'),True,(.48,.72,.36) if key=='stormfern' else None)
  size=.9 if key=='stormfern' else .75;lo=(1-size)/2;hi=1-lo;h=1 if key=='stormfern' else .85
  vs=[(lo,lo,0),(hi,hi,0),(hi,hi,h),(lo,lo,h),(lo,hi,0),(hi,lo,0),(hi,lo,h),(lo,hi,h)]
  make_mesh('Private stock crossed plant comparator',[Vector(v) for v in vs],[(0,1,2,3),(4,5,6,7)],[(0,0),(1,0),(1,1),(0,1)]*2,[m],[0,0])
def setup():
 scene=bpy.context.scene;scene.world=bpy.data.worlds.new('Review');scene.world.use_nodes=True;scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.15,.17,.19,1);scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.6
 scene.render.engine='CYCLES';scene.cycles.samples=9;scene.cycles.use_denoising=False;scene.cycles.device='CPU';scene.render.threads_mode='FIXED';scene.render.threads=2;scene.render.resolution_x=300;scene.render.resolution_y=300;scene.render.resolution_percentage=100;scene.view_settings.view_transform='Standard';scene.render.image_settings.file_format='PNG'
 area((3,-4,5),220,(1,.94,.85),4);area((-2,3,4),110,(.88,.93,1),3)
 return scene
def cam(scene,pos,target,ortho=None):
 c=bpy.data.cameras.new('Review camera');c.type='ORTHO' if ortho else 'PERSP'
 if ortho:c.ortho_scale=ortho
 else:c.lens=28
 ob=bpy.data.objects.new('Review camera',c);bpy.context.collection.objects.link(ob);ob.location=pos;aim(ob,target);scene.camera=ob
for key,w in CTX.items():
 for state in ('stock','available','recovering'):
  for mode in (('context',) if state=='stock' else ('isolated','context')):
   bpy.ops.wm.read_factory_settings(use_empty=True)
   if state!='stock':
    model=next((R/key/state).rglob('form.json'));texture=next((R/key/state).rglob('atlas.png'));geometry(json.loads(model.read_text()),mat('Original authored node',texture))
   if mode=='context':context(key,state=='stock')
   scene=setup()
   if mode=='isolated':cam(scene,(2.7,-3.2,2.7),(.5,.5,.43),1.62)
   else:
    h=w['host'];f=w['stand'];relative=[a-b for a,b in zip(f,h)];eye=(relative[0]+.5,relative[2]+.5,relative[1]+1.62);cam(scene,eye,(.5,.5,.4 if key!='lockbank' else .87))
   scene.render.filepath=str(OUT/(key+'-'+state+'-'+mode+'.png'));bpy.ops.render.render(write_still=True)
