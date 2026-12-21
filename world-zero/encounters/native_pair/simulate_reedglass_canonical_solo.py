"""Exact standalone native-level-3 and level-5 solo comparison, no native runtime."""
from argparse import ArgumentParser
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import subprocess
from verify_reedglass_optional_pair import ROOT,MAP,CATALOG,JAR,sha,need
from build_reedglass_solo_scope import build
from simulate_guardian_multi import SHOWDOWN,PAIRS,MOVES,norm,learned
from study_guardian_multi_balance import EXTRA,EXTRA_MOVES
from rooted_guardians import native_index
PIN='9f0776ea64c6d14f9237a7126ff4c5a960b17e99d61cd0837b9c279d758542c8'
def run(archive,catalog,jar,node,seeds,out,guardian_level=5):
    need(32<=seeds<=64 and guardian_level in (3,4,5),'32–64 deterministic seeds and explicit draft guardian level')
    raw=json.dumps(build(archive,catalog,jar),sort_keys=True,separators=(',',':')).encode()+b'\n'
    need(sha(raw)==PIN,'wrong independent solo scope')
    roots={norm(r['species']):r for r in json.loads(catalog.read_bytes())['registry']}
    idx=native_index(jar)
    with ZipFile(jar) as z:
        bundled=z.read('data/cobblemon/showdown.zip');need(sha(bundled)==SHOWDOWN,'wrong engine')
        def mon(name,level,moves):
            r=roots[norm(name)];d=json.loads(z.read(idx[norm(name)]))
            legal=[m for m in moves if learned(d,m,level)]
            need(legal and 'Zapdos' in r['realms'],'illegal same-realm natural root/move')
            return dict(species=name,root=r['id'],role=r['class'],level=level,moves=legal,ability=d['abilities'][0])
        extra={'Psyduck':('scratch','watergun'),'Aron':('tackle','metalclaw'),'Lotad':('astonish','absorb'),
               'Mareep':('tackle',),'Budew':('absorb','megadrain'),'Duskull':('astonish',)}
        names=list(dict.fromkeys(s for pair in (*PAIRS['Zapdos'],*EXTRA['Zapdos']) for s in pair))+list(extra)
        players=[mon(s,l,(MOVES|EXTRA_MOVES|extra)[s]) for l in (3,5) for s in names]
        need({p['role'] for p in players}=={'Guardian','Warrior','Rogue','Hunter','Mage','Priest'},'all six roles required')
        guardian=mon('Poliwag',guardian_level,('watergun',))
    with TemporaryDirectory() as d:
        p=Path(d)
        with ZipFile(BytesIO(bundled)) as z:
            for f in z.infolist():
                target=(p/f.filename).resolve();need(p.resolve() in target.parents or target==p.resolve(),'unsafe bundled path')
            z.extractall(p)
        inp=p/'input.json';inp.write_text(json.dumps(dict(players=players,guardian=guardian,seeds=seeds)))
        result=json.loads(subprocess.check_output([node,str(Path(__file__).with_suffix('.cjs')),str(p),str(inp)],text=True,timeout=120))
    result.update(schema='origins/reedglass-canonical-solo-engine-study/1',mapSha256=MAP,manifestSha256=PIN,
                  catalogSha256=CATALOG,cobblemonSha256=JAR,bundledShowdownSha256=SHOWDOWN,guardian=guardian,authorization=False,
                  actualNativeClient=False,actualNativeServer=False,progression=False,guardianLevelDraft=guardian_level!=5,canonicalProposalLevel=5,uniqueRoots=len(names),sixRoles=True)
    with out.open('x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('archive','catalog','jar','out'):p.add_argument('--'+k,required=True,type=Path)
    p.add_argument('--node',default='node');p.add_argument('--seeds',type=int,default=32)
    p.add_argument('--guardian-level',type=int,default=5)
    a=p.parse_args();run(a.archive,a.catalog,a.jar,a.node,a.seeds,a.out,a.guardian_level)
