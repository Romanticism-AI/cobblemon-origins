"""Unbound three resource states; original host and collision not changed."""
from pathlib import Path
from hashlib import sha256
import json,math,base64,sys,ast
from collections import defaultdict
from uuid import uuid5,NAMESPACE_URL
from itertools import product
from PIL import Image
from io import BytesIO
from argparse import ArgumentParser
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
FACES=('north','east','south','west','up','down')
PINS={
'canonical_stormfern.py':'94333d29bb51e2599a0cb25f3c7305d186d932b5a5e4a22a0856a535268ad77b','realm_harvest.py':'e0960bc80a76f7df462182703718e16fe319838897a20cb7fd768c04ae42391f','sparse_resource_binding.py':'d4bceb3c94e106d97ca0b856e69d05ae36955be141badeddf3faf9f8e2a00286','sparse_harvest_runtime.py':'456e180149e21f4d5c13e4f1f5fdd7f9f776dabd241e5946d144322c4d68fc40','economy/ember_scrape_sootcap_cook.py':'9e316b140d7c502ebbb4d65153de93f15ace774331b05638d500af0d8da76620'}
CONTEXT='ac55858878864c3d0e3a1771e515ed1e9a419392c87ffc10edbfd1a2f0a223f6'
EXPECTED={'stormfern':('Stormfern Fiber','minecraft:fern','minecraft:string',423231,500),'lockbank':('Lockbank Silt Clay','minecraft:clay','minecraft:clay_ball',423250,650),'sootcap':('Sootcap','minecraft:brown_mushroom','minecraft:nether_sprouts',None,840)}
def need(ok,msg):
 if not ok:raise ValueError(msg)
def digest(p):return sha256(p.read_bytes()).hexdigest()
def literal(path,k):
 return ast.literal_eval(next(n.value for n in ast.parse((ROOT/path).read_text()).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==k for t in n.targets)))
def write(p,d):p.write_text(json.dumps(d,indent=2)+'\n')
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def rot(v,axis,angle):
 x,y,z=v;c=math.cos(math.radians(angle));s=math.sin(math.radians(angle))
 return {'x':(x,y*c-z*s,y*s+z*c),'y':(x*c+z*s,y,-x*s+z*c),'z':(x*c-y*s,x*s+y*c,z)}[axis]
def corners(p):
 o=p['origin'];a=p['lo'];b=p['hi']
 return [tuple(x+y for x,y in zip(rot(tuple(x-y for x,y in zip(q,o)),p['axis'],p['angle']),o)) for q in product(*zip(a,b))]
def overlap(a,b):
 A=corners(a);B=corners(b)
 axis=lambda p:[rot(v,p['axis'],p['angle']) for v in ((1,0,0),(0,1,0),(0,0,1))]
 aa=axis(a);bb=axis(b)
 for v in aa+bb+[cross(x,y) for x in aa for y in bb]:
  if dot(v,v)<1e-9:continue
  p=[dot(x,v) for x in A];q=[dot(x,v) for x in B]
  if min(max(p),max(q))-max(min(p),min(q))<=1e-6:return False
 return True
def components(parts):
 remaining=set(range(len(parts)));out=[]
 while remaining:
  i=remaining.pop();q=[i];seen={i}
  while q:
   j=q.pop()
   for k in list(remaining):
    if overlap(parts[j],parts[k]):remaining.remove(k);seen.add(k);q.append(k)
  out.append(sorted(seen))
 return out
def contracts():
 need({n:digest(ROOT/n) for n in PINS}==PINS,'exact resource source pins')
 a=literal('canonical_stormfern.py','ANCHORS');need('fern\',423230,\'string\',423231,500' in (ROOT/'canonical_stormfern.py').read_text(),'fern exact identity')
 # CASES is literal, PROFILE uses dict(); independently assert exact source literal text with exact SHA pin.
 clay=literal('sparse_resource_binding.py','CASES')['Lockbank-Freight'];need(clay[2]=='clay' and clay[-1]=='Lockbank Silt Clay','clay exact signed identity')
 need("item='clay_ball',model=423250,respawn=650" in (ROOT/'sparse_harvest_runtime.py').read_text(),'clay carrier exact')
 sp='economy/ember_scrape_sootcap_cook.py';h=literal(sp,'HOST');f=literal(sp,'STAND');need(literal(sp,'COOLDOWN')==840 and "HOST:'brown_mushroom'" in (ROOT/sp).read_text() and "minecraft:nether_sprouts" in (ROOT/sp).read_text(),'Sootcap exact OFF identity')
 return {'stormfern':{'anchors':[{'label':n,'host':h,'stand':f} for n,h,f in a],'hostRooted':True},
         'lockbank':{'anchors':[{'host':clay[3],'stand':clay[4]}],'candidateSource':clay[-2],'nativeCaptureAuthority':False},
         'sootcap':{'anchors':[{'host':h,'stand':f}],'noCMD':True,'candidateOnly':True,'matureClusterRepresentsOneNode':True}}
def model(s,state,out):
 parts=s['states'][state];need(len({p['name'] for p in parts})==len(parts),'unique authored parts')
 for p in parts:
  need(p['axis'] in ('x','y','z') and p['angle'] in (-45,-22.5,0,22.5,45) and all(0<=a<b<=16 for a,b in zip(p['lo'],p['hi'])),'legal cuboid bounds')
  need(all(-1e-7<=v<=16+1e-7 for q in corners(p) for v in q),'geometry exceeds unit host footprint')
  need(p['material'] in s['palette'] and all(k in FACES and v in s['palette'] for k,v in p['faceMaterials'].items()),'material binding')
 cp=components(parts)
 need(len(cp)==(3 if s['key']=='sootcap' else 1),'disconnected authored geometry '+str([[parts[i]['name'] for i in q] for q in cp]))
 for component in cp:need(min(v[1] for i in component for v in corners(parts[i]))<=.06,'independently grounded component')
 mats=list(s['palette']);need(len(mats)<=16,'atlas tiles');im=Image.new('RGB',(64,64),'#303238')
 for index,m in enumerate(mats):
  pat=s['patterns'][m];n=len(pat);need(n in (8,16) and all(len(x)==n and set(x)<=set('01234') for x in pat),'exact manual tiles')
  pal=s['palette'][m];ox=(index%4)*16;oy=(index//4)*16
  for y in range(16):
   for x in range(16):im.putpixel((ox+x,oy+y),tuple(bytes.fromhex(pal[int(pat[y*n//16][x*n//16])])))
 raw=BytesIO();im.save(raw,'PNG');tex=raw.getvalue();ns='origins_resource_review_'+s['key']+'_'+state;ref=ns+':item/atlas';uid=lambda n:str(uuid5(NAMESPACE_URL,ns+'/'+n))
 j={'ambientocclusion':False,'gui_light':'front','display':{},'textures':{'atlas':ref,'particle':ref},'elements':[]}
 bb={'name':s['name']+' '+state+' review','meta':{'format_version':'4.10','model_format':'java_block','box_uv':False},'resolution':{'width':64,'height':64},'display':{},'elements':[],'outliner':[],'textures':[{'id':'0','name':'atlas.png','uuid':uid('atlas'),'width':64,'height':64,'uv_width':64,'uv_height':64,'source':'data:image/png;base64,'+base64.b64encode(tex).decode(),'namespace':ns,'folder':'item','mode':'bitmap','saved':True}]}
 for p in parts:
  ed={};java={}
  for side in FACES:
   i=mats.index(p['faceMaterials'].get(side,p['material']));x=i%4*16;y=i//4*16
   uv=[x+.125,y+.125,x+15.875,y+15.875];ed[side]={'uv':uv,'texture':0};java[side]={'uv':[v/4 for v in uv],'texture':'#atlas'}
  e={'from':p['lo'],'to':p['hi'],'faces':java}
  if p['angle']:e['rotation']={'axis':p['axis'],'angle':p['angle'],'origin':p['origin'],'rescale':False}
  j['elements'].append(e)
  ang=[0,0,0];ang['xyz'.index(p['axis'])]=p['angle']
  bb['elements'].append({'name':p['name'],'uuid':uid(p['name']),'type':'cube','from':p['lo'],'to':p['hi'],'origin':p['origin'],'rotation':ang,'rescale':False,'box_uv':False,'faces':ed})
 bb['outliner']=[{'name':'Original visual geometry','uuid':uid('group'),'origin':[8,8,8],'rotation':[0,0,0],'children':[e['uuid'] for e in bb['elements']],'export':True,'visibility':True}]
 # Exact Java/Edit parity including x-axis transforms, valid UV and embedded raster bytes.
 for e,b in zip(j['elements'],bb['elements'],strict=True):
  need((e['from'],e['to'])==(b['from'],b['to']),'box parity')
  r=e.get('rotation',{});angles=[0,0,0]
  if r:angles['xyz'.index(r['axis'])]=r['angle'];need(r['origin']==b['origin'] and r['rescale'] is False,'origin/rescale parity')
  need(b['rotation']==angles and b['rescale'] is False,'exact axis parity')
  for side in FACES:
   uv=b['faces'][side]['uv'];need([x/4 for x in uv]==e['faces'][side]['uv'] and b['faces'][side]['texture']==0 and e['faces'][side]['texture']=='#atlas' and all(0<=v<=64 for v in uv),'face parity')
 need(base64.b64decode(bb['textures'][0]['source'].split(',')[1],validate=True)==tex,'embedded atlas bytes')
 out.mkdir(parents=True);base=out/'assets'/ns;mp=base/'models/item/form.json';tp=base/'textures/item/atlas.png';mp.parent.mkdir(parents=True);tp.parent.mkdir(parents=True);write(mp,j);tp.write_bytes(tex);write(out/'Model.bbmodel',bb)
 pts=[c for p in parts for c in corners(p)];bounds=[[round(min(c[i] for c in pts),6),round(max(c[i] for c in pts),6)] for i in range(3)]
 return {'state':state,'cuboids':len(parts),'physicalComponents':[len(c) for c in cp],'faces':len(parts)*6,'boundsXYZ':bounds,'nativeBlockUnits':[[round(a/16,6),round(b/16,6)] for a,b in bounds],'modelSHA256':digest(mp),'atlasSHA256':digest(tp)}
def export(out):
 src=HERE/'manual.json';d=json.loads(src.read_text());c=contracts();ctx=HERE/'context.json';need(digest(ctx)==CONTEXT,'exact scene witnesses');context=json.loads(ctx.read_text())
 need(d['schema']=='origins/native-resource-form-review/1' and d['reviewOnly'] is True and {s['key'] for s in d['studies']}==set(EXPECTED),'exact three reviews')
 out.mkdir();rows=[]
 for s in d['studies']:
  k=s['key'];name,host,carrier,cmd,cd=EXPECTED[k];need(s['name']==name and context['items'][k]['hostBlock']==host,'exact identity and actual native host')
  states=[model(s,state,out/k/state) for state in ('available','recovering')]
  need(states[0]['cuboids']>states[1]['cuboids'],'state geometry changed')
  rows.append({'key':k,'name':name,'host':host,'carrier':carrier,'candidateCMD':cmd,'recoveryTicks':cd,'contract':c[k],'contextHost':context['items'][k]['host'],'contextStand':context['items'][k]['stand'],'states':states,'placement':s['placement']})
 r={'reviewOnly':True,'runtimeChanged':False,'nativeClientObserved':False,'activeSelectorAssigned':False,'collisionChanged':False,'actualPlacementClaimed':False,'actualOcclusionClaimed':False,'sourceSHA256':digest(src),'contextSHA256':CONTEXT,'items':rows}
 write(out/'Proof.json',r);return r
if __name__=='__main__':
 ap=ArgumentParser();ap.add_argument('out',type=Path);a=ap.parse_args();export(a.out)
