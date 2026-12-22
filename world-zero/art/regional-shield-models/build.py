"""Nine original editable Warrior shield concept models; no CMD or resource-pack selector."""
from argparse import ArgumentParser
from base64 import b64encode
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from uuid import uuid5,NAMESPACE_URL
import json,sys
from PIL import Image
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'rootweave-curved-model-review'))
from model import bounds,corners,overlaps
INDEX_SHA='9d03b41b544b30779969c0d8b13b87dd9ff84ec381475beed6bc67737b1170c0'
MATS=('wood','metal','cloth','gem','gemlight','gemdark','stone','stonedark','string','blade','edgelight','bronze')
FACES=('north','east','south','west','up','down')
PAL={
'articuno':{'wood':('4c3b31','765c44','a38765','c8ac80'),'metal':('52616a','728b8d','a7c2c3','d5e4d5'),'cloth':('34444d','617984','8aabb3','bacad0'),'gem':('5a879b','82b5c2','bdd6d2','edf2dd'),'gemlight':('8baabd','a8d4dd','d5e9df','faf9dd'),'gemdark':('45687a','568b9f','7aa5b4','a9c7c8'),'blade':('48677b','7594a5','a6c9d3','e1eae3'),'edgelight':('8da9b9','c8e0e4','e5f1eb','f8f6e2'),'bronze':('695748','9c825c','c0a67b','e1cb9b')},
'zapdos':{'wood':('514033','735b42','a48a58','c7b17d'),'metal':('66513e','8d754b','b29c60','e2ca8d'),'cloth':('344b3e','596f51','839b6d','b5c28a'),'string':('776b50','9d956f','c4bd9a','eee3b0'),'blade':('556953','819468','a7b68c','d5d4a6'),'edgelight':('8f9b70','b8c394','dce4b5','f1e1bd'),'bronze':('68513d','95754a','c5a45d','f1cb8d'),'gem':('527b6c','79a796','aecbb4','e1e8c2')},
'moltres':{'wood':('4b3335','7a4b40','a06b50','c38e65'),'metal':('533e3c','8a5b49','b98259','e7b184'),'cloth':('423840','6c4e51','997062','c0997e'),'stone':('48434a','68616a','8c8483','b6a8a0'),'stonedark':('39343a','58515b','77717a','979093'),'blade':('39313f','625161','8b7680','b6a297'),'edgelight':('6b5b66','a08b8d','d5bcb0','ebceb4'),'bronze':('61483d','a26b45','ca905b','f0c28a'),'gem':('80453c','b66d45','e8a466','ffe3ae')}}
PAT={
'wood':('12233121','12232121','11232111','12232121','12222121','12232121','11222111','11232111'),
'metal':('33333333','32222221','22222211','22221111','22222111','22111110','11111110','00000000'),
'cloth':('22111122','33222233','11111111','00000000','22111122','33222233','11111111','00000000'),
'gem':('33322222','33332222','23322221','23222211','22222111','22221110','12211100','11111000'),
'gemlight':('33333322','33333322','33332222','33332222','33322221','33222211','32222111','22221111'),
'gemdark':('22222221','22222211','22221111','22111110','21111100','11111000','11110000','11000000'),
'stone':('22222111','21322111','21222211','21221111','22221110','22111210','11111210','11111100'),
'stonedark':('22111111','22211100','12111100','11221111','11211100','11111100','11111110','11000000'),
'string':('33333333',)*8,'blade':('33322221','33322221','33222221','33222211','32222211','32222111','22222111','22221110'),'edgelight':('33333333','33333332','33333332','33333322','33333222','33332222','33322221','33222221'),'bronze':('33333332','33222221','32222211','22222211','22221111','22111110','11111000','00000000')}
def need(v,m):
 if not v:raise ValueError(m)
def digest(raw):return sha256(raw).hexdigest()
def validate(parts,pal):
 need(10<=len(parts)<=30 and len({p[0] for p in parts})==len(parts),'named geometry')
 for part in parts:
  name,g,mat,c,s,a=part;lo,hi=bounds(part)
  need(mat in pal and a in (-45,-22.5,0,22.5,45) and all(0<x<y<16 for x,y in zip(lo,hi)) and all(0<x<16 and 0<y<16 for x,y in corners(part)),'bounds '+name)
 for i,p in enumerate(parts):
  for q in parts[i+1:]:
   if overlaps(p,q):
    a,b=bounds(p);c,d=bounds(q);need(min(abs(a[2]-c[2]),abs(b[2]-d[2]))>1e-4,'coplanar '+p[0]+' '+q[0])
 seen={0};q=[0]
 for i in q:
  for j in range(len(parts)):
   if j not in seen and overlaps(parts[i],parts[j]):seen.add(j);q.append(j)
 need(len(seen)==len(parts),'disconnected solid')
 return seen
def atlas(pal):
 im=Image.new('RGB',(128,128),'#30343b')
 # Independent literal material swatch, directional faces; no generated noise or imported art.
 for j,mat in enumerate(MATS):
  if mat not in pal:continue
  for i,shift in enumerate((0,-1,-1,0,1,-1)):
   for y,r in enumerate(PAT[mat]):
    for x,v in enumerate(r):
     im.putpixel((i*8+x,j*8+y),tuple(bytes.fromhex(pal[mat][min(3,max(0,int(v)+shift))])))
 b=BytesIO();im.save(b,format='PNG',compress_level=9);return b.getvalue()
def build(spec):
 parts=spec['parts'];pal=PAL[spec['realm']];validate(parts,pal);tex=atlas(pal)
 slug=spec['identity'].split('/')[1];ns='origins_shield_model_review';ref=ns+':item/'+slug
 uu=lambda n:str(uuid5(NAMESPACE_URL,spec['identity']+'/'+n))
 ds={k:dict(rotation=r,translation=t,scale=[s]*3) for k,(r,t,s) in spec['poses'].items()}
 game=[];editor=[];groups=defaultdict(list)
 for n,g,mat,c,s,a in parts:
  lo,hi=bounds((n,g,mat,c,s,a));y=MATS.index(mat)*8;uv={f:[8*i+.125,y+.125,8*i+7.875,y+7.875] for i,f in enumerate(FACES)}
  game.append({'from':lo,'to':hi,'rotation':{'origin':c,'axis':'z','angle':a,'rescale':False},'faces':{f:{'uv':[v/8 for v in uv[f]],'texture':'#0'} for f in FACES}})
  editor.append({'name':n,'type':'cube','uuid':uu(n),'from':lo,'to':hi,'origin':c,'rotation':[0,0,a],'box_uv':False,'faces':{f:{'uv':uv[f],'texture':0} for f in FACES}})
  groups[g].append(uu(n))
 bb={'name':spec['label'],'meta':{'format_version':'4.10','model_format':'java_block','box_uv':False},'resolution':{'width':128,'height':128},'elements':editor,'display':ds,'textures':[{'id':'0','uuid':uu('texture'),'name':slug+'.png','width':128,'height':128,'uv_width':128,'uv_height':128,'namespace':ns,'folder':'item','mode':'bitmap','internal':True,'source':'data:image/png;base64,'+b64encode(tex).decode()}],'outliner':[{'name':g,'uuid':uu(g),'origin':[8,8,8],'children':ids,'export':True,'visibility':True} for g,ids in groups.items()]}
 return bb,{'gui_light':'front','textures':{'0':ref,'particle':ref},'display':ds,'elements':game},tex
def export(index,out):
 raw=index.read_bytes();need(digest(raw)==INDEX_SHA,'exact inactive native index')
 j=json.loads(raw);need(not j['nativeIssuance'] and len(j['rows'])==126,'inactive native index')
 rr={r['identity']:r for r in j['rows']};src=(HERE/'geometry.json').read_bytes();d=json.loads(src)
 need(d['conceptOnly'] and len(d['models'])==9,'exact review geometry')
 out.mkdir(exist_ok=False,parents=True);proof={'schema':'origins/regional-shield-model-review/1','geometrySHA256':digest(src),'basicNativeIndexSHA256':INDEX_SHA,'models':{},'mounted':False,'nativeClientVerified':False,'customModelDataAssigned':False}
 for s in d['models']:
  r=rr[s['identity']];need((r['label'],r['slot'],r['roleMask'],r['tier'])==(s['label'],'shield',1,s['tier']),'exact identity')
  bb,game,tex=build(s);slug=s['identity'].split('/')[1];p=out/slug;p.mkdir()
  (p/(slug+'.bbmodel')).write_text(json.dumps(bb,indent=2)+'\n');(p/(slug+'.json')).write_text(json.dumps(game,indent=2)+'\n');(p/(slug+'.png')).write_bytes(tex)
  proof['models'][s['identity']]={'namedCuboids':len(game['elements']),'files':{f.name:digest(f.read_bytes()) for f in p.iterdir()},'modelSelector':None,'visualApproval':False,'heldRepresentation':s['heldRepresentation']}
 (out/'Review-Only.json').write_text(json.dumps(proof,indent=2)+'\n');return proof
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('index',type=Path);p.add_argument('out',type=Path);a=p.parse_args();print(json.dumps(export(a.index,a.out),indent=2))
