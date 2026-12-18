"""Stage only the exact native Leegrass geometry + Stormfern Bank replacement."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from shutil import rmtree
from zipfile import ZipFile
from prepare import prepare

BASE='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
OVERLAY='1223536f3ff033cbe6f3b4cd509b615680cd8ab7242bc5a68aa87c132e668a38'
PLAN='f39e5781a366e4799b62580ab1669efc8e0f9c1f5d595405856d954a646f472f'
OLD_REGION='bc8a1b4439dc84ca9daab6dcf3a13f16051bb0f229bb8252a8b7dfeb9c5cfb68'
NEW_REGION='6f06b0b85a416151e74441c602765621a6782168db459ad493959773c0efc9a9'
SHARED='1f58c7febba46247bf322123c71191e1413f09801a3da18062ce0d3fface109d'
MOSS_PROOF='9a99e0dd7e301305fc60aca8939d4959063544933a5d0e5c72a5d39ea40e1b0a'
FOLDER='ORIGINS-Private-Rehearsal'
FILENAME='ORIGINS-Canonical-Stormfern-OFF.zip'
REGION='region/r.1.0.mca'
def h(data): return sha256(data).hexdigest()
def need(path,pin):
    raw=path.read_bytes()
    if h(raw)!=pin: raise ValueError('wrong exact private input: '+path.name)
    return raw

def stage(base,overlay,plan,shared,jar,out):
    if not out.name.startswith('origins-leegrass-bank-private-') or out.exists():
        raise ValueError('fresh named private fixture required')
    need(base,BASE)
    need(overlay,OVERLAY)
    plan_raw=need(plan,PLAN)
    shared_raw=need(shared,SHARED)
    with ZipFile(shared) as pack: moss=pack.read('origins-leegrass-stormfern-proof.json')
    if h(moss)!=MOSS_PROOF: raise ValueError('wrong independent Moss Fold witness')
    with ZipFile(base) as a: old_pack=h(a.read(FOLDER+'/datapacks/'+FILENAME))
    with ZipFile(overlay) as a: fresh=a.read(REGION)
    if h(fresh)!=NEW_REGION: raise ValueError('wrong exact Leegrass region')
    try:
        prepare(base,out,jar)
        region=out/FOLDER/REGION
        old=out/FOLDER/'datapacks'/FILENAME
        if h(region.read_bytes())!=OLD_REGION or h(old.read_bytes())!=old_pack:
            raise ValueError('only one exact existing region and canonical Stormfern may be replaced')
        old.write_bytes(shared_raw)
        region.write_bytes(fresh)
        (out/'Leegrass-Ordinary-Walk-Plan.json').write_bytes(plan_raw)
        (out/'Leegrass-Moss-Fold-Proof.json').write_bytes(moss)
        if (out/'eula.txt').exists(): raise ValueError('dry cannot contain EULA')
    except BaseException:
        if out.is_dir(): rmtree(out)
        raise

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ('base','overlay','plan','shared','jar','out'): p.add_argument(name,type=Path)
    a=p.parse_args()
    stage(a.base,a.overlay,a.plan,a.shared,a.jar,a.out)
