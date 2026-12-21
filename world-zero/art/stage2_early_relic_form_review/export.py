"""Stage II F014/F016/F018 unbound forms; exact signed draft identities."""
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
sys.path.insert(0,str(ART))
import wickglass_lantern as wick,ribshell_buckler as rib,concord_prism as concord
EXPECTED={"F014":("wickglass_lantern","Wickglass Lantern","Litwick","Mage","Relic"),"F016":("ribshell_buckler","Ribshell Buckler","Oshawott","Warrior","Shield"),"F018":("concord_prism","Concord Prism","Ralts","Priest","Relic")}
def historical(f,catalog):
 m={"F014":wick,"F016":rib,"F018":concord}[f]
 if f=="F014":
  t,j,b=m.build();return j,t,m.icons(32)
 files=m.build(catalog)
 return json.loads(next(v for n,v in files.items() if "/models/item/" in n)),next(v for n,v in files.items() if "/textures/item/" in n),next(v for n,v in files.items() if n.endswith("_32.png"))
from export_corrected import artifact_parity
from export_review import bounds,margin
def require(ok,msg):
 if not ok:raise ValueError(msg)
def digest(p):return sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def export(catalog,out):
 raw=catalog.read_bytes();require(sha256(raw).hexdigest()==old.CAT,'exact Stage II catalog')
 doc=json.loads(raw);src=HERE/'manual.json';d=json.loads(src.read_text())
 require(d['schema']=='origins/stage2-early-relic-form/1' and d['reviewOnly'] is True,'unbound source')
 require(len(d['studies'])==3 and {s['family'] for s in d['studies']}==set(EXPECTED),'exact three early drafts')
 out.mkdir();proof=[]
 for s in d['studies']:
  f=s['family'];slug,name,species,role,slot=EXPECTED[f];prior=ART/(slug+'.py')
  require(s['slug']==slug and s['name']==name and s['priorSourceSHA256']==digest(prior),'exact historical source pin')
  jprior,_,_=historical(f,catalog);require(s['display']==jprior['display'],'prior display retained')
  require(any(r['id']==f and r['species']==species and r['class']==role and r['approval']=='agent_reviewed' for r in doc['registry']) and any(e['item']==name and e['slot']==slot for e in next(r for r in doc['batch'] if r['id']==f)['equipment']),'exact v0.22 draft equipment identity')
  parts=s['parts'];require(len({p[0] for p in parts})==len(parts),'unique cuboid names')
  for p in parts:
   require(p[2] in s['palette'] and p[5] in (-45,-22.5,0,22.5,45) and all(0<=a<b<=16 for a,b in zip(p[3],p[4])) and all(0<=v<=16 for xy in old.rect(p) for v in xy),'legal Java extents')
  if f=='F016':
   retained=[p for p in parts if p[1]=='Wood and leather reverse'];target=[(n,g,m,list(a),list(b)) for n,g,m,a,b in rib.PARTS if g=='Wood and leather reverse']
   require([tuple(p[:5]) for p in retained]==target,'exact reverse buckler geometry')
  cp=old.components(parts);require(len(cp)==1,'physical components '+str(cp))
  require(not any(old.contains(p,q) for p in parts for q in s['witnesses']),'critical opening closed')
  mats=sorted({p[2] for p in parts});require(len(mats)<=8,'atlas lane limit')
  tex=Image.new('RGB',(64,64),'#302c34')
  for row,m in enumerate(mats):
   ramp=s['palette'][m];pat=s['patterns'][m];require(len(ramp)==5 and len(pat)==8 and all(len(q)==8 and set(q)<=set('01234') for q in pat),'authored 8x8 material atlas patterns')
   for face,shift in enumerate((0,-1,0,-1,1,-1)):
    for y,line in enumerate(pat):
     for x,k in enumerate(line):
      tex.putpixel((face*8+x,row*8+y),tuple(bytes.fromhex(ramp[max(0,min(4,int(k)+shift))][1:])))
  pixel=old.png(tex)
  icon=Image.new('RGBA',(32,32));ip=s['icon32'];require(len(ip['rows'])==32,'icon height')
  for y,row in enumerate(ip['rows']):
   require(len(row)==32,'icon width')
   for x,k in enumerate(row):
    if k!='.':
     require(0<x<31 and 0<y<31,'native art touches edge');icon.putpixel((x,y),tuple(bytes.fromhex(ip['palette'][k][1:]))+(255,))
  ns='origins_stage2_early_relic_form_'+slug;ref=ns+':item/atlas';uid=lambda n:str(uuid5(NAMESPACE_URL,ns+'/'+n))
  display=deepcopy(s['display'])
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
  proof.append({'family':f,'name':name,'reason':s['reason'],'physicalComponents':[len(c) for c in cp],'apertures':s['witnesses'],'inventoryRGBA':sha256(icon.tobytes()).hexdigest(),'priorSourceSHA256':digest(prior),'catalogSlotWitness':slot,'catalogApprovalState':'agent_reviewed','guiMargin':round(margin(bounds(bb)),5),'guiScale':scale,**parity})
 result={'reviewOnly':True,'nativeClientObserved':False,'mountAuthorized':False,'runtimeChanged':False,'sourceSHA256':digest(src),'items':proof}
 write(out/'Proof.json',result);return result
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args();export(a.catalog,a.out)
