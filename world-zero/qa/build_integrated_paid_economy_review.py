"""Exact next OFF compatibility candidate, shared Windfold plus paid Workshop/Cook."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'economy'),str(ROOT/'continental'),str(ROOT)]
import workshop_paid_delivery as workshop
import shore_cook_paid_delivery as cook
BASE='f54f07e0877c494c080a81ec7bfeb3b29c24dbb02de89f806ab3bc3a476895d5'
STORM='618fa4f0ad6f0752477deb6c3ce3f633c2123f6a1e69467d781c9779a312d454'
WORKSHOP='ORIGINS-Canonical-Workshops-OFF.zip'
COOK='Shore-Field-Cook-Scoped-XP-OFF.zip'
COOK_PAID='32691aaf8a1731f8586b18b3f62fb9a3b1f00b4adbe5b0ba26d49d49888eb519'
def sha(r):return sha256(r).hexdigest()
def need(ok,why):
    if not ok:raise ValueError(why)
def build(base,out):
    need(sha(base)==BASE,'Exact Windfold integration predecessor required')
    with ZipFile(BytesIO(base)) as z:
        names=z.namelist();need(len(names)==len(set(names)),'Repeated archive name')
        packs={Path(n).name:z.read(n) for n in names if n.startswith('REVIEW_ONLY/') and n.endswith('.zip')}
        previous=json.loads(z.read('Compatibility-Proof.json'))
    need(len(packs)==19 and sha(packs['ORIGINS-Canonical-Stormfern-OFF.zip'])==STORM,'Changed Windfold membership')
    originals={n:sha(v) for n,v in sorted(packs.items())}
    paid=workshop.bundle(packs[WORKSHOP])
    need(sha(paid)==cook.WORKSHOP,'Incorrect exact paid Workshop')
    shore=cook.bundle(packs[COOK],paid)
    need(sha(shore)==COOK_PAID,'Incorrect exact paid Cook')
    packs.update({WORKSHOP:paid,COOK:shore})
    resolved={n:sha(v) for n,v in sorted(packs.items())}
    need({n for n in originals if originals[n]!=resolved[n]}=={WORKSHOP,COOK},'Unrelated pack change')
    code=set()
    for data in packs.values():
        with ZipFile(BytesIO(data)) as z:
            need(len(set(z.namelist()))==len(z.namelist()) and z.testzip() is None,'Invalid pack')
            for n in z.namelist():
                if n.startswith('data/') and n.endswith('.mcfunction'):
                    need(n not in code,'Duplicate function '+n);code.add(n)
    result={'schema':'origins/integrated-alpha-paid-economy-review/1','predecessor':BASE,
       'members':resolved,'unchangedMembers':17,'packCount':19,'workshopRecipes':15,'workshopGradeSorting':8,
       'cookConcreteSlots':36,'geometry':previous['geometry'],'sharedStormfern':STORM,
       'functionsInAddonPacks':len(code),'initiallyOff':True,'runtimeActivated':False,
       'crashAtomic':False,'nativePaymentVerified':False,'notAPlayableRelease':True}
    with ZipFile(out,'x') as z:
        def write(n,v):z.writestr(ZipInfo(n,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
        for n,v in sorted(packs.items()):write('REVIEW_ONLY/'+n,v)
        write('Compatibility-Proof.json',json.dumps(result,indent=2,sort_keys=True).encode()+b'\n')
        write('README.txt',b'OFF private compatibility review. No server, save, release or install. No native payment proven.\n')
    return {'archive':sha(out.read_bytes()),**result}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();print(json.dumps(build(a.base.read_bytes(),a.out),indent=2,sort_keys=True))
