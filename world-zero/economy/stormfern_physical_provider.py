"""Separate corrected Stormfern physical host provider with exact validated native shapes."""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from hashlib import sha256
import json
from iceglass_commercial_miner import need
from author_stormfern_physical_hosts import ADDITIONS
GEOMETRY='9d39fbb442129ec0829861d006e0329a11ac340e0e317cf54637848ee925569a'
SOURCE='618fa4f0ad6f0752477deb6c3ce3f633c2123f6a1e69467d781c9779a312d454'
NS='origins_canonical_stormfern';P=f'data/{NS}/function/'
def h(v):return sha256(v).hexdigest()
def build(geometry,raw):
    need(h(geometry)==GEOMETRY and h(raw)==SOURCE,'exact current physical Stormfern candidate and source')
    with ZipFile(BytesIO(raw)) as z:f={n:z.read(n) for n in z.namelist()}
    old=dict(f);plant=f[P+'plant/overworld.mcfunction'].decode().splitlines();arm=f[P+'operator/arm.mcfunction'].decode().splitlines()
    checks=[f'execute unless function {NS}:shape/{k} run return 0' for k in ('shelf','clay','bank')]
    need(plant[-4:]==[*checks,'return 1'] and plant[5]=='execute unless score #armed owxsf_gate matches 0 run return 0' and sum('run setblock' in s for s in plant)==6,'unexpected old plant source')
    f[P+'plant/overworld.mcfunction']=('\n'.join([*plant[:6],*checks,'return 1'])+'\n').encode()
    need(arm[-2:]==['scoreboard players set #armed owxsf_gate 1','return 1'],'unexpected arm source')
    f[P+'operator/arm.mcfunction']=('\n'.join([*arm[:-2],*checks,*arm[-2:]])+'\n').encode()
    f['origins-physical-stormfern-provider.json']=json.dumps({'schema':'origins/stormfern-physical-provider/1','base':SOURCE,'geometry':GEOMETRY,'hosts':sorted((list(k),v) for k,v in ADDITIONS.items()),'dynamicPlacement':False,'active':False,'nativeAuthority':False},sort_keys=True).encode()
    need([n for n in old if old[n]!=f[n]]==[P+'operator/arm.mcfunction',P+'plant/overworld.mcfunction'] or set(n for n in old if old[n]!=f[n])=={P+'operator/arm.mcfunction',P+'plant/overworld.mcfunction'},'unrelated provider changed')
    out=BytesIO()
    with ZipFile(out,'w') as z:
      for k,v in sorted(f.items()):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('geometry','source','out'):p.add_argument(k,type=Path)
    a=p.parse_args();raw=build(a.geometry.read_bytes(),a.source.read_bytes())
    with a.out.open('xb') as f:f.write(raw)
    print(h(raw))
