"""Pinned official 1.21.1 native RegionFile codec on changed Pith packet only."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
from hashlib import sha256
import json,sys,os,subprocess
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','economy','continental','qa','platform','zapdos','moltres','articuno','wildlife/renewable_population')]
from stage33_pith_physical_successor import REGION,PACKET,h,need
from verify_stage33_pith_successor import FULL
from galespine_lee_spall import records
from stormlee_rainweir import rebuild
from verify_leegrass_final_meadow import raw_states
from verify_with_minecraft import SERVER_SHA256,JAR_PATH
def audit(candidate,jar,java):
 need(h(candidate.read_bytes())==FULL and h(jar.read_bytes())==SERVER_SHA256,'exact native four-block candidate and pinned server bundle')
 with ZipFile(candidate) as z:
  packets=records(z.read(REGION));p=packets[PACKET];states=raw_states(p);water=sum(v['Name']=='minecraft:water' for v in states.values());native=rebuild(bytes(8192),{PACKET:p});need(records(native)=={PACKET:p} and water==5,'wrong isolated actual changed packet')
 with TemporaryDirectory(prefix='origins-pith-native-audit-') as work:
  root=Path(work)
  with ZipFile(jar) as z:cp=[z.extract(n,root) for n in z.namelist() if JAR_PATH.fullmatch(n) and '..' not in Path(n).parts]
  path=root/REGION;path.parent.mkdir();path.write_bytes(native)
  receipt=dict(regions={REGION:dict(chunks=1,dry_blocks=len(states)-water,source_water=water)},terrain_chunks=1,dry_blocks=len(states)-water,source_water=water);(root/'geometry-receipt.json').write_text(json.dumps(receipt))
  source=Path(__file__).with_name('VanillaPithBedsAudit.java').resolve();run=subprocess.run([java,'-Xmx350m','-cp',os.pathsep.join(map(str,cp)),str(source),str(root)],cwd=root,check=True,capture_output=True,text=True,timeout=60)
 return dict(archive=FULL,officialJar=SERVER_SHA256,changedPacket=PACKET,isolatedActualPacketSha=h(p),nativeReadback=run.stdout.strip(),nativeBlocks=len(states),nativeWater=water,serverStarted=False,runtimeActivated=False,stage33AuthorityRepinned=False)
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('candidate',type=Path);p.add_argument('jar',type=Path);p.add_argument('--java',default='java');print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True))
