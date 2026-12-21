"""Natural stock boss alternatives only, no custom stats/forced root change."""
from argparse import ArgumentParser
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import subprocess
from verify_reedglass_optional_pair import MAP,CATALOG,JAR,sha,need
from build_reedglass_solo_scope import build
from simulate_reedglass_canonical_solo import PIN
from simulate_guardian_multi import SHOWDOWN,PAIRS,MOVES,norm,learned
from study_guardian_multi_balance import EXTRA,EXTRA_MOVES
from rooted_guardians import native_index

VARIANTS=(
 ('canonical-proposed-watergun','Poliwag',5,('watergun',),None),
 ('same-species-bubble-draft','Poliwag',3,('bubble',),None),
 ('same-species-bubble-level5-draft','Poliwag',5,('bubble',),None),
 ('same-species-pound-draft','Poliwag',6,('pound',),None),
 ('same-species-pound-bubble-fallback-draft','Poliwag',6,('pound','bubble'),'pound'),
 ('psyduck-scratch-fallback-level3-draft','Psyduck',3,('scratch','watergun'),'scratch'),
 ('psyduck-scratch-fallback-level4-draft','Psyduck',4,('scratch','watergun'),'scratch'),
 ('lotad-astonish-fallback-level3-draft','Lotad',3,('astonish','absorb'),'astonish'),
 ('lotad-astonish-fallback-level5-draft','Lotad',5,('astonish','absorb'),'astonish'),
 ('croagunk-poison-fallback-level3-draft','Croagunk',3,('poisonsting','mudslap'),'poisonsting'),
 ('shroomish-tackle-fallback-level3-draft','Shroomish',3,('tackle','absorb'),'tackle'),
 ('same-species-pound-watergun-fallback-draft','Poliwag',6,('pound','watergun'),'pound'),
 ('lotad-astonish-fallback-level4-draft','Lotad',4,('astonish','absorb'),'astonish'),
 ('lotad-neutral-ghost-level3-draft','Lotad',3,('astonish','absorb'),'astonish'),
 ('lotad-neutral-ghost-level4-draft','Lotad',4,('astonish','absorb'),'astonish'),
 ('lotad-absorb-primary-level3-draft','Lotad',3,('astonish','absorb'),'absorb'),
 ('lotad-absorb-primary-level4-draft','Lotad',4,('astonish','absorb'),'absorb'),
 ('shroomish-poisonheal-level3-draft','Shroomish',3,('tackle','absorb'),'tackle'),
 ('lotad-avoid-super-effective-level3-draft','Lotad',3,('astonish','absorb'),'astonish'),
 ('lotad-avoid-super-effective-level4-draft','Lotad',4,('astonish','absorb'),'astonish'),
)
def run(archive,catalog,jar,node,seeds,out,seed_start=1,variants=None,stress=False):
    need(32<=seeds<=64 and 1<=seed_start<=10000,'32–64 bounded fixed seeds')
    raw=json.dumps(build(archive,catalog,jar),sort_keys=True,separators=(',',':')).encode()+b'\n'
    need(sha(raw)==PIN,'wrong explicit canonical solo scope')
    roots={norm(r['species']):r for r in json.loads(catalog.read_bytes())['registry']};idx=native_index(jar)
    with ZipFile(jar) as z:
        bundled=z.read('data/cobblemon/showdown.zip');need(sha(bundled)==SHOWDOWN,'wrong exact engine')
        def mon(name,level,moves,exact=False):
            r=roots[norm(name)];d=json.loads(z.read(idx[norm(name)]))
            legal=[m for m in moves if learned(d,m,level)]
            need(legal and 'Zapdos' in r['realms'] and 1<=level<=10,'invalid same-realm natural root')
            need(not exact or len(legal)==len(moves),'draft boss move not naturally learned')
            return dict(species=name,root=r['id'],role=r['class'],level=level,moves=legal,ability=d['abilities'][0])
        extra={'Psyduck':('scratch','watergun'),'Aron':('tackle','metalclaw'),'Lotad':('astonish','absorb'),
               'Mareep':('tackle',),'Budew':('absorb','megadrain'),'Duskull':('astonish',)}
        if stress:
            extra.update({'Rattata':('tackle','quickattack'),'Pidgey':('tackle',),'Dreepy':('astonish','infestation','quickattack','bite'),
                          'Beldum':('tackle',),'Magikarp':('splash',),'Igglybuff':('pound',),'Pichu':('thundershock',)})
        names=list(dict.fromkeys(s for pair in (*PAIRS['Zapdos'],*EXTRA['Zapdos']) for s in pair))+list(extra)
        players=[mon(s,l,(MOVES|EXTRA_MOVES|extra)[s]) for l in (3,5) for s in names]
        need({p['role'] for p in players}=={'Guardian','Warrior','Rogue','Hunter','Mage','Priest'},'all six roles required')
        guardians=[dict(mon(n,l,m,True),variant=v,primary=primary) for v,n,l,m,primary in VARIANTS]
        for g in guardians:
            if g['variant'].startswith(('lotad-neutral-ghost-','lotad-avoid-super-effective-')):
                g['primaryAgainstGhost']='absorb'
            if g['variant'].startswith('lotad-avoid-super-effective-'):
                g['avoidSuperEffective']=True
            if g['variant']=='shroomish-poisonheal-level3-draft':
                need('poisonheal' in json.loads(z.read(idx['shroomish']))['abilities'],'invalid stock ability')
                g['ability']='poisonheal'
        if variants:
            need(set(variants)<={g['variant'] for g in guardians},'unknown explicit candidate filter')
            guardians=[g for g in guardians if g['variant'] in variants]
    with TemporaryDirectory() as d:
        p=Path(d)
        with ZipFile(BytesIO(bundled)) as z:
            for f in z.infolist():
                target=(p/f.filename).resolve();need(p.resolve() in target.parents or target==p.resolve(),'unsafe archive')
            z.extractall(p)
        inp=p/'input.json';inp.write_text(json.dumps(dict(players=players,guardians=guardians,seeds=seeds,seedStart=seed_start)))
        result=json.loads(subprocess.check_output([node,str(Path(__file__).with_name('simulate_reedglass_canonical_solo.cjs')),str(p),str(inp)],text=True,timeout=300))
    result.update(schema='origins/reedglass-canonical-solo-stock-counterplay-study/1',mapSha256=MAP,
                  originalScopeSha256=PIN,catalogSha256=CATALOG,cobblemonSha256=JAR,bundledShowdownSha256=SHOWDOWN,
                  uniqueRoots=len(names),sixRoles=True,authorization=False,actualNativeClient=False,actualNativeServer=False,
                  canonicalSoloProposalUnchanged=True,stockStatsOnly=True,playerRootsUnchanged=True)
    with out.open('x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('archive','catalog','jar','out'):p.add_argument('--'+k,required=True,type=Path)
    p.add_argument('--node',default='node');p.add_argument('--seeds',type=int,default=32)
    p.add_argument("--seed-start",type=int,default=1);p.add_argument("--variant",action="append");p.add_argument('--stress',action='store_true')
    a=p.parse_args();run(a.archive,a.catalog,a.jar,a.node,a.seeds,a.out,a.seed_start,a.variant,a.stress)
