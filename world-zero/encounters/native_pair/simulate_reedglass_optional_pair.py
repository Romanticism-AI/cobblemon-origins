"""Exact draft geometry and native multi engine, no progression/registration."""
from argparse import ArgumentParser
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import subprocess
from verify_reedglass_optional_pair import sha,need,CATALOG,JAR,MAP,ROOT,proof
from simulate_guardian_multi import SHOWDOWN,PAIRS,MOVES,norm,learned
from study_guardian_multi_balance import EXTRA,EXTRA_MOVES
from rooted_guardians import native_index
MANIFEST='0e0cf510df76b1b21aaa8345e6b28f29e8e19e18c5493a15440c63149e1ad907'
def run(archive,catalog,jar,out,node,seeds):
    need(32<=seeds<=64,'require paired fixed 32–64 seeds')
    raw=json.dumps(proof(archive,catalog,jar),sort_keys=True,separators=(',',':')).encode()+b'\n'
    need(sha(raw)==MANIFEST,'unexpected Reedglass exact draft')
    roots={norm(r['species']):r for r in json.loads(catalog.read_bytes())['registry']}
    index=native_index(jar)
    with ZipFile(jar) as src:
        zipraw=src.read('data/cobblemon/showdown.zip');need(sha(zipraw)==SHOWDOWN,'wrong exact simulator')
        def mon(name,moves):
            d=json.loads(src.read(index[norm(name)]))
            legal=[x for x in moves if learned(d,x,5)]
            need(legal and 'Zapdos' in roots[norm(name)]['realms'],'illegal natural same-realm draft root')
            return dict(species=name,level=5,moves=legal,ability=d['abilities'][0])
        pairs=[[mon(n,(MOVES|EXTRA_MOVES)[n]) for n in row] for row in (*PAIRS['Zapdos'],*EXTRA['Zapdos'])]
        guard=mon('Poliwag',('watergun',))
        base=dict(site='reedglass',realm='Zapdos',variant='optional-two-distinct-poliwag-OFF',
                  guardian=guard,support=guard.copy(),pairs=pairs,basic='watergun',signature='watergun',
                  opening=None,openingTurn=0,rhythm=2,supportBasic='watergun')
        # A second unapproved same-realm support comparison only; do not change the exact draft manifest.
        alternative=dict(base,variant='hypothetical-lotad-support-OFF',support=mon('Lotad',('absorb','astonish')),
                         supportBasic='absorb',supportSignature='absorb')
    with TemporaryDirectory() as d:
        p=Path(d)
        with ZipFile(BytesIO(zipraw)) as z:
            for f in z.infolist():
                target=(p/f.filename).resolve();need(p.resolve() in target.parents or target==p.resolve(),'unsafe archive path')
            z.extractall(p)
        inp=p/'input.json';inp.write_text(json.dumps(dict(cases=[base,alternative],seeds=seeds,balanceStudy=True)))
        result=json.loads(subprocess.check_output([node,str(ROOT/'encounters/simulate_guardian_multi.cjs'),str(p),str(inp)],text=True,timeout=120))
    result.update(schema='origins/reedglass-optional-pair-engine-study/1',mapSha256=MAP,geometryManifestSha256=MANIFEST,
                  catalogSha256=CATALOG,cobblemonSha256=JAR,bundledShowdownSha256=SHOWDOWN,canonicalSoloUnchanged=True,
                  optionalPairApproval=False,actualNativeBattle=False,realPlayer=False,activation=False,
                  comparisonSupportNotInGeometryManifest=True)
    with out.open('x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('archive','catalog','jar','out'):p.add_argument('--'+key,required=True,type=Path)
    p.add_argument('--node',default='node');p.add_argument('--seeds',type=int,default=32)
    a=p.parse_args();run(a.archive,a.catalog,a.jar,a.out,a.node,a.seeds)
