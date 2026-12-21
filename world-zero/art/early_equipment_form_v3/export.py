"""Original-preserving, unmounted early species art V3; no slot/selector or native claim."""
from pathlib import Path
import sys,json,base64
from hashlib import sha256
from uuid import uuid5,NAMESPACE_URL
from collections import defaultdict
from copy import deepcopy
from PIL import Image
from argparse import ArgumentParser
HERE=Path(__file__).resolve().parent;ART=HERE.parent
sys.path[:0]=[str(ART/'early_equipment_held_v2'),str(ART/'blockbench_title_correction'),str(ART/'nonbow_form_refinement')]
import export_models as old
from export_corrected import artifact_parity
from export_review import bounds,margin
def require(ok,msg):
 if not ok:raise ValueError(msg)
def digest(p):return sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def export(catalog,out):
 raw=catalog.read_bytes();require(sha256(raw).hexdigest()==old.CAT,'exact Stage II catalog')
 doc=json.loads(raw);src=HERE/'manual.json';d=json.loads(src.read_text());prior=ART/'early_equipment_held_v2'/'source.json'
 require(d['schema']=='origins/early-equipment-form-v3/1' and d['reviewOnly'] is True and d['previousSourceSHA256']==digest(prior),'exact prior art pin')
 prev={s['family']:s for s in json.loads(prior.read_text())['studies']}
 require(len(d['studies'])==3 and {s['family'] for s in d['studies']}==set(old.EXPECTED),'exact three early visual alternatives')
 out.mkdir();proof=[]
 for s in d['studies']:
  f=s['family'];name,species,role,components=old.EXPECTED[f];slug=s['slug']
  require(s['name']==name and s['display']==prev[f]['display'] and slug==prev[f]['slug'],'old names and display poses preserved')
  require(any(r['id']==f and r['species']==species and r['class']==role for r in doc['registry']) and any(n.startswith(f+':') and (name in n or f=='F013' and 'visor' in n) for n in doc['approvedNotes']),'exact approved concept')
  parts=s['parts'];require(len({p[0] for p in parts})==len(parts),'unique cuboid names')
  for p in parts:
   require(p[2] in old.MATERIALS and p[5] in (-45,-22.5,0,22.5,45) and all(0<=a<b<=16 for a,b in zip(p[3],p[4])) and all(0<=v<=16 for xy in old.rect(p) for v in xy),'legal Java extents')
  cp=old.components(parts);require(len(cp)==components==s['components'],'physical components '+str(cp))
  require(not any(old.contains(p,q) for p in parts for q in s['apertures']),'critical opening closed')
  mats=sorted({p[2] for p in parts});require(len(mats)<=8,'atlas lane limit')
  original_ramps=old.MATERIALS.copy();original_patterns=old.PATTERNS.copy()
  try:
   for key,override in s.get('atlasOverride',{}).items():
    require(key in mats and len(override['ramp'].split())==5 and len(override['rows'])==8 and all(len(row)==8 and set(row)<=set('01234') for row in override['rows']),'valid independent material strips')
    old.MATERIALS[key]=override['ramp'];old.PATTERNS[key]=override['rows']
   tex=old.atlas(mats);pixel=old.png(tex)
  finally:
   old.MATERIALS.clear();old.MATERIALS.update(original_ramps);old.PATTERNS.clear();old.PATTERNS.update(original_patterns)
  icon=Image.new('RGBA',(32,32));ip=s['icon32'];require(len(ip['rows'])==32,'icon height')
  for y,row in enumerate(ip['rows']):
   require(len(row)==32,'icon width')
   for x,k in enumerate(row):
    if k!='.':
     require(0<x<31 and 0<y<31,'native art touches edge');icon.putpixel((x,y),tuple(bytes.fromhex(ip['palette'][k][1:]))+(255,))
  ns='origins_early_equipment_v3_'+slug;ref=ns+':item/atlas';uid=lambda n:str(uuid5(NAMESPACE_URL,ns+'/'+n))
  display={k:dict(rotation=r,translation=t,scale=[v]*3) for k,(r,t,v) in s['display'].items()}
  if 'guiOverride' in s:
   require(f=='F013','only visor GUI presentation change')
   r,t,v=s['guiOverride'];display['gui']={'rotation':r,'translation':t,'scale':[v]*3}
  j={'gui_light':'front','ambientocclusion':False,'textures':{'atlas':ref,'particle':ref},'display':display,'elements':[]}
  bb={'name':name,'meta':{'format_version':'4.10','model_format':'java_block','box_uv':False},'resolution':{'width':64,'height':64},'elements':[],'display':deepcopy(display),'outliner':[],'textures':[{'id':'0','name':'atlas.png','uuid':uid('atlas'),'width':64,'height':64,'uv_width':64,'uv_height':64,'source':'data:image/png;base64,'+base64.b64encode(pixel).decode(),'namespace':ns,'folder':'item','mode':'bitmap','saved':True}]}
  groups=defaultdict(list)
  for n,g,m,a,b,angle,o in parts:
   lane=mats.index(m)*8;uv={face:[c*8+.125,lane+.125,c*8+7.875,lane+7.875] for c,face in enumerate(old.SIDES)}
   e={'from':a,'to':b,'faces':{face:{'uv':[v/4 for v in q],'texture':'#atlas'} for face,q in uv.items()}}
   if angle:e['rotation']={'axis':'z','angle':angle,'origin':o,'rescale':False}
   j['elements'].append(e);i=uid(n);groups[g].append(i)
   bb['elements'].append({'type':'cube','name':n,'uuid':i,'from':a,'to':b,'origin':o,'rotation':[0,0,angle],'rescale':False,'box_uv':False,'faces':{face:{'uv':q,'texture':0} for face,q in uv.items()}})
  for g,c in groups.items():bb['outliner'].append({'name':g,'uuid':uid('group/'+g),'origin':[8,8,8],'rotation':[0,0,0],'children':c,'export':True,'visibility':True})
  scale=display['gui']['scale'][0]
  while margin(bounds(bb))<.72 and scale>.65:
   scale=round(scale-.01,2);bb['display']['gui']['scale']=[scale]*3;j['display']['gui']['scale']=[scale]*3
  require(margin(bounds(bb))>=.72,'conservative GUI clip')
  stage=out/f;stage.mkdir();base=stage/'assets'/ns;mp=base/'models/item/form.json';tp=base/'textures/item/atlas.png';mp.parent.mkdir(parents=True);tp.parent.mkdir(parents=True);write(mp,j);tp.write_bytes(pixel);icon.save(tp.with_name('inventory.png'));write(stage/'Model.bbmodel',bb)
  parity,_=artifact_parity(bb,stage)
  proof.append({'family':f,'name':name,'reason':s['reason'],'physicalComponents':[len(c) for c in cp],'apertures':s['apertures'],'inventoryRGBA':sha256(icon.tobytes()).hexdigest(),'oldGuiPosePreservedExceptExplicitVisorReview':f!='F013','guiMargin':round(margin(bounds(bb)),5),'guiScale':scale,**parity})
 result={'reviewOnly':True,'nativeClientObserved':False,'mountAuthorized':False,'runtimeChanged':False,'sourceSHA256':digest(src),'previousSourceSHA256':digest(prior),'items':proof}
 write(out/'Proof.json',result);return result
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args();export(a.catalog,a.out)
