"""Reconstruct and cross-check all 126 inactive original basic equipment sprites and 20 held models."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json,re
from PIL import Image
HERE=Path(__file__).resolve().parent;ART=HERE.parent;EVIDENCE=ART.parent/'qa/evidence'
INDEX='9d03b41b544b30779969c0d8b13b87dd9ff84ec381475beed6bc67737b1170c0'
ICONS=(
 ('regional-tier1-gear-concepts','Regional-Tier1-Gear-Concepts-Offline',1,15),
 ('regional-tier1-auxiliary-gear','Regional-Tier1-Auxiliary-Concepts-Offline',1,15),
 ('regional-tier1-role-weapon-concepts','Regional-Tier1-Role-Weapons-Offline',1,12),
 ('regional-tier2-armor-concepts','Regional-Tier2-Armor-Offline',2,12),
 ('regional-tier2-accessory-concepts','Regional-Tier2-Accessories-Offline',2,15),
 ('regional-tier2-role-weapon-concepts','Regional-Tier2-Role-Weapons-Offline',2,15),
 ('regional-tier3-armor-concepts','Regional-Tier3-Armor-Offline',3,12),
 ('regional-tier3-accessory-concepts','Regional-Tier3-Accessories-Offline',3,15),
 ('regional-tier3-role-weapon-concepts','Regional-Tier3-Role-Weapons-Offline',3,15))
MODELS=(
 ('regional-tier1-weapon-models','Regional-Tier1-Weapon-Geometry-Offline',1,3),
 ('regional-tier1-hunter-rogue-models','Regional-Tier1-Hunter-Rogue-Geometry-Offline',1,5),
 ('regional-tier2-bow-models','Regional-Tier2-Bow-Geometry-Offline',2,3),
 ('regional-tier2-rogue-models','Regional-Tier2-Rogue-Geometry-Offline',2,3),
 ('regional-tier3-bow-models','Regional-Tier3-Bow-Geometry-Offline',3,3),
 ('regional-tier3-rogue-models','Regional-Tier3-Rogue-Geometry-Offline',3,3))
ROLE={'Warrior':1,'Rogue':2,'Hunter':4,'Mage':8,'Priest':16}
def need(v,m):
 if not v:raise ValueError(m)
def digest(raw):return sha256(raw).hexdigest()
def read(p):return p.read_bytes(),json.loads(p.read_text())
def pin(d):return d.get('draftNativeIndexSHA256',d.get('basicNativeIndexSHA256',d.get('basicIndexSHA256')))
def pixels(s,pal):
 im=Image.new('RGBA',(16,16));ys=set()
 for x,y,r in s['runs']:
  need(1<=x and x+len(r)<=15 and 1<=y<=14 and y not in ys and set(r)<=set(pal)|{'.'},'invalid manual row')
  ys.add(y)
  for i,v in enumerate(r):
   if v!='.':im.putpixel((x+i,y),tuple(bytes.fromhex(pal[v]))+(255,))
 b=BytesIO();im.save(b,format='PNG',compress_level=9);return b.getvalue()
def run(index,dest=None):
 rr,j=read(index);need(digest(rr)==INDEX and not j['nativeIssuance'] and len(j['rows'])==126,'exact inactive source index')
 by={r['identity']:r for r in j['rows']};need(len(by)==126,'unique index')
 icons={};pngs={};models={};cohorts={}
 for dir_,e,tier,count in ICONS:
  raw,src=read(ART/dir_/'manual.json');er,ev=read(EVIDENCE/(e+'.json'))
  need(pin(ev)==INDEX and ev['manualSHA256']==digest(raw) and ev['conceptOnly'] and not ev['nativeClientVerified'] and not ev['modelCodesAssigned'] and not ev.get('mounted',ev.get('registeredOrMounted')),'exact OFF sprite proof')
  need(len(src['studies'])==len(ev['items'])==count and {s['identityDraft'] for s in src['studies']}==set(ev['items']),'complete cohort')
  cohorts[dir_]={'sourceSHA256':digest(raw),'evidenceSHA256':digest(er),'count':count}
  for s in src['studies']:
   id_=s['identityDraft'];need(id_ in by and id_ not in icons,'unique canonical icon');r=by[id_];v=ev['items'][id_]
   label=s.get('label',s.get('concept'));slot=s.get('slot','weapon')
   need(r['tier']==tier and r['requiredLevel']==(1,4,7)[tier-1] and r['slot']==slot and r['label']==label,'index identity slot/tier')
   role=ROLE[s['role']] if slot=='weapon' else 1 if slot=='shield' else 31
   group=s.get('affixGroup',('ring_offense' if dir_=='regional-tier1-gear-concepts' else 'ring_defense') if slot=='ring' else None)
   need((r['roleMask'],r['affixGroup'])==(role,group),'index role/affix')
   expected=(v.get('labelDraft',v.get('label')),v.get('tierDesign',v.get('tier')),v.get('roleMaskDraft',v.get('roleMask',v.get('draftNativeCarrierProposal',{}).get('roleMask'))))
   need(expected==(label,tier,role) and v['customModelData'] is None and not v['approvedForEquip'],'evidence identity/hold')
   png=pixels(s,src['palettes'][s['realm']]);need(digest(png)==v['candidatePNG_SHA256'],'reconstruction mismatch')
   icons[id_]={'label':label,'tier':tier,'slot':slot,'roleMask':role,'affixGroup':group,'source':dir_,'candidatePNG_SHA256':digest(png)};pngs[id_]=png
 need(set(icons)==set(by) and len({v['candidatePNG_SHA256'] for v in icons.values()})==126,'all 126 independently distinct bytes')
 for dir_,e,tier,count in MODELS:
  raw,src=read(ART/dir_/'geometry.json');er,ev=read(EVIDENCE/(e+'.json'));codec=ev['officialCodec']
  need(pin(ev)==INDEX and ev['geometrySHA256']==digest(raw) and not ev['mounted'] and not ev['nativeClientVerified'] and not ev['customModelDataAssigned'],'exact OFF geometry proof')
  need(len(src['models'])==len(ev['models'])==len(codec['models'])==count and {m['identity'] for m in src['models']}==set(ev['models'])==set(codec['models']),'exact model cohort')
  cohorts[dir_]={'sourceSHA256':digest(raw),'evidenceSHA256':digest(er),'count':count}
  for m in src['models']:
   id_=m['identity'];r=by[id_];v=ev['models'][id_];w=codec['models'][id_];n=len(m['parts'])
   need(id_ not in models and r['label']==m['label'] and r['slot']=='weapon' and r['tier']==tier and r['roleMask']==ROLE[m['role']],'exact geometry index')
   slug=id_.split('/')[1];need(v['namedCuboids']==w['elements']==n and w['negativeRefusals']==2 and v['modelSelector'] is None and not v['visualApproval'] and v['files'][slug+'.json']==w['modelSHA256'],'native model evidence mismatch')
   models[id_]={'label':m['label'],'tier':tier,'roleMask':r['roleMask'],'source':dir_,'cuboids':n,'nativeJavaModelSHA256':w['modelSHA256'],'negativeParserControls':2}
 hunterrogue={id_ for id_,r in by.items() if r['slot']=='weapon' and r['roleMask'] in (2,4)}
 need(len(hunterrogue)==18 and hunterrogue<=set(models) and len(models)==20,'complete hunter/rogue')
 counts=Counter((id_.split(':')[1].split('/')[0],v['tier']) for id_,v in icons.items());need(len(counts)==9 and set(counts.values())=={14},'realm/tier parity')
 unknown=[{'id':k,'label':r['label'],'tier':r['tier'],'roleMask':r['roleMask']} for k,r in by.items() if r['slot']=='weapon' and k not in models]
 proof={'schema':'origins/regional-basic-art-coverage-audit/1','basicNativeIndexSHA256':INDEX,'cohorts':cohorts,'realmTierCounts':{f'{k[0]}/{k[1]}':v for k,v in sorted(counts.items())},'iconDrafts':icons,'heldModelDrafts':models,'missingRoleHeldModelDrafts':unknown,'iconCount':len(icons),'heldModelCount':len(models),'hunterRogueCoverage':18,'cuboids':sum(v['cuboids'] for v in models.values()),'selectorCount':0,'nativeClientVisualApprovalCount':0,'mounted':False,'coverageOfWornArmorTextures':0}
 if dest is not None:
  with ZipFile(dest,'x') as z:
   def add(n,raw):
    e=ZipInfo(n,date_time=(2020,1,1,0,0,0));e.compress_type=ZIP_DEFLATED;z.writestr(e,raw)
   for id_,raw in sorted(pngs.items()):add('Sprites16/'+id_.split(':')[1]+'.png',raw)
   add('Review-Only.json',(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode())
 return proof
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('index',type=Path);p.add_argument('dest',type=Path);a=p.parse_args();print(json.dumps(run(a.index,a.dest),indent=2,sort_keys=True))
