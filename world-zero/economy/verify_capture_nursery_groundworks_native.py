"""Re-read actual 15 changed native packets through official pinned Mojang decoder."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,subprocess,os
from verify_capture_nursery_groundworks import GEOMETRY,CANDIDATE,CHANGED,h,need
from verify_with_minecraft import SERVER_SHA256,JAR_PATH
def verify(base,candidate,proof,mojang,java):
 need((h(base.read_bytes()),h(candidate.read_bytes()),h(mojang.read_bytes()))==(GEOMETRY,CANDIDATE,SERVER_SHA256),'exact source/candidate/Mojang server bundle')
 m=json.loads(proof.read_bytes());need(m['base']==GEOMETRY and m['archive']==CANDIDATE and set(m['regions'])==CHANGED and len(m['touched'])==15,'exact changed packet proof')
 with TemporaryDirectory(prefix='origins-nursery-native-') as w:
  root=Path(w)
  with ZipFile(mojang) as z:cp=[z.extract(n,root) for n in z.namelist() if JAR_PATH.fullmatch(n) and '..' not in Path(n).parts]
  for tag,path in [('old',base),('new',candidate)]:
   with ZipFile(path) as z:
    for n in sorted(CHANGED):
     raw=z.read(n);need(h(raw)==m['regions'][n]['before' if tag=='old' else 'after'],'exact changed region file')
     dest=root/tag/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
  (root/'proof.json').write_bytes(proof.read_bytes())
  source=Path(__file__).resolve().with_name('VanillaCaptureNurseryGroundworksAudit.java')
  result=subprocess.check_output([java,'-Xmx300m','-XX:+UseSerialGC','-cp',os.pathsep.join(cp),str(source),str(root)],cwd=root,timeout=100,text=True)
  need('PASS official Mojang 1.21.1 codec: 15 changed packets, 21534 exact old occupied states, 61 exact native changes (26 add/35 soil)' in result,'native changed-packet acknowledgement absent')
 return {'schema':'origins/capture-nursery-groundworks-native-codec/1','archive':CANDIDATE,'base':GEOMETRY,'officialMojangBundle':SERVER_SHA256,'nativeChangedPackets':15,'oldOccupiedExact':21534,'additions':26,'soilReplacements':35,'modBlocksPlaced':0,'serverStarted':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','candidate','proof','mojang'):p.add_argument(k,type=Path)
 p.add_argument('--java',default='java');a=p.parse_args();print(json.dumps(verify(**vars(a)),sort_keys=True))
