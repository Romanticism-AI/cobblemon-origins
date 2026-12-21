"""Early F001 exact archival names and F011 legacy pre-profile labels; no active slots."""
from pathlib import Path
import sys,json,base64
from hashlib import sha256
from uuid import uuid5,NAMESPACE_URL
from collections import defaultdict
from copy import deepcopy
from PIL import Image
from io import BytesIO
from argparse import ArgumentParser
HERE=Path(__file__).resolve().parent;ART=HERE.parent
sys.path[:0]=[str(ART/'early_equipment_held_v2'),str(ART/'blockbench_title_correction'),str(ART/'nonbow_form_refinement')]
import export_models as old
sys.path[:0]=[str(ART),str(ART.parent/'equipment')]
import boulder_mace as boulder,stonefist_gauntlets as stone
from signature_equipment_registry import _pieces
EXPECTED={'boulder_mace':('F001','Boulder Mace',False),'stonefist_gauntlets':('F001','Stonefist Gauntlets',False),'starweaver_mace':('F011','Starweaver Mace',True),'lunar_aegis':('F011','Lunar Aegis',True)}
def historical(slug):
 if slug=='boulder_mace':
  b,j,t,i=boulder.build();return b,j,t,i
 if slug=='stonefist_gauntlets':
  f=stone.data();return f['Editable/Stonefist-Gauntlets-Held.bbmodel'],f[stone.M],f[stone.T],f[stone.I]
 q=json.loads((ART/'early_final_inventory'/'manual_pixels.json').read_text())[slug]
 im=Image.new('RGBA',(16,16))
 for y,r in enumerate(q['rows']):
  for x,c in enumerate(r):
   if c!='.':im.putpixel((x,y),tuple(bytes.fromhex(q['palette'][c]))+(255,))
 f=BytesIO();im.save(f,'PNG');return None,None,None,f.getvalue()
from export_corrected import artifact_parity
from export_review import bounds,margin
def require(ok,msg):
 if not ok:raise ValueError(msg)
def digest(p):return sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def export(catalog,out):
 raw=catalog.read_bytes();require(sha256(raw).hexdigest()==old.CAT,'exact Stage II catalog')
 doc=json.loads(raw);src=HERE/'manual.json';d=json.loads(src.read_text())
 require(d['schema']=='origins/early-guardian-forms/1' and d['reviewOnly'] is True,'exact review source')
 require(len(d['studies'])==4 and {s['slug'] for s in d['studies']}==set(EXPECTED),'exact four forms')
 specs={(p.family,p.label):p for p in _pieces(doc)[0].values()}
 out.mkdir();proof=[]
 for s in d['studies']:
  slug=s['slug'];f,name,legacy=EXPECTED[slug];prior=ART/('early_final_inventory/manual_pixels.json' if legacy else slug+'.py')
  require(s['family']==f and s['name']==name and s['legacyPreProfileRevision']==legacy and s['sourceSha256']==digest(prior),'exact archived labels and source')
  spec=specs[(f,name)];require(spec.name_and_slot_evidence==('slot_before_profile_revision' if legacy else 'archival_slot'),'preserve original evidence state')
  bbprior,jprior,_,iconprior=historical(slug)
  if not legacy:
   require(all(s['display'][k]==v for k,v in jprior['display'].items() if k!='gui'),'non-GUI poses unchanged')
  require(any(r['id']==f and r['approval']=='user_approved' for r in doc['registry']),'user approved root concept only')
  parts=s['parts'];require(len({p[0] for p in parts})==len(parts),'unique cuboid names')
  for p in parts:
   require(p[2] in s['materials'] and p[5] in (-45,-22.5,0,22.5,45) and all(0<=a<b<=16 for a,b in zip(p[3],p[4])) and all(0<=v<=16 for xy in old.rect(p) for v in xy),'legal Java extents')
  cp=old.components(parts);require(len(cp)==1,'physical components '+str(cp))
  require(not any(old.contains(p,q) for p in parts for q in s['apertures']),'critical opening closed')
  mats=sorted({p[2] for p in parts});require(len(mats)<=8,'atlas lane limit')
  tex=Image.new('RGB',(64,64),'#302c34')
  patterns={'wood':['23332221','23332221','23332221','23332221','23332221','23332221','23332221','23332221'],'hide':['23333321','22222221','23333321','22222221','23333321','22222221','23333321','22222221'],'bind':['23333321','23333321','22222221','23333321','23333321','22222221','23333321','22222221'],'basalt':['23333221','23344321','22333221','23333221','23333221','23332221','22222111','12222111'],'face':['33333221','33444321','33333221','33333321','33333221','33332221','22222111','12222111'],'light':['34444332','34444332','34443332','34443332','34443332','34443332','34443332','33332221']}
  default=['23333221','23344321','23333221','23333221','23333221','23332221','22222111','12222111']
  for row,m in enumerate(mats):
   ramp=s['materials'][m];pat=patterns.get(m,default)
   for face,shift in enumerate((0,-1,0,-1,1,-1)):
    for y,line in enumerate(pat):
     for x,k in enumerate(line):tex.putpixel((face*8+x,row*8+y),tuple(bytes.fromhex(ramp[max(0,min(4,int(k)+shift))][1:])))
  pixel=old.png(tex)
  icon=Image.new('RGBA',(32,32));ip=s['icon32'];require(len(ip['rows'])==32,'icon height')
  for y,row in enumerate(ip['rows']):
   require(len(row)==32,'icon width')
   for x,k in enumerate(row):
    if k!='.':
     require(0<x<31 and 0<y<31,'native art touches edge');icon.putpixel((x,y),tuple(bytes.fromhex(ip['palette'][k][1:]))+(255,))
  ns='origins_early_guardian_form_'+slug;ref=ns+':item/atlas';uid=lambda n:str(uuid5(NAMESPACE_URL,ns+'/'+n))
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
  stage=out/slug;stage.mkdir();base=stage/'assets'/ns;mp=base/'models/item/form.json';tp=base/'textures/item/atlas.png';mp.parent.mkdir(parents=True);tp.parent.mkdir(parents=True);write(mp,j);tp.write_bytes(pixel);icon.save(tp.with_name('inventory.png'));write(stage/'Model.bbmodel',bb)
  parity,_=artifact_parity(bb,stage)
  proof.append({'family':f,'name':name,'legacyPreProfileRevision':legacy,'sourceNameStatus':spec.name_and_slot_evidence,'beforeGuiMargin':None if legacy else round(margin(bounds(bbprior)),5),'priorNative32Or16SHA256':sha256(iconprior).hexdigest(),'reason':s['reason'],'physicalComponents':[len(c) for c in cp],'apertures':s['apertures'],'inventoryRGBA':sha256(icon.tobytes()).hexdigest(),'priorSourceSHA256':digest(prior),'catalogRootApprovalDoesNotActivateArt':True,'guiMargin':round(margin(bounds(bb)),5),'guiScale':scale,**parity})
 result={'reviewOnly':True,'nativeClientObserved':False,'mountAuthorized':False,'runtimeChanged':False,'sourceSHA256':digest(src),'items':proof}
 write(out/'Proof.json',result);return result
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args();export(a.catalog,a.out)
