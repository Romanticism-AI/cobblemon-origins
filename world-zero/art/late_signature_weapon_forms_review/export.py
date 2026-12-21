"""Four distinct unbound exact signed Stage II weapon art alternatives."""
from pathlib import Path
import sys,json,base64,importlib.util
from hashlib import sha256
from uuid import uuid5,NAMESPACE_URL
from collections import defaultdict
from copy import deepcopy
from PIL import Image
from argparse import ArgumentParser
HERE=Path(__file__).resolve().parent;ART=HERE.parent;ROOT=ART.parent
sys.path[:0]=[str(ART/'early_equipment_held_v2'),str(ART/'blockbench_title_correction'),str(ART/'nonbow_form_refinement'),str(ART/'pursuit_horn')]
import export_models as old
from export_corrected import artifact_parity
from export_review import bounds,margin
EXPECTED={'F054':('mantid_sickles','Mantid Sickles','Scyther','Rogue'),'F030':('rimeglass_nozzle_editable','Rimeglass Nozzle','Vanillite','Mage'),'F036':('seedline_crook','Seedline Crook','Bulbasaur','Mage'),'F090':('plumbhook','Plumbhook','Diglett','Rogue')}
def need(ok,msg):
 if not ok:raise ValueError(msg)
def digest(p):return sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,indent=2)+'\n')
def historical(s,kind=None):
 a=ART/s['folder'];sp=importlib.util.spec_from_file_location(s['folder'],a/s['exporterFile']);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);src=json.loads((a/s['sourceFile']).read_text())
 j,b,t,i,p=m.compile_assets(src,kind) if kind else m.compile_assets(src)
 return j,b,m.png(t),m.png(i)
def export(catalog,out):
 raw=catalog.read_bytes();need(sha256(raw).hexdigest()==old.CAT,'exact Stage II catalog')
 doc=json.loads(raw);src=HERE/'manual.json';d=json.loads(src.read_text())
 need(d['schema']=='origins/late-signature-weapon-forms/1' and d['reviewOnly'] is True and len(d['studies'])==4 and {s['family'] for s in d['studies']}==set(EXPECTED),'exact four weapon proposals')
 out.mkdir();rows=[]
 for s in d['studies']:
  f=s['family'];folder,name,species,role=EXPECTED[f];srcdir=ART/folder;slug=name.lower().replace(' ','_')
  need(s['folder']==folder and s['name']==name and digest(srcdir/s['sourceFile'])==s['priorSourceSHA256'] and digest(srcdir/s['exporterFile'])==s['priorExporterSHA256'],'exact archived source identity')
  need(any(r['id']==f and r['species']==species and r['class']==role and r['approval']=='agent_reviewed' for r in doc['registry']) and any(e['item']==name and e['slot']=='Weapon' for e in next(r for r in doc['batch'] if r['id']==f)['equipment']),'exact agent-reviewed Weapon name')
  jprior,bprior,_,_=historical(s,'pair' if s['pair'] else None)
  expected_display={k:dict(rotation=r,translation=t,scale=[v]*3) for k,(r,t,v) in s['display'].items() if not s['pair'] or k in ('gui','fixed','ground')}
  need(expected_display==jprior['display'],'old display exact')
  parts=s['parts'];need(len({p[0] for p in parts})==len(parts),'unique cuboids')
  for p in parts:
   need(p[2] in s['materials'] and p[5] in (-45,-22.5,0,22.5,45) and all(0<=a<b<=16 for a,b in zip(p[3],p[4])) and all(0<=v<=16 for xy in old.rect(p) for v in xy),'legal model footprint')
  cp=old.components(parts);need(len(cp)==(2 if s['pair'] else 1),'exact physical bodies')
  need(not any(old.contains(p,q) for p in parts for q in s['apertures']),'critical negative space')
  variants={'pair':parts} if s['pair'] else {'held':parts};clearance=None
  if s['pair']:
   left=[p for p in parts if p[1].startswith('Left')];right=[p for p in parts if p[1].startswith('Right')]
   clearance=min(x for p in right for x,y in old.rect(p))-max(x for p in left for x,y in old.rect(p));need(clearance>=.65,'pair separation')
   for k,center,ps in [('left',4.64,left),('right',11.36,right)]:
    v=deepcopy(ps)
    for p in v:
     for q in (p[3],p[4],p[6]):q[0]=round(q[0]+8-center,5)
    need(len(old.components(v))==1 and all(0<=x<=16 for p in v for q in old.rect(p) for x in q),'individual centered knife')
    variants[k]=v
  mats=sorted({p[2] for p in parts});need(len(mats)<=8,'atlas lanes')
  tex=Image.new('RGB',(64,64),'#302c34')
  default=['23333221','23344321','23333221','23333221','23333221','23332221','22222111','12222111']
  patterns={'blade':['23333221','23333221','23333221','23333221','23333221','23333221','23333221','23333221'],'edge':['34444332','34444332','34444332','34444332','34444332','34444332','34444332','33332221'],'ice':['34433332','34433322','34433322','34433322','34433322','34433322','34433322','33332221'],'wood':['23332221','23332221','23332221','23332221','23332221','23332221','23332221','23332221'],'green':['34343432','23232321','34343432','23232321','34343432','23232321','34343432','23232321']}
  for row,m in enumerate(mats):
   pal=s['materials'][m];pat=patterns.get(m,default)
   for c,shift in enumerate((0,-1,0,-1,1,-1)):
    for y,line in enumerate(pat):
     for x,k in enumerate(line):tex.putpixel((c*8+x,row*8+y),tuple(bytes.fromhex(pal[max(0,min(4,int(k)+shift))][1:])))
  pixel=old.png(tex);icon=Image.new('RGBA',(32,32));ip=s['icon32'];need(len(ip['rows'])==32,'native32 rows')
  for y,row in enumerate(ip['rows']):
   need(len(row)==32,'native32 columns')
   for x,k in enumerate(row):
    if k!='.':need(0<x<31 and 0<y<31,'transparent margin');icon.putpixel((x,y),tuple(bytes.fromhex(ip['palette'][k][1:]))+(255,))
  proof=[]
  for key,pp in variants.items():
   stage=out/f/key;stage.mkdir(parents=True);ns='origins_late_weapon_review_'+slug+'_'+key;ref=ns+':item/atlas';uid=lambda n:str(uuid5(NAMESPACE_URL,ns+'/'+n))
   display={k:dict(rotation=r,translation=t,scale=[v]*3) for k,(r,t,v) in s['display'].items() if key!='pair' or k in ('gui','fixed','ground')}
   j={'gui_light':'front','ambientocclusion':False,'textures':{'atlas':ref,'particle':ref},'display':display,'elements':[]}
   bb={'name':name,'meta':{'format_version':'4.10','model_format':'java_block','box_uv':False},'resolution':{'width':64,'height':64},'display':deepcopy(display),'elements':[],'outliner':[],'textures':[{'id':'0','name':'atlas.png','uuid':uid('atlas'),'width':64,'height':64,'uv_width':64,'uv_height':64,'source':'data:image/png;base64,'+base64.b64encode(pixel).decode(),'namespace':ns,'folder':'item','mode':'bitmap','saved':True}]}
   g=defaultdict(list)
   for n,grp,m,a,b,ang,o in pp:
    lane=mats.index(m)*8;uv={side:[c*8+.125,lane+.125,c*8+7.875,lane+7.875] for c,side in enumerate(old.SIDES)}
    e={'from':a,'to':b,'faces':{side:{'uv':[v/4 for v in q],'texture':'#atlas'} for side,q in uv.items()}}
    if ang:e['rotation']={'axis':'z','angle':ang,'origin':o,'rescale':False}
    j['elements'].append(e);i=uid(n);g[grp].append(i)
    bb['elements'].append({'type':'cube','name':n,'uuid':i,'from':a,'to':b,'origin':o,'rotation':[0,0,ang],'rescale':False,'box_uv':False,'faces':{side:{'uv':q,'texture':0} for side,q in uv.items()}})
   for grp,c in g.items():bb['outliner'].append({'name':grp,'uuid':uid('group/'+grp),'origin':[8,8,8],'rotation':[0,0,0],'children':c,'export':True,'visibility':True})
   scale=display['gui']['scale'][0]
   while margin(bounds(bb))<.72 and scale>.65:
    scale=round(scale-.01,2);bb['display']['gui']['scale']=[scale]*3;j['display']['gui']['scale']=[scale]*3
   need(margin(bounds(bb))>=.72,'conservative candidate GUI clip')
   base=stage/'assets'/ns;mp=base/'models/item/form.json';tp=base/'textures/item/atlas.png';mp.parent.mkdir(parents=True);tp.parent.mkdir(parents=True)
   write(mp,j);tp.write_bytes(pixel);icon.save(tp.with_name('inventory.png'));write(stage/'Model.bbmodel',bb);parity,_=artifact_parity(bb,stage)
   proof.append({'variant':key,'guiMargin':round(margin(bounds(bb)),5),'guiScale':scale,**parity})
  rows.append({'family':f,'name':name,'catalogSlotWitness':'Weapon','catalogApproval':'agent_reviewed','reason':s['reason'],'physicalComponents':[len(c) for c in cp],'pairClearance':clearance,'apertures':s['apertures'],'inventoryRGBA':sha256(icon.tobytes()).hexdigest(),'variants':proof})
 proof={'reviewOnly':True,'runtimeChanged':False,'nativeClientObserved':False,'mountAuthorized':False,'sourceSHA256':digest(src),'items':rows};write(out/'Proof.json',proof);return proof
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args();export(a.catalog,a.out)
