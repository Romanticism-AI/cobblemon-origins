"""Stage exact triple from immutable inputs; never accept EULA or start a process."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile
from compose_private_three_expansions import OPTIONS, KILN_REGION, MANIFEST, SOURCE, WORLD, need, sha
from stage_private_two_banks import stage as stage_two, NAME as DUAL_MARKER
from stage_kilnward_fumarole import read

OVERLAY='88cf4330d5d3b1af75774bd7a209162b8644c12eb2146314fb2dbf5766b01a42'
PROOF='a974c1b82bab140f48a5fbe9f881d6ce7e5eac8575083e11320d74a3f6e7096d'
TREAD='6f60ccadce636096604376fd54784fc5d4bac91b150766a417755ccac116f770'
KILN_MARKER='Kilnward-Fumarole-Tread.json'

def stage(archive,rimefold,splitreed,dual,kilnward,triple,server_jar,output):
    need(sha(triple.read_bytes())==OVERLAY,'not exact original three expansion regions')
    with ZipFile(triple) as z:
        need(len(z.namelist())==4 and set(z.namelist())=={*OPTIONS,MANIFEST},'unexpected three-region archive members')
        proof=z.read(MANIFEST)
        need(sha(proof)==PROOF,'wrong exact triple staging manifest')
        want={n:z.read(n) for n in OPTIONS}
    need(all(sha(want[n])==p[2] for n,p in OPTIONS.items()),'nonexact member, talus or Slatewake forbidden')
    k=OPTIONS[KILN_REGION]
    need(sha(kilnward.read_bytes())==k[0],'expected original isolated Kilnward')
    with ZipFile(kilnward) as z:
        need(set(z.namelist())=={KILN_REGION,k[4]} and z.read(KILN_REGION)==want[KILN_REGION],'wrong exact Kilnward region')
        doc=z.read(k[4])
    need(sha(doc)==k[3],'wrong signed native Kilnward tread manifest')
    north,south,low,rim=json.loads(doc)['paths']
    _,cells=read(want[KILN_REGION])
    def rows(path):
        return [(x,y,z,cells[x,y-1,z]) for x,y,z in path]
    tread=json.dumps(dict(out=rows(north[:-1]+low[:-1]+south[::-1]),
                          back=rows(south[:-1]+rim[::-1][:-1]+north[::-1]))).encode()
    need(sha(tread)==TREAD,'Kilnward path differs from separately proven exact native walk')
    stage_two(archive,rimefold,splitreed,dual,server_jar,output)
    need((output/'source.sha256').read_text().strip()==SOURCE,'source changed when staging')
    for name in OPTIONS.keys()-{KILN_REGION}:
        need((output/WORLD/name).read_bytes()==want[name],'dual stage differs from triple bytes')
    target=output/WORLD/KILN_REGION
    need(sha(target.read_bytes())==k[1],'wrong source Kilnward region')
    target.write_bytes(want[KILN_REGION])
    (output/DUAL_MARKER).unlink()
    for n,b in ((MANIFEST,proof),(KILN_MARKER,tread)):
        with (output/n).open('xb') as f:f.write(b)
    need(not any((output/p).exists() for p in ('eula.txt','logs',WORLD+'/playerdata',WORLD+'/session.lock')),
         'unexpected startup artifact in dry-only stage')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('archive','rimefold','splitreed','dual','kilnward','triple','server-jar','output'):
        p.add_argument('--'+n,type=Path,required=True)
    stage(**vars(p.parse_args()))
