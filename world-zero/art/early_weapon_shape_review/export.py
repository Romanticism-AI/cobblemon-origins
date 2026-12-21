"""Unmounted hand-authored early weapon visual alternatives; do not dispatch."""
from pathlib import Path
import sys,json,importlib.util,base64,math
from hashlib import sha256
from uuid import uuid5,NAMESPACE_URL
from collections import defaultdict
from copy import deepcopy
from PIL import Image
from argparse import ArgumentParser
HERE=Path(__file__).resolve().parent;ART=HERE.parent
sys.path[:0]=[str(ART/'blockbench_title_correction'),str(ART/'nonbow_form_refinement'),str(ART.parent/'equipment')]
from export_corrected import artifact_parity
from export_review import bounds,margin
from signature_equipment_registry import CATALOG,_pieces
FACES=('north','east','south','west','up','down')
ROSTER={'F005':('mindcrest_staff','Mindcrest Staff'),'F006':('twin_incisors','Twin Incisors'),'F012':('abyssal_lash','Abyssal Lash')}
def require(ok,m):
 if not ok:raise ValueError(m)
def digest(p):return sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def components(parts,m):
 remaining=set(range(len(parts)));out=[]
 while remaining:
  i=min(remaining);remaining.remove(i);q=[i];seen={i}
  while q:
   j=q.pop()
   for k in sorted(remaining):
    if m.intersects(parts[j],parts[k]):remaining.remove(k);seen.add(k);q.append(k)
  out.append(seen)
 return out
def build(study,out):
 f=study['family'];folder,label=ROSTER[f];src=ART/folder
 require((study['folder'],study['label'])==(folder,label) and digest(src/'manual_source.json')==study['sourceSHA256'] and digest(src/'export_review.py')==study['exporterSHA256'],'archive pins')
 sp=importlib.util.spec_from_file_location(folder,src/'export_review.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
 old=json.loads((src/'manual_source.json').read_text());require(set(study['palette'])==set(old['atlasPalette']) and set(study['patterns'])==set(old['atlasPatterns']) and study['display']==old['display'],'material roster or pose drift')
 authored=dict(old,atlasPalette=study['palette'],atlasPatterns=study['patterns']);tex=m.atlas(authored);mats=list(study['palette']);raw=m.png(tex)
 icon=Image.new('RGBA',(32,32));ip=study['icon32']
 require(len(ip['rows'])==32,'native icon height')
 for y,row in enumerate(ip['rows']):
  require(len(row)==32,'native icon width')
  for x,k in enumerate(row):
   if k!='.':require(0<x<31 and 0<y<31,'icon art touches edge');icon.putpixel((x,y),tuple(bytes.fromhex(ip['palette'][k][1:]))+(255,))
 parts=study['parts'];require(len({p[0] for p in parts})==len(parts),'unique cuboids')
 for p in parts:
  require(p[2] in mats and p[5] in m.LEGAL and all(0<=a<b<=16 for a,b in zip(p[3],p[4])) and all(0<=c<=16 for xy in m.rect(p) for c in xy),'legal rotated geometry')
 cp=components(parts,m);expected=2 if f=='F006' else 1
 require(len(cp)==expected,'physical component count '+str([sorted(c) for c in cp]))
 if f=='F006':
  require(all(len({parts[k][1] for k in c})==1 for c in cp),'paired separate knives')
  low,high=sorted(cp,key=lambda c:min(parts[k][3][0] for k in c));clearance=min(x for k in high for x,y in m.rect(parts[k]))-max(x for k in low for x,y in m.rect(parts[k]));require(clearance>=.5,'distinct pair separation')
 else:clearance=None
 if f=='F005':
  require(not any(m.contains(p,q) for p in parts for q in [(6.5,12.4,8),(6.7,13.2,8),(9.4,13.5,8),(9.58,14.2,8)]),'open crest aperture')
 variants={'pair':parts} if f=='F006' else {'held':parts}
 if f=='F006':
  for key,center in [('left',5.08),('right',10.9)]:
   v=deepcopy([p for p in parts if key in p[1]])
   for p in v:
    for a in (p[3],p[4],p[6]):a[0]=round(a[0]+8-center,5)
   require(len(components(v,m))==1,'separate held knife')
   variants[key]=v
 result=[]
 for key,pp in variants.items():
  stage=out/key;stage.mkdir(parents=True);ns='origins_early_'+folder+'_'+key
  ref=ns+':item/atlas';display={k:dict(rotation=r,translation=t,scale=[s]*3) for k,(r,t,s) in old['display'].items() if key!='pair' or k in ('gui','fixed','ground')}
  j={'gui_light':'front','ambientocclusion':False,'textures':{'atlas':ref,'particle':ref},'display':display,'elements':[]}
  uid=lambda n:str(uuid5(NAMESPACE_URL,ns+'/'+n));g=defaultdict(list)
  bb={'name':label,'meta':{'format_version':'4.10','model_format':'java_block','box_uv':False},'resolution':{'width':64,'height':64},'elements':[],'display':deepcopy(display),'outliner':[],'textures':[{'id':'0','name':'atlas.png','uuid':uid('atlas'),'width':64,'height':64,'uv_width':64,'uv_height':64,'source':'data:image/png;base64,'+base64.b64encode(raw).decode(),'namespace':ns,'folder':'item','mode':'bitmap','saved':True}]}
  for n,grp,mat,a,b,ang,o in pp:
   fj={};fb={}
   for c,side in enumerate(FACES):
    uv=m.face_uv(mat,c,mats);xy=[*uv[0],*uv[2]];fj[side]={'uv':[v/4 for v in xy],'texture':'#atlas'};fb[side]={'uv':xy,'texture':0}
   e={'from':a,'to':b,'faces':fj}
   if ang:e['rotation']={'axis':'z','angle':ang,'origin':o,'rescale':False}
   j['elements'].append(e);i=uid(n);g[grp].append(i);bb['elements'].append({'type':'cube','name':n,'uuid':i,'from':a,'to':b,'origin':o,'rotation':[0,0,ang],'rescale':False,'box_uv':False,'faces':fb})
  for grp,lst in g.items():bb['outliner'].append({'name':grp,'uuid':uid('group/'+grp),'origin':[8,8,8],'rotation':[0,0,0],'children':lst,'export':True,'visibility':True})
  # Fit candidate with conservative six-order mathematical margin. Non-GUI held poses preserved.
  scale=display['gui']['scale'][0]
  while margin(bounds(bb))<.72 and scale>.65:
   scale=round(scale-.01,2);j['display']['gui']['scale']=[scale]*3;bb['display']['gui']['scale']=[scale]*3
  require(margin(bounds(bb))>=.72,'GUI mathematical clip')
  base=stage/'assets'/ns;mp=base/'models/item/form.json';tp=base/'textures/item/atlas.png';mp.parent.mkdir(parents=True);tp.parent.mkdir(parents=True)
  write(mp,j);tp.write_bytes(raw);icon.save(tp.with_name('inventory.png'));write(stage/'Model.bbmodel',bb)
  parity,_=artifact_parity(bb,stage)
  result.append({'variant':key,'minGuiMargin':round(margin(bounds(bb)),5),'guiScale':scale,**parity})
 return {'family':f,'label':label,'sourceNameStatus':'archival_slot' if f=='F012' else 'archival_early_label_no_binding','reason':study['reason'],'parts':len(parts),'physicalComponents':[len(c) for c in cp],'pairClearance':clearance,'inventoryRgbaSha256':sha256(icon.tobytes()).hexdigest(),'variants':result}
def export(catalog,out):
 raw=catalog.read_bytes();require(sha256(raw).hexdigest()==CATALOG,'exact reviewed catalog')
 keys={(p.family,p.label) for p in _pieces(json.loads(raw))[0].values()}
 doc=json.loads((HERE/'manual.json').read_text());require(doc['schema']=='origins/early-weapon-shape-review/1' and doc['reviewOnly'] is True,'unbound art')
 require({s['family'] for s in doc['studies']}==set(ROSTER) and len(doc['studies'])==3,'exact three requested visual alternatives')
 out.mkdir();records=[]
 for s in doc['studies']:
  require((s['family'],s['label']) in keys,'exact archival label')
  records.append(build(s,out/s['family']))
 proof={'reviewOnly':True,'runtimeChanged':False,'mountAuthorized':False,'nativeClientObserved':False,'manualSourceSha256':digest(HERE/'manual.json'),'items':records}
 write(out/'Proof.json',proof);return proof
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args();export(a.catalog,a.out)
