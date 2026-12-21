"""Official offline Minecraft syntax/reference audit of exact OFF final physical provider packset.
Field Signs uses one explicit historical syntax-only adapter; never included in an output archive.
"""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from hashlib import sha256
import json,subprocess,sys,re
FINAL="27f7a1e54471d5f8c13b428e946c6a40fc538e920029bba175592ddf6af1f4bc"
CORE='53d5c67a42b0f5bb7178b3a43f6c917e099f108d49a041cb49551e497260174f'
FIELD='96f9e2c407d6f2f16304f0325079f60a2a12f98e568cc5836694b35e5be87c6f'
ADAPTER='633b1560232b418ca8021df49bda2098138677dff35e041ca571fd7cb074506d'
SERVER='e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb'
def h(raw):return sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError(message)
def verify(archive,core,adapter,server):
 need(FINAL is not None and h(archive.read_bytes())==FINAL,'exact independently reviewed final packset required')
 need(h(core.read_bytes())==CORE and h(adapter.read_bytes())==ADAPTER and h(server.read_bytes())==SERVER,'official pinned parser inputs required')
 with TemporaryDirectory(prefix='origins-final-provider-parser-') as temp,ZipFile(archive) as z:
  m=json.loads(z.read('Review-Proof.json'));need(len(m['packHashes'])==33 and not m['runtimeActivated'] and not m['hostRegistered'],'only 33 OFF review')
  need(len(z.namelist())==34 and set(z.namelist())=={'Review-Proof.json'}|{f'REVIEW_ONLY/{n}' for n in m['packHashes']},'unexpected final archive members')
  packs=[]
  for name,digest in sorted(m['packHashes'].items()):
   raw=z.read(f'REVIEW_ONLY/{name}');need(h(raw)==digest and name==Path(name).name and name.endswith('.zip'),'nested exact archive mismatch')
   if name=='ORIGINS-Field-Signs-OFF.zip':need(digest==FIELD,'Field Signs source mismatch');packs.append(adapter)
   else:
    p=Path(temp)/name;p.write_bytes(raw);packs.append(p)
  command=[sys.executable,str(Path(__file__).with_name('verify_with_minecraft.py')),str(core),'--server-jar',str(server)]
  for p in packs:command.extend(('--addon-pack',str(p)))
  result=subprocess.run(command,check=True,text=True,capture_output=True,timeout=150);print(result.stdout,flush=True)
  refs=re.search(r'Pack-set audit: (\d+) functions, (\d+) function tags, (\d+) checked references',result.stdout)
  parsed=re.search(r'Parsed (\d+) function files, (\d+) lines, (\d+) advancement files; rejected (\d+)',result.stdout)
  need(refs is not None and parsed is not None and refs[1]==parsed[1] and int(parsed[4])==0,'official parser counters or refusal')
  return dict(schema='origins/final-physical-providers-native-parser-off/1',archive=FINAL,geometry=m['geometry'],optionalPacks=33,functions=int(refs[1]),functionTags=int(refs[2]),references=int(refs[3]),lines=int(parsed[2]),advancements=int(parsed[3]),parserRejected=0,originalFieldSigns=FIELD,syntaxOnlyAdapter=ADAPTER,serverStarted=False,runtimeActivated=False)
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('archive','core','adapter','server','output'):p.add_argument(n,type=Path)
 a=p.parse_args();proof=verify(a.archive,a.core,a.adapter,a.server)
 with a.output.open('x') as f:json.dump(proof,f,sort_keys=True)
