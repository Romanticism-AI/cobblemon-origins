"""Explicit hypothetical class-neutral stock actions on two genuinely blocked roots."""
from argparse import ArgumentParser
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import subprocess,sys
from verify_reedglass_optional_pair import ROOT,MAP,CATALOG,JAR,sha,need
from simulate_guardian_multi import SHOWDOWN,learned,norm
from guardian_loadouts import compile_loadouts
from rooted_guardians import native_index
from audit_root_native_scenario_access import audit
SCOPE='c070697f70e0793bd11e4913ca43dcd6d65ec42a35f7ca583324a7af5c7e91be'
def run(archive,catalog,jar,node,seeds,out,limited=False):
    need(32<=seeds<=64,'32–64 fixed seeds')
    need(sha(archive.read_bytes())==MAP,'exact independent full-map scope only')
    need(sha(Path(__file__).with_name('guardian_multi_arenas-full-v3-physical-starters.json').read_bytes())==SCOPE,'wrong existing arena review')
    access=audit(catalog,jar,node)
    need(access['summary']['10']['noEngineDamageMovesRoots']==['F003:Magikarp','F007:Abra'],'changed true no-damage root allowlist')
    roots={norm(r['species']):r for r in json.loads(catalog.read_bytes())['registry']}
    profiles={r['dungeon']:r for r in compile_loadouts(catalog,jar,ROOT/'encounters/milestones.json')['rows']}
    idx=native_index(jar)
    with ZipFile(jar) as z:
        nested=z.read('data/cobblemon/showdown.zip');need(sha(nested)==SHOWDOWN,'wrong native engine')
        def mon(name,level,moves,realm,scenario=None,charges=None):
            d=json.loads(z.read(idx[norm(name)]));r=roots[norm(name)]
            legal=[m for m in moves if learned(d,m,level)]
            need(legal and realm in r['realms'],'illegal natural same-realm root')
            if scenario:
                need(r['id'] in ('F003','F007') and not learned(d,scenario,level),'scenario attack not a naturally learned move')
                legal.append(scenario)
            return dict(species=name,root=r['id'],role=r['class'],level=level,moves=legal,ability=d['abilities'][0],scenarioAffordance=scenario,scenarioPp=charges)
        def boss(site,realm):
            p=profiles[site];name=p['species'].split(':')[-1];return mon(name,p['nativeLevel'],[m['id'] for m in p['moveOrder']],realm)
        cases=[]
        def add(site,realm,support,basic,sig,sbasic,root,base,partner,pmoves,scenario,charges=None):
            guard=boss(site,realm);other=boss(support,realm);lvl=guard['level']
            cases.append(dict(label=f'{site}:{root}:{partner}:{scenario or "natural"}:{charges or "full"}',site=site,
                root=mon(root,lvl,base,realm,scenario,charges),partner=mon(partner,lvl,pmoves,realm),guardian=guard,support=other,
                basic=basic,signature=sig,supportBasic=sbasic))
        for partner,moves in [('Oshawott',('tackle',)),('Psyduck',('scratch','watergun')),('Piplup',('pound',)),('Togepi',('pound',)),
                              ('Sneasel',('scratch',)),('Snorunt',('powdersnow','astonish'))]:
            variants=(('confusion',1),('confusion',2),('confusion',3),('swift',1),('tackle',5)) if limited else tuple((s,None) for s in (None,'tackle','swift','confusion'))
            for scenario,charges in variants:
                add('moraine','Articuno','moraine','tackle','powdersnow','tackle','Abra',('teleport',),partner,moves,scenario,charges)
        for site,realm,support,basic,sig,sbasic,partner,moves in [
            ('moraine','Articuno','moraine','tackle','powdersnow','tackle','Psyduck',('scratch','watergun')),
            ('fulgar','Zapdos','reedglass','tackle','thundershock','watergun','Bulbasaur',('tackle','vinewhip')),
            ('cinderline','Moltres','cinderline','tackle','ember','tackle','Petilil',('absorb',))]:
            variants=(('tackle',3),('tackle',5)) if limited else ((None,None),('tackle',None))
            for scenario,charges in variants:
                add(site,realm,support,basic,sig,sbasic,'Magikarp',('splash',),partner,moves,scenario,charges)
    with TemporaryDirectory() as d:
        p=Path(d)
        with ZipFile(BytesIO(nested)) as z:
            for f in z.infolist():
                target=(p/f.filename).resolve();need(p.resolve() in target.parents or target==p.resolve(),'unsafe archive')
            z.extractall(p)
        inp=p/'input.json';inp.write_text(json.dumps(dict(cases=cases,seeds=seeds)))
        result=json.loads(subprocess.check_output([node,str(Path(__file__).with_suffix('.cjs')),str(p),str(inp)],text=True,timeout=180))
    result.update(schema='origins/blocked-root-hypothetical-stock-scenario-multi/1',mapSha256=MAP,existingSeparateArenaScopeSha256=SCOPE,
                  catalogSha256=CATALOG,cobblemonSha256=JAR,bundledShowdownSha256=SHOWDOWN,authorization=False,
                  actualNativeClient=False,actualNativeServer=False,actualNativeCloneInvoked=False,actualClassEffect=False,
                  stockTemporaryMoveProposal=True,limitedCurrentPp=limited,actualProgression=False)
    with out.open('x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('archive','catalog','jar','out'):p.add_argument('--'+k,required=True,type=Path)
    p.add_argument('--node',default='node');p.add_argument('--seeds',type=int,default=32)
    p.add_argument('--limited',action='store_true');a=p.parse_args();run(a.archive,a.catalog,a.jar,a.node,a.seeds,a.out,a.limited)
