"""Add the exact aimed Priest Cleanse practice to the integrated V7 review."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
from check_pack_set import inspect
BASE='10fc64e558fa1c1e0f01ba9a5022f1e7f2354dd63ac573b5c76f13a368ea0df9'
CLEANSE='ea6f7140b2cf468d305639a5a1b14f707327e6b75a05472b017e2c16d794f556'
CORE='53d5c67a42b0f5bb7178b3a43f6c917e099f108d49a041cb49551e497260174f'
MEMBER='ORIGINS-Private-Priest-Cleanse-OFF.zip'
def sha(b):return sha256(b).hexdigest()
def integrate(base,cleanse,core,out):
 assert (sha(base),sha(cleanse),sha(core.read_bytes()))==(BASE,CLEANSE,CORE)
 with ZipFile(BytesIO(base)) as z:
  prior=json.loads(z.read('Compatibility-Proof.json'))
  packs={Path(n).name:z.read(n) for n in z.namelist() if n.startswith('REVIEW_ONLY/') and n.endswith('.zip')}
 assert len(packs)==22 and MEMBER not in packs
 old={k:sha(v) for k,v in packs.items()};packs[MEMBER]=cleanse
 now={k:sha(v) for k,v in sorted(packs.items())}
 assert len(packs)==23 and all(now[k]==v for k,v in old.items())
 with TemporaryDirectory() as d:
  paths=[]
  for k,v in sorted(packs.items()):
   p=Path(d)/k;p.write_bytes(v);paths.append(p)
  f,t,r=inspect([core,*paths])
 report={'schema':'origins/integrated-cleanse-review/1','predecessor':BASE,'geometry':prior['geometry'],'members':now,
  'packCount':23,'unchangedMembers':22,'addedMember':MEMBER,'staticCommands':{'functions':f,'functionTags':t,'references':r},
  'defaultOff':True,'nativeCombatVerified':False,'notAPlayableRelease':True}
 with ZipFile(out,'x') as z:
  def write(n,v):z.writestr(ZipInfo(n,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
  for n,v in sorted(packs.items()):write('REVIEW_ONLY/'+n,v)
  write('Compatibility-Proof.json',json.dumps(report,indent=2,sort_keys=True).encode()+b'\n')
  write('README.txt',b'OFF. Current aimed private Priest Cleanse practice plus previous talent candidates. No install or gameplay.\n')
 return {'archive':sha(out.read_bytes()),**report}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('base','cleanse','core','out'):p.add_argument(n,type=Path)
 a=p.parse_args()
 print(json.dumps(integrate(a.base.read_bytes(),a.cleanse.read_bytes(),a.core,a.out),indent=2,sort_keys=True))
