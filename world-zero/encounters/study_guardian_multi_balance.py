"""Separate unapproved balancing proposals; exact bundled simulator, native natural moves."""
from argparse import ArgumentParser
from io import BytesIO
import copy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import subprocess
from simulate_guardian_multi import JAR, SHOWDOWN, CATALOG, SITES, SUPPORT_BASIC, PAIRS, MOVES, sha, need, norm, learned
from guardian_loadouts import compile_loadouts
from rooted_guardians import native_index

EXTRA={
 'Articuno':(('Sneasel','Snorunt'),('Togepi','Piplup')),
 'Zapdos':(('Rowlet','Riolu'),('Oddish','Magnemite')),
 'Moltres':(('Larvitar','Petilil'),('Axew','Growlithe')),
}
EXTRA_MOVES={
 'Sneasel':('scratch',),'Snorunt':('powdersnow','headbutt','astonish'),
 'Togepi':('pound','lifedew'),'Rowlet':('tackle','leafage','peck'),
 'Riolu':('quickattack','metalclaw'),'Oddish':('absorb','acid'),
 'Magnemite':('tackle','thundershock'),'Larvitar':('tackle','rockthrow','payback','bite'),
 'Petilil':('absorb','megadrain'),'Axew':('scratch','bite','assurance'),'Growlithe':('ember','bite'),
}
DRAFT_SUPPORT={
 'moraine':('Swinub',5,'powdersnow','tackle'),
 'iceglass':('Swinub',8,'powdersnow','tackle'),
 'whiteout':('Snorunt',10,'powdersnow','headbutt'),
 'fulgar':('Poliwag',8,'watergun','watergun'),
 'thunderhead':('Magnemite',10,'thundershock','tackle'),
 'cinderline':('Petilil',5,'absorb','absorb'),
 'blackglass':('Petilil',8,'absorb','absorb'),
 'ashencrown':('Petilil',10,'megadrain','absorb'),
}
def run(catalog,jar,node,seeds,out,seed_start=1,selection=None):
    need(sha(catalog.read_bytes())==CATALOG and sha(jar.read_bytes())==JAR,'wrong exact source')
    need(32<=seeds<=64 and 1<=seed_start<=10000,'require 32–64 bounded fixed seeds')
    roots={norm(r['species']):r for r in json.loads(catalog.read_bytes())['registry']}
    report=compile_loadouts(catalog,jar,Path(__file__).with_name('milestones.json'))
    profiles={r['dungeon']:r for r in report['rows']};index=native_index(jar)
    with ZipFile(jar) as src:
        nested=src.read('data/cobblemon/showdown.zip');need(sha(nested)==SHOWDOWN,'wrong exact engine')
        def data(name):return json.loads(src.read(index[norm(name)]))
        def sample(name,level,moves,ability=None):
            d=data(name);legal=[m for m in moves if learned(d,m,level)]
            need(1<=level<=10 and legal,'natural native move missing '+name)
            ability=ability or d['abilities'][0]
            need(ability in d['abilities'] and not ability.startswith('h:'),'illegal ability '+name)
            return dict(species=name,level=level,moves=legal,ability=ability)
        def boss(key):
            p=profiles[key];return sample(p['species'].split(':')[-1],p['nativeLevel'],tuple(m['id'] for m in p['moveOrder']))
        cases=[]
        for site,(realm,support,basic,sig,opening,opening_turn,rhythm) in SITES.items():
            g=boss(site);s=boss(support);level=g['level'];pairs=[]
            for row in (*PAIRS[realm],*EXTRA[realm]):
                pair=[]
                for name in row:
                    root=roots[norm(name)];need(realm in root['realms'],'foreign root')
                    mon=sample(name,level,(MOVES|EXTRA_MOVES)[name]);pair.append(mon)
                pairs.append(pair)
            baseline=dict(site=site,realm=realm,variant='canonical-proposal',guardian=g,support=s,pairs=pairs,
                          basic=basic,signature=sig,opening=opening,openingTurn=opening_turn,rhythm=rhythm,supportBasic=SUPPORT_BASIC[support])
            cases.append(baseline)
            draft=copy.deepcopy(baseline);draft['variant']='draft-a-not-approved'
            name,sl,m1,m2=DRAFT_SUPPORT[site]
            need(realm in roots[norm(name)]['realms'],'foreign draft support')
            draft['support']=sample(name,sl,(m1,m2) if m1!=m2 else (m1,));draft['supportBasic']=m1;draft['supportSignature']=m2
            # Legal native stat envelope; no custom HP mutation or actual provisioning.
            draft['guardian']['ivs']={k:31 for k in ('hp','atk','def','spa','spd','spe')}
            draft['guardian']['evs']={"hp":128,"atk":0,"def":96,"spa":0,"spd":128,"spe":0}
            draft['support']['ivs']={k:20 for k in ('hp','atk','def','spa','spd','spe')}
            draft['support']['evs']={"hp":64,"atk":0,"def":32,"spa":0,"spd":32,"spe":0}
            if site=='moraine':draft['rhythm']=2
            if site=='iceglass':draft['rhythm']=2
            if site=='whiteout':
                draft['guardian']['moves']=['scratch','leer','taunt'];need(all(learned(data('sneasel'),m,level) for m in draft['guardian']['moves']),'illegal draft move')
                # Keep its actual normal-pressure signature (no unusable taunt targeting).
            if site=='blackglass':draft['rhythm']=3 # don't further punish the fire-root pair.
            if site=='ashencrown':
                draft['guardian']['ability']='solidrock';need('solidrock' in data('camerupt')['abilities'],'illegal draft ability')
            if site=='thunderhead':
                # Baseline already punishes some physical roots; don't amplify attack or signature frequency.
                draft['guardian']['ivs']={k:15 for k in ('hp','atk','def','spa','spd','spe')}
                draft['guardian']['evs']={"hp":64,"atk":0,"def":0,"spa":0,"spd":0,"spe":0}
                draft['support']['ivs']={k:15 for k in ('hp','atk','def','spa','spd','spe')}
                draft['support']['evs']={k:0 for k in ('hp','atk','def','spa','spd','spe')}
            cases.append(draft)
            mild=copy.deepcopy(baseline);mild['variant']='draft-b-not-approved'
            mild['guardian']['ivs']={"hp":24,"atk":15,"def":23,"spa":15,"spd":23,"spe":15}
            mild['guardian']['evs']={"hp":64,"atk":0,"def":32,"spa":0,"spd":64,"spe":0}
            mild['support']['ivs']={"hp":20,"atk":15,"def":15,"spa":15,"spd":15,"spe":15}
            mild['support']['evs']={"hp":32,"atk":0,"def":0,"spa":0,"spd":0,"spe":0}
            if site in ('moraine','iceglass'):
                mild['rhythm']=2 if site=='iceglass' else 3
                mild['support']['moves']=list(dict.fromkeys(('tackle','powdersnow')))
                mild['supportSignature']='powdersnow'
            if site=='whiteout':
                mild['supportSignature']='powdersnow'
                mild['guardian']['ivs']={"hp":20,"atk":15,"def":15,"spa":15,"spd":15,"spe":15}
                mild['guardian']['evs']={k:0 for k in ('hp','atk','def','spa','spd','spe')}
            if site=='fulgar':mild['support']=sample('Poliwag',6,('watergun',))
            if site=='thunderhead':
                mild['guardian']=copy.deepcopy(g)
                mild['support']=sample('Poliwag',8,('watergun','hypnosis'))
                mild['supportBasic']='watergun'
            if site in ('cinderline','blackglass','ashencrown'):
                mild['support']=sample('Petilil',5 if site=='cinderline' else 8,('absorb',))
                mild['supportBasic']='absorb'
            if site=='blackglass':
                mild['rhythm']=5
                mild['guardian']['evs']={"hp":96,"atk":0,"def":32,"spa":0,"spd":96,"spe":0}
            if site=='ashencrown':
                mild['guardian']['ability']='solidrock'
            cases.append(mild)
            balanced=copy.deepcopy(mild);balanced['variant']='draft-c-not-approved'
            if site=='moraine':
                balanced['guardian']=copy.deepcopy(g)
                balanced['supportSignature']='powdersnow'
            if site=='iceglass':
                balanced['support']=sample('Swinub',6,('tackle','powdersnow'))
                balanced['supportSignature']='powdersnow'
            if site=='whiteout':
                balanced['support']=copy.deepcopy(s)
                balanced['guardian']['ivs']={"hp":31,"atk":15,"def":23,"spa":15,"spd":23,"spe":15}
                balanced['guardian']['evs']={"hp":96,"atk":0,"def":32,"spa":0,"spd":32,"spe":0}
            if site=='fulgar':
                balanced['support']=sample('Poliwag',7,('watergun',))
            if site=='thunderhead':
                balanced['support']=sample('Magnemite',8,('tackle','thundershock'))
                balanced['supportBasic']='tackle'
                balanced['guardian']['ability']='rivalry'
                balanced['rhythm']=3
            if site=='cinderline':
                balanced['support']=sample('Axew',5,('scratch','bite'))
                balanced['supportBasic']='bite'
            if site=='blackglass':
                balanced['guardian']['evs']={"hp":128,"atk":0,"def":32,"spa":0,"spd":128,"spe":0}
                balanced['support']=sample('Petilil',7,('absorb',))
            if site=='ashencrown':
                balanced['support']=sample('Gible',8,('tackle','sandtomb'))
                balanced['supportBasic']='tackle';balanced['supportSignature']='sandtomb'
            cases.append(balanced)
            if site in ('fulgar','cinderline'):
                revised=copy.deepcopy(mild);revised['variant']='draft-d-not-approved'
                if site=='fulgar':
                    revised['support']=sample('Lotad',6,('absorb','astonish'))
                    revised['supportBasic']='absorb';revised['supportSignature']='absorb'
                else:
                    revised['support']=sample('Dwebble',5,('feintattack','furycutter'))
                    revised['supportBasic']='feintattack';revised['supportSignature']='feintattack'
                need(realm in roots[norm(revised['support']['species'])]['realms'],'foreign draft support')
                cases.append(revised)
    if selection is not None:
        selected=json.loads(selection.read_bytes())
        need(set(selected)==set(SITES) and all(v in ('canonical-proposal','draft-a-not-approved','draft-b-not-approved','draft-c-not-approved','draft-d-not-approved') for v in selected.values()),'invalid full study selection')
        cases=[p for p in cases if p['variant'] in ('canonical-proposal',selected[p['site']])]
    with TemporaryDirectory() as temp:
        p=Path(temp)
        with ZipFile(BytesIO(nested)) as z:
            for f in z.infolist():
                target=(p/f.filename).resolve();need(p.resolve() in target.parents or target==p.resolve(),'unsafe path')
            z.extractall(p)
        inp=p/'input.json';inp.write_text(json.dumps(dict(cases=cases,seeds=seeds,seedStart=seed_start,balanceStudy=True)))
        raw=subprocess.check_output([node,str(Path(__file__).with_name('simulate_guardian_multi.cjs')),str(p),str(inp)],text=True,timeout=360)
        result=json.loads(raw)
    for site in result['sites']:
        for choice in site['choices']:
            for member in choice['pair']:
                root=roots[norm(member['species'])]
                member['root']=root['id'];member['role']=root['class']
    result.update(schema='origins/guardian-multi-separate-balance-study/1',catalogSha256=CATALOG,cobblemonSha256=JAR,showdownSha256=SHOWDOWN,
                  candidateOnly=True,authorization=False,nativeServer=False,nativePlayer=False,seedDesign='fixed seeds; paired across each variant, not random population',
                  playerPolicy='simple base power x type x STAB, no class skills, items, healing logic or coordination')
    with out.open('x') as f:json.dump(result,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('catalog','jar','out'):p.add_argument('--'+k,required=True,type=Path)
    p.add_argument('--node',default='node');p.add_argument('--seeds',type=int,default=32)
    p.add_argument('--seed-start',type=int,default=1)
    p.add_argument('--selection',type=Path)
    a=p.parse_args();run(a.catalog,a.jar,a.node,a.seeds,a.out,a.seed_start,a.selection)
