"""Broad selected-theme solo stock feasibility, no actual native play."""
from argparse import ArgumentParser
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,subprocess
from study_stage33_reedglass_pair_balance import CATALOG,JAR,SHOWDOWN,native_index,norm,sha,need
from check_stage33_guardian_witnesses import GEOMETRY,records,payload,chunk_key,decode,AIR
def study(geometry,catalog,jar,out,node,seeds,seed_start,softer=False,deep=False,alternate=False):
    need(sha(geometry.read_bytes())==GEOMETRY,'wrong exact geometry')
    need(sha(catalog.read_bytes())==CATALOG and sha(jar.read_bytes())==JAR and 4<=seeds<=16 and 1<=seed_start<=10000,'wrong exact native source/seeds')
    registry=json.loads(catalog.read_bytes())['registry'];idx=native_index(jar)
    selection=json.loads(Path(__file__).with_name('stage33-nine-guardian-development-selection.json').read_bytes())
    sites=[r for r in selection['sites'] if r['minimumOriginalPlayers']==1]
    with ZipFile(jar) as z:
        engine=z.read('data/cobblemon/showdown.zip');need(sha(engine)==SHOWDOWN,'wrong bundled engine')
        names={r['species'] for r in registry};names.update(('Swinub','Poliwag','Numel','Snorunt','Magnemite','Rhyhorn','Shinx','Electrike'))
        data={n:json.loads(z.read(idx[norm(n)])) for n in names}
    def learned(name,level):
        return list(dict.fromkeys(m.split(':')[1] for m in data[name]['moves'] if m.split(':')[0].isdigit() and int(m.split(':')[0])<=level))
    with TemporaryDirectory() as d:
        p=Path(d)
        with ZipFile(BytesIO(engine)) as z:
            for f in z.infolist():
                x=(p/f.filename).resolve();need(p.resolve() in x.parents or x==p.resolve(),'unsafe exact engine')
            z.extractall(p)
        # Derive the actual released stock move metadata from its own Dex,
        # not a guessed external power table, no battle/client started.
        all_moves=sorted({m for r in registry for m in learned(r['species'],10)})
        move_input=p/'move-names.json';move_input.write_text(json.dumps(all_moves))
        js=p/'describe.cjs';js.write_text("""const fs=require('fs'),{Battle}=require(process.argv[2]+'/sim');const b=new Battle({format:{mod:'cobblemon',gameType:'multi',gen:9,ruleset:['Obtainable','+Past','+Unobtainable']},seed:[1,2,3,4],send:()=>{}});const out={};for(const n of JSON.parse(fs.readFileSync(process.argv[3],'utf8'))){const m=b.dex.moves.get(n);out[n]={exists:m.exists,power:m.basePower,type:m.type,category:m.category,damage:m.damage||0,target:m.target,dynamic:typeof m.basePowerCallback==='function'};}console.log(JSON.stringify(out));""")
        meta=json.loads(subprocess.check_output([node,str(js),str(p),str(move_input)],text=True,timeout=30))
        def sample_root(root,level):
            name=root['species'];d0=data[name];natural=learned(name,level)
            need(natural and all(meta[m]['exists'] for m in natural),'invalid released natural move '+name)
            types={x.lower() for x in root['types']}
            def rank(m):
                x=meta[m];damage=x['damage'];power=x['power']
                if x['category']=='Status':return -1
                if m=='magnitude':return -2 # no unreviewed ally collateral
                if isinstance(damage,int) and damage>0:power=max(power,damage*2)
                if damage=='level':power=max(power,level*2)
                if x['dynamic'] and power==0:power=30
                return power*(1.5 if x['type'].lower() in types else 1)
            selected=sorted(natural,key=lambda m:(rank(m),natural.index(m)),reverse=True)[:4]
            return dict(species=name,level=level,ability=d0['abilities'][0],moves=selected,availableNaturalMoves=natural,root=root['id'],role=root['class'])
        def wild(spec):
            name,level,ability,moves=spec;d0=data[name]
            need(ability in d0['abilities'] and not ability.startswith('h:') and all(m in learned(name,level) for m in moves),'illegal natural profile '+name)
            return dict(species=name,level=level,ability=ability,moves=moves)
        cfg={
          'moraine':('Articuno','Swinub',5,'oblivious',['tackle','powdersnow','odorsleuth'],'tackle','powdersnow','odorsleuth'),
          'reedglass':('Zapdos','Poliwag',3,'damp',['bubble','watersport'],'bubble','bubble','watersport'),
          'cinderline':('Moltres','Numel',5,'oblivious',['tackle','ember','growl'],'tackle','ember','growl'),
          'iceglass':('Articuno','Snorunt',6,'innerfocus',['astonish','powdersnow','leer'],'astonish','powdersnow','leer'),
          'fulgar':('Zapdos','Magnemite',7,'magnetpull',['tackle','thundershock'],'tackle','thundershock',None),
          'blackglass':('Moltres','Rhyhorn',6,'lightningrod',['tackle','smackdown','tailwhip'],'tackle','smackdown','tailwhip')}
        results=[]
        for r in sites:
            site=r['site'];floor=r['minimumPlayerLevel'];realm,name,native,ability,moves,basic,signature,opening=cfg[site]
            if softer and site not in ('cinderline','iceglass','fulgar','blackglass'):continue
            if deep and site not in ('cinderline','fulgar','blackglass'):continue
            if alternate and site!='fulgar':continue
            players=[sample_root(x,floor) for x in registry if realm in x['realms']]
            guards=[]
            for lv in ([2] if deep else ([1] if site=='cinderline' else [3,4]) if softer else sorted({native,floor,max(2,floor-1)})):
                natural=[m for m in moves if m in learned(name,lv)]
                need(natural and basic in natural,'invalid native solo move')
                g=wild((name,lv,ability,natural))
                g.update(typedCadence=True,basic=basic,signature=signature if signature in natural else basic,opening=opening if opening in natural else None,openingTurn=1,rhythm=4,pressureRhythm=3,variant='selected-theme-solo-level'+str(lv));guards.append(g)
            if alternate:
                guards=[]
                for name,ability,moves,opening in [('Shinx','rivalry',['tackle','thundershock','leer'],'leer'),('Electrike','static',['tackle','spark','leer'],'leer')]:
                    for lv in (3,4,5):
                        natural=[m for m in moves if m in learned(name,lv)]
                        if len(natural)<2 or moves[1] not in natural:continue
                        g=wild((name,lv,ability,natural));g.update(typedCadence=True,basic='tackle',signature=moves[1],opening=opening if opening in natural else None,openingTurn=1,rhythm=4,pressureRhythm=3,variant='alternate-field-sentinel-'+name+str(lv));guards.append(g)
            inp=p/'input.json';inp.write_text(json.dumps(dict(players=players,guardians=guards,seeds=seeds,seedStart=seed_start,preferNeutralTies=deep or alternate)))
            result=json.loads(subprocess.check_output([node,str(Path(__file__).with_name('study_stage33_solo_broad.cjs')),str(p),str(inp)],text=True,timeout=180))
            result.update(site=site,realm=realm,minimumPlayerLevel=floor);results.append(result)
    output=dict(schema='origins/stage33-six-broad-stock-solo-selection/1',geometrySha256=GEOMETRY,catalogSha256=CATALOG,cobblemonSha256=JAR,showdownSha256=SHOWDOWN,seedStart=seed_start,seeds=seeds,sites=results,actualNativeBattle=False,actualNativeClient=False,approval=False,activation=False)
    with out.open('x') as f:json.dump(output,f,sort_keys=True,indent=2);f.write('\n')
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('geometry','catalog','jar','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--node',default='node');p.add_argument('--seeds',type=int,default=4);p.add_argument('--seed-start',type=int,default=2301)
    p.add_argument('--softer',action='store_true');p.add_argument('--deep',action='store_true');p.add_argument('--alternate',action='store_true')
    a=p.parse_args();study(a.geometry,a.catalog,a.jar,a.out,a.node,a.seeds,a.seed_start,a.softer,a.deep,a.alternate)
