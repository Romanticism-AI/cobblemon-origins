"""Actual bundled engine, separate hypothetical clone moves; never learned or granted."""
from argparse import ArgumentParser
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import subprocess
from verify_reedglass_optional_pair import CATALOG,JAR,MAP,sha,need
from build_reedglass_solo_scope import build
from simulate_reedglass_canonical_solo import PIN
from simulate_guardian_multi import SHOWDOWN,learned
from rooted_guardians import native_index
def run(archive,catalog,jar,node,seeds,out,limited=False):
    need(32<=seeds<=64,'32–64 deterministic seeds')
    manifest=json.dumps(build(archive,catalog,jar),sort_keys=True,separators=(',',':')).encode()+b'\n'
    need(sha(manifest)==PIN,'wrong canonical solo scope')
    idx=native_index(jar)
    with ZipFile(jar) as z:
        bundled=z.read('data/cobblemon/showdown.zip');need(sha(bundled)==SHOWDOWN,'wrong exact engine')
        mag=json.loads(z.read(idx['magikarp']))
        levels={int(s.split(':')[0]):s.split(':')[1] for s in mag['moves'] if s.split(':')[0].isdigit()}
        need(levels=={1:'splash',15:'tackle',25:'flail'},'changed Magikarp natural native learnset')
        players=[]
        for l in (3,5,10):
            for move in ((None,'tackle') if limited else (None,'tackle','flail')):
                moves=['splash']+([move] if move else [])
                need(not move or not learned(mag,move,l),'scenario attack must not be mislabeled as naturally learned')
                players.append(dict(species='Magikarp',root='F003',role='Warrior',level=l,moves=moves,ability=mag['abilities'][0],
                    scenarioAffordance=move,scenarioPp=5 if limited and move else None,originalNaturalMoves=['splash'],temporaryCloneOnly=bool(move)))
        def guard(name,level,moves,variant,**extra):
            data=json.loads(z.read(idx[name.lower()]));need(all(learned(data,m,level) for m in moves),'illegal draft guardian stock move')
            return dict(species=name,level=level,moves=moves,ability=data['abilities'][0],variant=variant,**extra)
        guardians=[guard('Poliwag',5,['watergun'],'canonical-proposed-watergun'),
                   guard('Lotad',3,['astonish','absorb'],'lotad-avoid-super-effective-level3-draft',
                         primary='astonish',primaryAgainstGhost='absorb',avoidSuperEffective=True)]
    with TemporaryDirectory() as d:
        p=Path(d)
        with ZipFile(BytesIO(bundled)) as z:
            for f in z.infolist():
                target=(p/f.filename).resolve();need(p.resolve() in target.parents or target==p.resolve(),'unsafe engine path')
            z.extractall(p)
        inp=p/'input.json';inp.write_text(json.dumps(dict(players=players,guardians=guardians,seeds=seeds)))
        result=json.loads(subprocess.check_output([node,str(Path(__file__).with_name('simulate_reedglass_canonical_solo.cjs')),str(p),str(inp)],text=True,timeout=120))
    result.update(schema='origins/f003-stock-battle-only-affordance-engine-study/1',mapSha256=MAP,soloManifestSha256=PIN,
                  catalogSha256=CATALOG,cobblemonSha256=JAR,bundledShowdownSha256=SHOWDOWN,authorization=False,
                  actualNativeClient=False,actualNativeServer=False,actualNativeCloneInvoked=False,originalRootMutation=False,
                  naturalLearnset=levels,tackleCloneSourceCandidate=True,flailComparisonOnly=not limited,actualClassEffect=False,limitedCurrentPp=limited)
    with out.open('x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('archive','catalog','jar','out'):p.add_argument('--'+k,required=True,type=Path)
    p.add_argument('--node',default='node');p.add_argument('--seeds',type=int,default=32)
    p.add_argument('--limited',action='store_true');a=p.parse_args();run(a.archive,a.catalog,a.jar,a.node,a.seeds,a.out,a.limited)
