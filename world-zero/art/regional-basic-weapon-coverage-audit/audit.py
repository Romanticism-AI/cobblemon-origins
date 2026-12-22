"""All 45 basic role-held models: exact reconstructed JS/Blockbench pairs and parser receipts, OFF only."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
HERE=Path(__file__).resolve().parent;ART=HERE.parent;EVIDENCE=ART.parent/'qa/evidence'
INDEX='9d03b41b544b30779969c0d8b13b87dd9ff84ec381475beed6bc67737b1170c0'
ROLE={'Warrior':1,'Rogue':2,'Hunter':4,'Mage':8,'Priest':16}
COHORTS=(
 ('regional-tier1-weapon-models','Regional-Tier1-Weapon-Geometry-Offline',1,3),
 ('regional-tier1-hunter-rogue-models','Regional-Tier1-Hunter-Rogue-Geometry-Offline',1,5),
 ('regional-tier2-bow-models','Regional-Tier2-Bow-Geometry-Offline',2,3),
 ('regional-tier2-rogue-models','Regional-Tier2-Rogue-Geometry-Offline',2,3),
 ('regional-tier3-bow-models','Regional-Tier3-Bow-Geometry-Offline',3,3),
 ('regional-tier3-rogue-models','Regional-Tier3-Rogue-Geometry-Offline',3,3),
 ('regional-priest-models','Regional-Priest-Geometry-Offline',None,9),
 ('regional-mage-models','Regional-Mage-Geometry-Offline',None,8),
 ('regional-warrior-models','Regional-Warrior-Geometry-Offline',None,8))
def need(v,m):
 if not v:raise ValueError(m)
def digest(raw):return sha256(raw).hexdigest()
def read(path):raw=path.read_bytes();return raw,json.loads(raw)
def module(path,name):
 s=spec_from_file_location(name,path);m=module_from_spec(s);s.loader.exec_module(m);return m
def pretty(d):return (json.dumps(d,indent=2)+'\n').encode()
def run(index,dest=None):
 raw,d=read(index);need(digest(raw)==INDEX and not d['nativeIssuance'] and len(d['rows'])==126,'exact inactive basic index')
 rr={r['identity']:r for r in d['rows'] if r['slot']=='weapon'};need(len(rr)==45,'exact basic weapon roster')
 all_models={};files={};uuid_seen=set();counts=Counter();cuboids=0;faces=0;cohorts={}
 for i,(source,e,tier,n) in enumerate(COHORTS):
  p=ART/source;raw,src=read(p/'geometry.json');er,ev=read(EVIDENCE/(e+'.json'));codec=ev['officialCodec']
  need(ev['basicNativeIndexSHA256']==INDEX and ev['geometrySHA256']==digest(raw) and not ev['mounted'] and not ev['nativeClientVerified'] and not ev['customModelDataAssigned'],'exact inactive geometry evidence')
  need(len(src['models'])==len(ev['models'])==len(codec['models'])==n and set(ev['models'])==set(codec['models'])=={s['identity'] for s in src['models']},'exact cohort roster')
  m=module(p/'build.py',f'geometry_{i}')
  cohorts[source]={'geometrySHA256':digest(raw),'evidenceSHA256':digest(er),'sourceBuilderSHA256':digest((p/'build.py').read_bytes()),'models':n}
  for s in src['models']:
   id_=s['identity'];need(id_ in rr and id_ not in all_models,'unique weapon identity')
   r=rr[id_];t=s.get('tier',tier);need(t in (1,2,3) and r['label']==s['label'] and r['roleMask']==ROLE[s['role']] and r['tier']==t,'exact role/tier/label')
   bb,j,tex=m.build(s);slug=id_.split('/')[1];v=ev['models'][id_];w=codec['models'][id_]
   n=len(j['elements']);need(len(bb['elements'])==n==v['namedCuboids']==w['elements'] and w['negativeRefusals']==2 and bb['name']==r['label'] and v['modelSelector'] is None and not v['visualApproval'],'exact model proof')
   for b,e in zip(bb['elements'],j['elements']):
    need(b['uuid'] not in uuid_seen and b['from']==e['from'] and b['to']==e['to'] and b['origin']==e['rotation']['origin'] and b['rotation'][2]==e['rotation']['angle'],'Java/editor geometry and UUID parity')
    uuid_seen.add(b['uuid'])
    for f in ('north','east','south','west','up','down'):
     scale=bb['resolution']['width']/16
     need(b['faces'][f]['uv']==[q*scale for q in e['faces'][f]['uv']],'native face UV parity')
     faces+=1
   cuboids+=n
   rawfiles={slug+'.bbmodel':pretty(bb),slug+'.json':pretty(j),slug+'.png':tex}
   newhashes={k:digest(b) for k,b in rawfiles.items()}
   need(newhashes==v['files'] and newhashes[slug+'.json']==w['modelSHA256'],'exact regenerated model/texture bytes and codec')
   for name,b in rawfiles.items():files['EditableAndJava/'+id_.split(':')[1]+'/'+name]=b
   all_models[id_]={'label':r['label'],'tier':t,'role':s['role'],'cuboids':n,'files':newhashes,'source':source,'negativeParserControls':2}
   counts[s['role']]+=1
 need(set(all_models)==set(rr) and set(counts.values())=={9} and set(counts)==set(ROLE),'45 role weapons complete')
 need(cuboids==703 and faces==4218 and len(uuid_seen)==703,'exact aggregate geometry counts')
 proof={'schema':'origins/regional-basic-weapon-model-coverage-audit/1','inactiveBasicIndexSHA256':INDEX,'cohorts':cohorts,'models':all_models,'weaponRoleCoverage':dict(counts),'modelCount':45,'cuboidCount':cuboids,'javaEditorFaceParity':faces,'negativeParserControls':90,'nativeClientObserved':False,'mounted':False,'modelSelectorCount':0,'visualApprovalCount':0,'wornArmorModelCount':0,'shieldModelCount':0,'dualWieldRuntimeVerified':False,'bowDrawAnimationVerified':False}
 if dest is not None:
  with ZipFile(dest,'x') as z:
   def add(n,raw):
    e=ZipInfo(n,date_time=(2020,1,1,0,0,0));e.compress_type=ZIP_DEFLATED;z.writestr(e,raw)
   for name,b in sorted(files.items()):add(name,b)
   add('Review-Only.json',pretty(proof))
 return proof
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('index',type=Path);p.add_argument('dest',type=Path);a=p.parse_args();print(json.dumps(run(a.index,a.dest),indent=2))
