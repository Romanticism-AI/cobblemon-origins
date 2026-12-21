"""Regenerate candidate source inventory from exact named archived source and recent review exporters.
No selector or approved model assignment. Multiple paired/animated forms stay separate."""
from pathlib import Path
import sys,json,subprocess,os,re,importlib,inspect,base64
from tempfile import TemporaryDirectory
from hashlib import sha256
from io import BytesIO
from PIL import Image
HERE=Path(__file__).resolve().parent;ART=HERE.parent;W=ART.parent;ROOT=W.parent
sys.path[:0]=[str(W/'equipment'),str(ART),str(ART/'nonbow_form_refinement'),str(ART/'blockbench_title_correction'),str(ART/'pursuit_horn')]
from signature_equipment_registry import _pieces,CATALOG
from audit_signature_sources import slug
from export_review import bounds,margin
def digest(raw):return sha256(raw).hexdigest()
def write(p,d):p.write_text(json.dumps(d,indent=2)+'\n')
def need(ok,msg):
 if not ok:raise ValueError(msg)
def png(im):
 b=BytesIO();im.save(b,'PNG');return b.getvalue()
def rawrows(row):
 rows=row['rows'];n=len(rows);need(n in (16,32),'native dimensions')
 im=Image.new('RGBA',(n,n))
 for y,line in enumerate(rows):
  need(len(line)==n,'native row width')
  for x,ch in enumerate(line):
   if ch!='.':
    rgb=row['palette'][ch];v=tuple(bytes.fromhex(rgb.lstrip('#'))) if isinstance(rgb,str) else tuple(rgb)
    im.putpixel((x,y),v+(255,))
 p=row.get('proof',row);pin=next((p[k] for k in ('rgbaSha256','rgbaSHA256','rawRGBA') if k in p),None)
 if pin:need(digest(im.tobytes())==pin,'exact source pixels')
 return png(im)
def readart(dest,folder,files,row,kind='archived',sources=()):
 """Select single source inventory image (prefer 16/32 native, never atlas or 2x sample).
 Model/atlas extraction is exact when single model and known texture witness."""
 out=dest/folder;out.mkdir(parents=True,exist_ok=True)
 files={k.replace('\\','/'):v for k,v in files.items()};j={k:json.loads(v) if isinstance(v,(bytes,str)) else v for k,v in files.items() if k.endswith(('.json','.bbmodel'))}
 imgs=[]
 for path,raw in files.items():
  if not path.endswith('.png'):continue
  if not any(t in path.lower() for t in ('icon','inventory')) and Path(path).stem not in (slug(row.label),slug(row.label)+'_16'):continue
  if 'sample' in path or 'review.png' in path.lower():continue
  im=Image.open(BytesIO(raw)).convert('RGBA')
  if im.width==im.height and im.width in (16,32):imgs.append((path,raw,im))
 if not imgs:return None
 imgs.sort(key=lambda v:(v[2].width!=16,'16' not in v[0],v[0]))
 path,raw,im=imgs[0]
 mmodels=[(k,v) for k,v in j.items() if k.endswith('.json') and v.get('elements') and 'display' in v and 'textures' in v]
 result={'family':row.family,'label':row.label,'identity':row.identity,'candidate':folder,'sourceFiles':{str(p.relative_to(ART)):digest(p.read_bytes()) for p in sources},'sourceKind':kind,'iconPath':path,'iconRGBA':digest(im.tobytes()),'iconSize':im.width,'iconPNG':digest(raw),'models':[]}
 (out/'icon.png').write_bytes(raw)
 for n,(k,v) in enumerate(mmodels):
  ref=next(iter(v['textures'].values()));ns,tail=ref.split(':',1)
  candidates=[f'assets/{ns}/textures/{tail}.png',tail.split('/')[-1]+'.png']
  matching=[p for p in candidates if p in files]
  if not matching:continue
  tex=files[matching[0]]
  # Single authored atlas, all textures resolve to same reference.
  if set(v['textures'].values())!={ref}:continue
  atlas=Image.open(BytesIO(tex))
  bb=[(p,b) for p,b in j.items() if p.endswith('.bbmodel') and b.get('display')==v['display'] and len(b.get('elements',[]))==len(v['elements'])]
  if len(bb)!=1:continue
  _,b=bb[0]
  try:m=margin(bounds(b))
  except (KeyError,ValueError,TypeError):continue
  # Geometry equality exact; not a native visual quality claim.
  if not all(e['from']==f['from'] and e['to']==f['to'] for e,f in zip(b['elements'],v['elements'],strict=True)):continue
  d=out/('model'+str(n));d.mkdir();(d/'model.json').write_bytes(files[k] if isinstance(files[k],bytes) else json.dumps(v).encode());(d/'atlas.png').write_bytes(tex)
  (d/'editable.json').write_text(json.dumps(b))
  result['models'].append({'key':'model'+str(n),'file':k,'jsonSHA256':digest((d/'model.json').read_bytes()),'atlasSHA256':digest(tex),'atlasSize':list(atlas.size),'guiWorstMargin':round(m,5),'cuboids':len(v['elements']),'heldPoses':all('thirdperson_'+h in v['display'] for h in ['righthand','lefthand'])})
 return result
def flatten(d):
 return {str(p.relative_to(d)):p.read_bytes() for p in d.rglob('*') if p.is_file() and p.suffix in ('.json','.png','.bbmodel')}
def collect(catalog,out):
 need(digest(catalog.read_bytes())==CATALOG,'exact catalog');ps,_,_=_pieces(json.loads(catalog.read_bytes()));byname={slug(p.label):p for p in ps.values()}
 out.mkdir();records=[];env=dict(os.environ,PYTHONPATH=str(ART/'pursuit_horn')+os.pathsep+str(ART))
 # Exact old generic model and native icon exporters, including all legacy V2/V3 candidates.
 for folder in sorted(ART.iterdir()):
  if not folder.is_dir():continue
  key=re.sub(r'_held_v[23]$|_editable$','',folder.name)
  if key not in byname:continue
  row=byname[key]
  sources=[p for p in folder.glob('*.json') if p.name=='manual_source.json' or p.name.endswith('_source.json')]
  exports=[p for p in folder.glob('export*.py') if not p.name.startswith('export_hand')]
  if folder.name=='pursuit_horn':sources=[folder/'pursuit_horn_java_source.json'];exports=[folder/'export_pursuit_horn_java.py']
  if len(sources)!=1 or len(exports)!=1:continue
  src,script=sources[0],exports[0]
  try:
   with TemporaryDirectory(prefix='origins-gear-') as t:
    d=Path(t)/'out';q=subprocess.run([sys.executable,str(script),str(src),str(d)],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True)
    need(q.returncode==0,q.stderr[-300:]);x=readart(out,folder.name,flatten(d),row,'archived exporter',(src,script))
    if x:records.append(x)
  except Exception as e:print('SKIP',folder.name,str(e))
 # Source-only flat raster cohorts. All exact source identity and old note statuses preserved.
 for name in ['early_final_inventory','early_resolved_armor_inventory','early_resolved_karp_burrow_inventory','crag_crosswind_inventory','moltres_cloth_optics_inventory','riverbed_twinpit_inventory','river_fault_signature_wearables','moltres_signature_wearables','late_signature_inventory','herbal_fan_inventory_v2']:
  folder=ART/name;src=next(folder.glob('manual*.json'));doc=json.loads(src.read_text());rows=doc.get('items',doc)
  if 'name' in rows:rows={slug(rows['name']):rows}
  for key,r in rows.items():
   row=byname[key];need(r.get('name',row.label)==row.label and r.get('id',row.family)==row.family,'exact source identity')
   x=readart(out,name+'_'+key,{'inventory.png':rawrows(r)},row,'named manual inventory',(src,))
   records.append(x)
 # Direct source builders: named item artwork only, not old issued model bindings.
 mods=['boulder_mace','cistern_buckler','harmony_ribbon','lullaby_microphone','lullaby_microphone_review_v2','nightglass_visor','rift_scepter','stonefist_gauntlets','topknot_pendant','wickglass_lantern','wraithsilk_mantle','hushbead_choker','breakwater_treads','concord_prism','ribshell_buckler']
 for name in mods:
  if name=='cistern_buckler':continue
  key='lullaby_microphone' if name=='lullaby_microphone_review_v2' else name
  row=byname[key];m=importlib.import_module(name);f=getattr(m,'data',None) or m.build;obj=f(catalog) if len(inspect.signature(f).parameters) else f()
  if isinstance(obj,dict):files=obj
  else:
   bb=next((v for v in obj if isinstance(v,dict) and 'meta' in v),None)
   bundle=next((v for v in obj if isinstance(v,dict) and any('/textures/' in n for n in v)),None)
   j=next((v for v in obj if isinstance(v,dict) and 'gui_light' in v and 'elements' in v),None)
   if bundle is not None:files={**bundle,'Model.bbmodel':bb}
   else:
    blobs=[v for v in obj if isinstance(v,bytes)];files={'Model.bbmodel':bb}
    if j:files['model.json']=j
    for q in blobs:
     try:
      im=Image.open(BytesIO(q));ref=next(iter(j['textures'].values())) if j else ''
      files[(ref.split('/')[-1]+'.png' if im.width>=64 else 'inventory.png')]=q
     except Exception:pass
  if name=='wickglass_lantern':files['inventory.png']=m.icons(16)
  files={k:json.dumps(v).encode() if isinstance(v,dict) else v for k,v in files.items() if v is not None}
  x=readart(out,'direct_'+name,files,row,'exact direct artwork',(ART/(name+'.py'),))
  if x:records.append(x)
 # Windfeather exact idle/draw source; no firing or bow native animation activation.
 w=ART/'windfeather-bow-review';sp=importlib.util.spec_from_file_location('wind',w/'export.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
 bb,j,tex=m.model('idle');ref=next(iter(j['textures'].values()));files={'model.json':json.dumps(j).encode(),'Model.bbmodel':json.dumps(bb).encode(),ref.split('/')[-1]+'.png':tex,'inventory.png':png(m.icon())}
 records.append(readart(out,'windfeather_idle',files,byname['windfeather_bow'],'named original idle form',(w/'export.py',w/'geometry.json',w/'atlas.json',w/'pixels.json')))
 # Additional exact authored native icon comparisons and individually named flat source.
 dc=ART/'dewcup_brooch';src=dc/'dewcup_brooch_source.json';script=dc/'export_dewcup_brooch.py'
 sp=importlib.util.spec_from_file_location('dewcup',script);mod=importlib.util.module_from_spec(sp);sp.loader.exec_module(mod)
 records.append(readart(out,'dewcup_brooch_flat',{'inventory.png':png(mod.build(src))},byname['dewcup_brooch'],'exact named original flat icon',(src,script)))
 for lane,filename in [('hero_bow_microphone_review32','manual.json'),('hunter_shortbow_draw_review','icons32.json'),('signed_early_realm_icon_review','manual.json'),('moltres_signature_icon_review','manual.json'),('zapdos_signature_icon_review','manual.json')]:
  src=ART/lane/filename
  for i,r in enumerate(json.loads(src.read_text())['studies']):
   row=byname[slug(r['name'])];need(row.family==r['family'],'exact comparison family')
   records.append(readart(out,lane+'_'+slug(row.label)+'_'+str(i),{'inventory.png':rawrows(r)},row,'explicit hand-keyed inventory comparison',(src,)))
 # Preserve strongest existing early Guardian forms, corrected only GUI placement.
 script=ART/'early_guardian_forms_review/correct_archived_gui.py'
 with TemporaryDirectory(prefix='origins-guardian-fit-') as t:
  d=Path(t)/'out';subprocess.run([sys.executable,str(script),str(d)],check=True,stdout=subprocess.DEVNULL,env=env)
  for sub in d.iterdir():
   if not sub.is_dir():continue
   row=byname[sub.name];records.append(readart(out,'archived_fit_'+sub.name,flatten(sub),row,'exact original source with corrected GUI only',(script,ART/(sub.name+'.py'))))
 # Strongest recent source review sets; candidate chosen individually after comparison, never by family alone.
 for lane in ['early_weapon_shape_review','early_equipment_form_v3','early_guardian_forms_review','stage2_early_relic_form_review','stage2_functional_forms_review','early_wearable_forms_review','late_wearable_forms_review','late_signature_weapon_forms_review','nonbow_form_refinement','exact_gui_fit_followon']:
  folder=ART/lane;src=folder/'manual.json';script=folder/('export_review.py' if lane=='nonbow_form_refinement' else 'export.py')
  try:
   with TemporaryDirectory(prefix='origins-recent-gear-') as t:
    d=Path(t)/'out';args=[str(src)] if lane=='nonbow_form_refinement' else []
    if lane=='exact_gui_fit_followon':args=[]
    subprocess.run([sys.executable,str(script),*args,str(catalog),str(d)],check=True,stdout=subprocess.DEVNULL,env=env)
    for sub in sorted(q for q in d.iterdir() if q.is_dir()):
     variants=sorted(q for q in sub.iterdir() if q.is_dir() and q.name in ('held','pair','left','right'))
     if not variants:variants=[sub]
     for v in variants:
      bb=next(v.rglob('*.bbmodel'),None)
      if bb is None:continue
      j=json.loads(bb.read_text());label=j['name'];key=slug(label)
      if key not in byname:continue
      row=byname[key]
      files=flatten(v)
      if not any('inventory' in k and k.endswith('.png') for k in files):
       prior=next((q for q in records if q['identity']==row.identity),None)
       if prior:files['inventory.png']=(out/prior['candidate']/'icon.png').read_bytes()
      x=readart(out,lane+'_'+key+('_'+v.name if v!=sub else ''),files,row,'recent explicit actual form study',tuple(q for q in (src,script) if q.is_file()))
      if x:records.append(x)
  except Exception as e:print('SKIP recent',lane,str(e))
 # Actual confirmed z-fighting repairs retain exact old UV/raster and geometry except diagnosed scalar.
 for lane,scriptname in [('riverhull_shield_rear_plane_review','export_review.py'),('coplanar_face_review','export_confirmed.py'),('coplanar_face_review','export_axis_confirmed.py'),('coplanar_face_review','export_relic_confirmed.py')]:
  script=ART/lane/scriptname
  with TemporaryDirectory(prefix='origins-plane-') as t:
   d=Path(t)/'out';subprocess.run([sys.executable,str(script),str(catalog),str(d)],check=True,stdout=subprocess.DEVNULL,env=env)
   for sub in [d] if lane.startswith('riverhull') else [q for q in d.iterdir() if q.is_dir()]:
    bb=next(sub.rglob('*.bbmodel'));label=json.loads(bb.read_text())['name'];key=slug(label);row=byname[key]
    prior=next(q for q in records if q['identity']==row.identity);files=flatten(sub);files['inventory.png']=(out/prior['candidate']/'icon.png').read_bytes()
    x=readart(out,lane+'_'+script.stem+'_'+key,files,row,'actual rendered face-conflict repair',(script,))
    if x:records.append(x)
 src=HERE/'flockfork_hand32.json';v=json.loads(src.read_text());row=byname['flockfork_sight'];need(v['catalogSHA256']==CATALOG and v['family']==row.family and v['name']==row.label and v['reviewOnly'],'exact separate Flockfork source')
 records.append(readart(out,'flockfork_hand32',{'inventory.png':rawrows(v['art'])},row,'explicit new hand32 comparative sight',(src,)))
 # Exact native32 border-contact repair: strong old icons retained, only a one-pixel translation or single outline tip.
 for oldkey,newkey in [('archived_fit_stonefist_gauntlets','margin_stonefist'),('exact_gui_fit_followon_topknot_pendant','margin_topknot')]:
  old=next(q for q in records if q['candidate']==oldkey);row=byname[slug(old['label'])];im=Image.open(out/oldkey/'icon.png').convert('RGBA')
  if newkey=='margin_stonefist':
   need(im.getbbox()==(3,2,31,32),'exact previous contact');a=Image.new('RGBA',(32,32));a.paste(im,(0,-1));need(a.getchannel('A').tobytes().count(255)==im.getchannel('A').tobytes().count(255),'exact silhouette moved')
  else:
   need(im.getbbox()==(3,1,29,32) and [x for x in range(32) if im.getpixel((x,31))[3]]==[16],'exact lone bottom outline point');a=im.copy();a.putpixel((16,31),(0,0,0,0))
  sources=tuple(ART/k for k in old['sourceFiles'])
  candidate=readart(out,newkey,{'inventory.png':png(a)},row,'exact one-pixel native border correction',sources+(HERE/'collect.py',));candidate['priorRGBA']=old['iconRGBA'];records.append(candidate)
 write(out/'Sources.json',records);return records
if __name__=='__main__':
 from argparse import ArgumentParser
 p=ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args();r=collect(a.catalog,a.out);print(len(r),len({x['identity'] for x in r}))
