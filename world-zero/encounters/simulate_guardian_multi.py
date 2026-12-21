"""Exact bundled Showdown offline 2+2 engine/illustrative balance study; no Minecraft."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from guardian_loadouts import compile_loadouts
from rooted_guardians import native_index

JAR='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
SHOWDOWN='19fd277e25b32f23d58c00341e8608c77929ba989a273fb82f9815b2153036d1'
CATALOG='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
SITES={
 'moraine':('Articuno','moraine','tackle','powdersnow',None,0,3),
 'iceglass':('Articuno','moraine','astonish','powdersnow','leer',2,3),
 'whiteout':('Articuno','iceglass','scratch','scratch','leer',1,1),
 'fulgar':('Zapdos','reedglass','tackle','thundershock',None,0,2),
 'thunderhead':('Zapdos','fulgar','tackle','thundershock','leer',1,2),
 'cinderline':('Moltres','cinderline','tackle','ember','growl',2,2),
 'blackglass':('Moltres','cinderline','tackle','smackdown','tailwhip',1,2),
 'ashencrown':('Moltres','cinderline','tackle','ember','growl',2,2),
}
SUPPORT_BASIC={'moraine':'tackle','iceglass':'astonish','fulgar':'tackle','reedglass':'watergun','cinderline':'tackle'}
PAIRS={
 'Articuno':(('Piplup','Swinub'),('Psyduck','Oshawott')),
 'Zapdos':(('Shinx','Bulbasaur'),('Machop','Bulbasaur')),
 'Moltres':(('Charmander','Numel'),('Psyduck','Gible')),
}
MOVES={
 'Piplup':('pound','watergun'),'Swinub':('tackle','powdersnow'),
 'Psyduck':('scratch','watergun'),'Oshawott':('tackle','watergun'),
 'Shinx':('tackle','thundershock'),'Bulbasaur':('tackle','vinewhip'),'Machop':('lowkick',),
 'Charmander':('scratch','ember'),'Numel':('tackle','ember'),'Gible':('tackle','sandtomb'),
}
def sha(b):return sha256(b).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def norm(s):return re.sub(r'[^a-z0-9]','',s.lower())
def learned(species,move,level):
    return any(m.split(':')[-1]==move and m.split(':')[0].isdigit() and int(m.split(':')[0])<=level for m in species['moves'])
def run(catalog,jar,node,seeds,out):
    need(sha(catalog.read_bytes())==CATALOG and sha(jar.read_bytes())==JAR,'wrong exact source')
    need(1<=seeds<=64,'bounded explicit deterministic seed count')
    registry=json.loads(catalog.read_bytes())['registry'];roots={norm(x['species']):x for x in registry}
    report=compile_loadouts(catalog,jar,Path(__file__).with_name('milestones.json'))
    profiles={r['dungeon']:r for r in report['rows']};index=native_index(jar)
    with ZipFile(jar) as src:
        nested=src.read('data/cobblemon/showdown.zip');need(sha(nested)==SHOWDOWN,'wrong bundled engine')
        def species(name):return json.loads(src.read(index[norm(name)]))
        def sample(name,level,allowed):
            d=species(name);moves=[m for m in allowed if learned(d,m,level)]
            need(moves,'no native legal root move '+name)
            return dict(species=name,level=level,moves=moves,ability=d['abilities'][0])
        cases=[]
        def boss(site):
            p=profiles[site];name=p['species'].split(':')[-1]
            return sample(name,p['nativeLevel'],tuple(m['id'] for m in p['moveOrder']))
        for site,(realm,support,basic,signature,opening,opening_turn,rhythm) in SITES.items():
            g=boss(site);s=boss(support);level=g['level']
            sides=[]
            for pair in PAIRS[realm]:
                vals=[]
                for name in pair:
                    need(realm in roots[norm(name)]['realms'],'sample root not in that realm')
                    vals.append(sample(name,level,MOVES[name]))
                sides.append(vals)
            cases.append(dict(site=site,realm=realm,guardian=g,support=s,pairs=sides,basic=basic,signature=signature,
                              opening=opening,openingTurn=opening_turn,rhythm=rhythm,supportBasic=SUPPORT_BASIC[support]))
        alpha_heals=[]
        for root in registry:
            d=species(root['species'])
            for move in ('healpulse','floralhealing','lifedew'):
                if learned(d,move,10):
                    alpha_heals.append(dict(root=root['id'],species=root['species'],move=move))
        need(alpha_heals==[dict(root='F029',species='Togepi',move='lifedew')],'changed alpha learned ally-heal evidence')
        heal=dict(first=sample('Piplup',8,['watergun']),second=sample('Togepi',8,['lifedew']),
                  guardian=boss('iceglass'),support=boss('moraine'))
    with TemporaryDirectory() as d:
        p=Path(d)
        with ZipFile(BytesIO(nested)) as z:
            for f in z.infolist():
                target=(p/f.filename).resolve()
                need(p.resolve() in target.parents or target==p.resolve(),'unsafe engine archive path')
            z.extractall(p)
        inp=p/'input.json';inp.write_text(json.dumps(dict(cases=cases,heal=heal,seeds=seeds),separators=(',',':')))
        raw=subprocess.check_output([node,str(Path(__file__).with_name('simulate_guardian_multi.cjs')),str(p),str(inp)],text=True,timeout=150)
        result=json.loads(raw)
    result.update(schema='origins/bundled-showdown-symmetric-engine-study/1',catalogSha256=CATALOG,
                  cobblemonSha256=JAR,showdownSha256=SHOWDOWN,eligibleNaturalAllyHealsAtNative10=alpha_heals,
                  actualMinecraftClient=False,actualNativeCobblemonServer=False,authorization=False,
                  syntheticBalanceOnly=True)
    with out.open('x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
    print(result['schema'],len(result['sites']),seeds,'seeds per synthetic pair; all native engine outcomes checked')

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('catalog','jar','out'):p.add_argument('--'+k,required=True,type=Path)
    p.add_argument('--node',default='node');p.add_argument('--seeds',type=int,default=16)
    a=p.parse_args();run(a.catalog,a.jar,a.node,a.seeds,a.out)
