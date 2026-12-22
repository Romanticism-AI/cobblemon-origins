"""Broad minimum-earned-level later dungeon stock pair feasibility, not live balance approval."""
from argparse import ArgumentParser
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,subprocess
from study_stage33_reedglass_pair_balance import CATALOG,JAR,SHOWDOWN,native_index,norm,sha,need
from check_stage33_guardian_witnesses import GEOMETRY,records,payload,chunk_key,decode,AIR
PAIR_MANIFEST='cd2d52ad92b1693426a4cf3f20204461dd5ab0f7e0d75ae4cde488f96b7ab12d'
# (species, level, ability, natural moves), exact stock choices.
SITES={
 'iceglass':('Articuno',35,6,('Piplup','Pidgey','Geodude'),[
 ('historical',('Snorunt',8,'innerfocus',['powdersnow','astonish','leer']),('Swinub',5,'oblivious',['powdersnow','tackle']),'astonish','powdersnow','tackle','leer',2,3,2),
 ('revised',('Snorunt',6,'innerfocus',['astonish','powdersnow','leer']),('Swinub',4,'oblivious',['tackle']),'astonish','powdersnow','tackle','leer',1,3,3)]),
 'fulgar':('Zapdos',39,6,('Bulbasaur','Pidgey','Geodude'),[
 ('historical',('Magnemite',8,'magnetpull',['thundershock','tackle']),('Poliwag',5,'waterabsorb',['watergun']),'tackle','thundershock','watergun',None,0,2,2),
 ('revised',('Magnemite',7,'magnetpull',['tackle','thundershock']),('Poliwag',4,'waterabsorb',['watergun']),'tackle','thundershock','watergun',None,0,4,3)]),
 'blackglass':('Moltres',32,6,('Psyduck','Pidgey','Geodude'),[
 ('historical',('Rhyhorn',8,'lightningrod',['smackdown','tackle','tailwhip']),('Numel',5,'oblivious',['ember','tackle','growl']),'tackle','smackdown','tackle','tailwhip',1,2,2),
 ('revised',('Rhyhorn',6,'lightningrod',['tackle','smackdown','tailwhip']),('Numel',4,'oblivious',['tackle']),'tackle','smackdown','tackle','tailwhip',1,4,3)]),
 'whiteout':('Articuno',35,10,('Piplup','Pidgey','Geodude'),[
 ('historical',('Sneasel',10,'innerfocus',['scratch','leer']),('Snorunt',8,'innerfocus',['powdersnow','astonish','leer']),'scratch','scratch','astonish','leer',1,1,2),
 ('revised',('Sneasel',10,'innerfocus',['scratch','feintattack','leer']),('Snorunt',8,'innerfocus',['astonish']),'scratch','feintattack','astonish','leer',1,3,2)]),
 'thunderhead':('Zapdos',39,10,('Bulbasaur','Pidgey','Geodude'),[
 ('historical',('Luxray',10,'rivalry',['thundershock','tackle','leer']),('Magnemite',8,'magnetpull',['thundershock','tackle']),'tackle','thundershock','tackle','leer',1,2,2),
 ('revised',('Luxray',10,'rivalry',['tackle','thundershock','charge']),('Magnemite',8,'magnetpull',['tackle']),'tackle','thundershock','tackle','charge',1,3,2)]),
 'ashencrown':('Moltres',32,10,('Psyduck','Pidgey','Geodude'),[
 ('historical',('Camerupt',10,'magmaarmor',['ember','tackle','growl']),('Numel',5,'oblivious',['ember','tackle','growl']),'tackle','ember','tackle','growl',2,2,2),
 ('revised',('Camerupt',10,'solidrock',['ember','flameburst','growl']),('Numel',5,'oblivious',['tackle']),'ember','flameburst','tackle','growl',1,4,3)])
}
ACCESSIBLE={
 'fulgar':('accessible',('Magnemite',7,'magnetpull',['tackle','thundershock']),('Lotad',3,'raindish',['astonish']),'tackle','thundershock','astonish',None,0,4,3),
 'blackglass':('accessible',('Rhyhorn',6,'lightningrod',['tackle','smackdown','tailwhip']),('Numel',2,'oblivious',['tackle']),'tackle','smackdown','tackle','tailwhip',1,4,3),
 'whiteout':('accessible',('Sneasel',10,'innerfocus',['scratch','feintattack','leer']),('Snorunt',6,'innerfocus',['astonish']),'scratch','feintattack','astonish','leer',1,4,3),
 'thunderhead':('accessible',('Luxray',10,'rivalry',['tackle','thundershock','charge']),('Magnemite',6,'magnetpull',['tackle']),'tackle','thundershock','tackle','charge',1,4,3)}
def verify_geometry(geometry):
    need(sha(geometry.read_bytes())==GEOMETRY,'wrong exact Stage33 geometry')
    raw=Path(__file__).with_name('guardian_multi_arenas-full-v3-physical-commercial-stage33.json').read_bytes();need(sha(raw)==PAIR_MANIFEST,'wrong exact pair geometry manifest')
    rows={r['site']:r for r in json.loads(raw)['physicalRows']};out={}
    with ZipFile(geometry) as z:
        @lru_cache(None)
        def region(n):
            raw=z.read(n);return records(raw),sha(raw)
        @lru_cache(None)
        def cells(n,cx,cz):
            r=region(n)[0].get(chunk_key(cx,cz));need(r is not None,'missing native chunk')
            return decode(payload(r),cx,cz)
        for site in SITES:
            row=rows[site];seen=set()
            for x,y,q,name in row['witnesses']:
                n=f'region/r.{x//512}.{q//512}.mca'
                need((x,y,q) not in seen and region(n)[1]==row['stage33RegionSha256'][n] and cells(n,x//16,q//16).get((x%16,y,q%16),AIR)==name,'changed exact '+site+' witness')
                seen.add((x,y,q))
            out[site]=len(seen)
    return out
def study(geometry,catalog,jar,out,node,seeds,seed_start,site_filter,accessible=False):
    witnesses=verify_geometry(geometry)
    if accessible:
        for site in list(SITES):
            if site in ACCESSIBLE:SITES[site]=(*SITES[site][:4],[ACCESSIBLE[site]])
            else:del SITES[site]
    need(sha(catalog.read_bytes())==CATALOG and sha(jar.read_bytes())==JAR and 4<=seeds<=16 and 1<=seed_start<=10000,'wrong exact native source/seeds')
    registry=json.loads(catalog.read_bytes())['registry'];idx=native_index(jar)
    with ZipFile(jar) as z:
        engine=z.read('data/cobblemon/showdown.zip');need(sha(engine)==SHOWDOWN,'wrong bundled engine')
        names={r['species'] for r in registry}
        names.update(m[0] for _,_,_,_,variants in SITES.values() for x in variants for m in (x[1],x[2]))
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
        cases=[]
        for site,(realm,count,level,partners,variants) in SITES.items():
            if site_filter and site!=site_filter:continue
            roots={r['species']:r for r in registry if realm in r['realms']};need(len(roots)==count,'invalid root count')
            for variant,a,b,basic,sig,helper,opening,ot,rhythm,pressure in variants:
                for name in roots:
                    for partner in partners:
                        if name==partner:continue
                        for seat in (1,3):
                            cases.append(dict(site=site,label=f'{site}:{variant}:{name}:{partner}:{seat}',variant=variant,rootSeat=seat,root=sample_root(roots[name],level),
                                partner=sample_root(roots[partner],level),guardian=wild(a),support=wild(b),basic=basic,signature=sig,supportBasic=helper,
                                opening=opening,openingTurn=ot,rhythm=rhythm,pressureRhythm=pressure,offsetMode='typed',coordinated=False,fixedDamageSelection=True))
        inp=p/'input.json';inp.write_text(json.dumps(dict(cases=cases,seeds=seeds,seedStart=seed_start)))
        result=json.loads(subprocess.check_output([node,str(Path(__file__).with_name('study_fulgar_stock_counterplay.cjs')),str(p),str(inp)],text=True,timeout=300))
    result.update(schema='origins/stage33-l6-l10-stock-pair-admission-root-coverage/1',geometrySha256=GEOMETRY,geometryManifestSha256=PAIR_MANIFEST,
        rawWitnesses=witnesses,catalogSha256=CATALOG,cobblemonSha256=JAR,showdownSha256=SHOWDOWN,
        stockActualNaturalMoveMetadata=True,selectedUpToFourDamagePriorityMoves=True,actualNativeClient=False,actualNativeBattle=False,actualNativeServer=False,actualClassEffect=False,approval=False,activation=False)
    with out.open('x') as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('geometry','catalog','jar','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--node',default='node');p.add_argument('--seeds',type=int,default=4);p.add_argument('--seed-start',type=int,default=1301);p.add_argument('--site',choices=tuple(SITES))
    p.add_argument('--accessible',action='store_true')
    a=p.parse_args();study(a.geometry,a.catalog,a.jar,a.out,a.node,a.seeds,a.seed_start,a.site,a.accessible)
