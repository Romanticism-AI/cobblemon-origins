"""Reconcile immutable Java typed scope and physical witness rows against actual pinned staged artifacts."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from collections import defaultdict
import json,re
HERE=Path(__file__).resolve().parent
STAGE='591330e68676e97ac9180e520cd548e8dcd0670d282e059b9e38258c5c44ed4a'
PACKSET='27f7a1e54471d5f8c13b428e946c6a40fc538e920029bba175592ddf6af1f4bc'
def h(raw):return sha256(raw).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def verify(stage,packset):
 need(h(stage.read_bytes())==STAGE and h(packset.read_bytes())==PACKSET,'wrong stage or packset')
 with ZipFile(stage) as z,ZipFile(packset) as r:
  m=json.loads(z.read('STAGED-Review-Proof.json'));p=json.loads(r.read('Review-Proof.json'))
  need(m['packs']==p['packHashes'] and len(m['packs'])==33 and not m['mountAuthorized'] and not m['newMutationAuthority'] and not m['nativeHostMounted'],'not OFF provider stage')
  for n,d in m['packs'].items():need(h(z.read('ORIGINS-Staged-Physical-33-OFF/datapacks/'+n))==h(r.read('REVIEW_ONLY/'+n))==d,'actual staged source differs')
  need(h(z.read('ORIGINS-Staged-Physical-33-OFF/level.dat'))==m['levelDatSha256'],'actual level metadata changed')
 s=(HERE/'FinalPhysicalStageScope.java').read_text();actual=dict(re.findall(r'Map.entry\("(file/[^\"]+)","([0-9a-f]{64})"\)',s));need(actual=={'file/'+k:v for k,v in m['packs'].items()},'native exact roster differs')
 for key,val in dict(GEOMETRY=m['geometry'],PACKSET=PACKSET,STAGE=STAGE,LEVEL=m['levelDatSha256'],PARSER=m['providerParser']).items():need(f'String {key}="{val}"' in s,'native scope constant differs '+key)
 actual={};w=(HERE/'FinalPhysicalWitnessBook.java').read_text()
 for line in w.splitlines():
  found=re.match(r'  Map.entry\("([^\"]+)",List.of\((.*)\)\)',line)
  if found:actual[found[1]]=[(int(x),int(y),int(z),material) for x,y,z,material in re.findall(r'new Block\((-?\d+),(-?\d+),(-?\d+),"([^\"]+)"\)',found[2])]
 expected=defaultdict(list)
 for pack,func,x,y,z,b in p['exactPhysicalStates']:expected[pack+':'+func].append((x,y,z,b))
 expected['fishing:Lower Meltwater Pocket']=[(x,104,z,'minecraft:water') for x,z in ((-1288,-442),(-1287,-442),(-1288,-441),(-1287,-441),(-1286,-441))]
 need(actual==expected and sum(map(len,actual.values()))==281,'native physical witness rows differ')
 return dict(schema='origins/final-physical-native-scope-source-off/1',stage=STAGE,packset=PACKSET,geometry=m['geometry'],exactPackHashes=33,exactWitnessGroups=26,exactWitnessRows=281,nativeScopeAuthorized=False,activated=False,serverStarted=False)
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('stage',type=Path);p.add_argument('packset',type=Path);a=p.parse_args();print(json.dumps(verify(a.stage,a.packset),sort_keys=True))
