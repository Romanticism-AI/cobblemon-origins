"""Exact compact StageII root/species/role/realm identity mapping, not approval."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from rooted_guardians import native_index
from simulate_guardian_multi import norm,CATALOG,JAR
def build(catalog,jar):
    if sha256(catalog.read_bytes()).hexdigest()!=CATALOG or sha256(jar.read_bytes()).hexdigest()!=JAR:raise ValueError('wrong exact native root sources')
    idx=native_index(jar);out=[]
    for r in json.loads(catalog.read_bytes())['registry']:
        file=idx[norm(r['species'])];name=file.rsplit('/',1)[1].removesuffix('.json')
        out.append(dict(root=r['id'],species='cobblemon:'+name,realm=sorted(x.lower() for x in r['realms']),className=r['class']))
    if len(out)!=90 or len({x['root'] for x in out})!=90:raise ValueError('wrong exact root count')
    return (json.dumps(dict(schema='origins/stage33-native-linked-root-identity-review/1',catalogSha256=CATALOG,cobblemonSha256=JAR,approval=False,rows=out),sort_keys=True,separators=(',',':'))+'\n').encode()
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('catalog','jar','out'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();raw=build(a.catalog,a.jar);a.out.write_bytes(raw);print(sha256(raw).hexdigest())
