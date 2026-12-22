"""Exact combined native Mojang full geometry read; no server boot."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,subprocess,os
from verify_capture_nursery_rimewood_combined import COMBINED,h,need,WORLD
from verify_rimewood_wet_codec import SERVER_SHA256,JAR_PATH,REGION
def verify(candidate,mojang,java):
 need((h(candidate.read_bytes()),h(mojang.read_bytes()))==(COMBINED,SERVER_SHA256),'exact combined and official bundle pins')
 with TemporaryDirectory(prefix='origins-nursery-rimewood-native-') as w:
  root=Path(w)
  with ZipFile(mojang) as z:cp=[z.extract(n,root) for n in z.namelist() if JAR_PATH.fullmatch(n) and '..' not in Path(n).parts]
  with ZipFile(candidate) as z:
   names=z.namelist();r=json.loads(z.read('geometry-receipt.json'))
   need(len(names)==len(set(names)) and set(names)=={'README.txt','geometry-receipt.json',*r['regions']} and r['source_water']==113 and r['terrain_chunks']==16909 and r['dry_blocks']==49139745,'native combined archive inventory')
   for n,v in r['regions'].items():
    need(REGION.fullmatch(n) and z.getinfo(n).file_size<270_000_000,'invalid native region')
    raw=z.read(n);need(h(raw)==v['sha256'],'region integrity')
    path=root/n;path.parent.mkdir(exist_ok=True);path.write_bytes(raw)
   (root/'geometry-receipt.json').write_text(json.dumps(r))
  src=WORLD/'qa/VanillaRimewoodWetAudit.java'
  result=subprocess.check_output([java,'-Xmx640m','-cp',os.pathsep.join(cp),str(src),str(root),'full'],cwd=root,text=True,timeout=180)
  expected='Mojang 1.21.1 RegionFile NBT and block-state codec decoded 16,909 chunks, 36,034 sections, 49,139,745 dry blocks, 113 exact source-level water cells.'
  need(expected in result,'unexpected official native combined evidence')
 return {'schema':'origins/capture-nursery-rimewood-combined-native/1','archive':COMBINED,'officialJar':SERVER_SHA256,'nativeReadback':expected,'runtimeActivated':False,'nativePlayed':False,'serverStarted':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('candidate',type=Path);p.add_argument('mojang',type=Path);p.add_argument('--java',default='java')
 print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True))
