"""Stage only the exact original Rimefold and Splitreed in one disposable fixture."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile

from compose_private_two_banks import PINS, RIME_REGION, SPLIT_REGION, need, sha, RIME_PROOF
from stage_splitreed_native import plan, MARK, WORLD, prepare

COMBINED='49276079ccf9e5623066e978f09ab575f5a8568ded28d85bfb0f9f56de970275'
RECEIPT='ae16844f5dd3e66a098acd38365f6b48a6345b3323d2743e0e1e1f3bb195cdb7'
TREAD='0ddb62183f967420af45e737b931ac6ee881e0471ab9df8c95d60b9bcd8d3678'
NAME='Rimefold-Splitreed-Proof.json'

def stage(archive,rimefold,splitreed,combined,server_jar,output):
    from rimefold_basin import read
    split,splitplan=plan(archive,splitreed)
    need(sha(rimefold.read_bytes())==PINS[RIME_REGION][0] and sha(combined.read_bytes())==COMBINED,'unreviewed combined input')
    with ZipFile(rimefold) as r, ZipFile(combined) as c:
        a=r.read(RIME_REGION); proof=r.read('Rimefold-Basin-Proof.json'); receipt=c.read(NAME)
        need(sha(a)==PINS[RIME_REGION][2] and sha(proof)==RIME_PROOF and sha(receipt)==RECEIPT,'exact proof drift')
        need(set(c.namelist())=={RIME_REGION,SPLIT_REGION,NAME} and c.read(RIME_REGION)==a and c.read(SPLIT_REGION)==split,
             'combined package does not match independently tested exact regions')
    _,blocks=read(a,True)
    w,e,u,l=json.loads(proof)['paths']
    def rows(q):return [[x,y,z,blocks[x,y-1,z]] for x,y,z in q]
    t=json.dumps(dict(out=rows(w[:-1]+u[:-1]+e[::-1]),back=rows(e[:-1]+l[::-1][:-1]+w[::-1]))).encode()
    need(sha(t)==TREAD,'changed original Rimefold native tested route')
    prepare(archive,output,server_jar)
    for name,new in ((RIME_REGION,a),(SPLIT_REGION,split)):
        target=output/WORLD/name
        need(sha(target.read_bytes())==PINS[name][1],'not original exact region')
        target.write_bytes(new)
    for n,b in ((NAME,receipt),('Rimefold-Basin-Proof.json',proof),('Rimefold-Tread.json',t),
                (MARK,(json.dumps(splitplan,separators=(',',':'))+'\n').encode())):
        with (output/n).open('xb') as f:f.write(b)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('archive','rimefold','splitreed','combined','server-jar','output'):
        p.add_argument('--'+n,type=Path,required=True)
    stage(**vars(p.parse_args()))
