"""Moraine and Cinderline stock admission-level breadth audit, OFF only."""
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
SITES={
 'moraine':('Articuno',35,('Piplup','Pidgey','Geodude'),[
     ('historical-l5-l5',('Swinub',5,'oblivious',['powdersnow','tackle']),('Swinub',5,'oblivious',['powdersnow','tackle']),'tackle','powdersnow','tackle',None,0,3,2),
     ('source-revised-l5-l3',('Swinub',5,'oblivious',['tackle','powdersnow','odorsleuth']),('Swinub',3,'oblivious',['tackle']),'tackle','powdersnow','tackle','odorsleuth',1,4,3),
     ('rime-watch-l5-l2',('Swinub',5,'oblivious',['tackle','powdersnow','odorsleuth']),('Snorunt',2,'innerfocus',['astonish']),'tackle','powdersnow','astonish','odorsleuth',1,4,3),
     ('rime-watch-l5-l3',('Swinub',5,'oblivious',['tackle','powdersnow','odorsleuth']),('Snorunt',3,'innerfocus',['astonish']),'tackle','powdersnow','astonish','odorsleuth',1,4,3)]),
 'cinderline':('Moltres',32,('Psyduck','Pidgey','Geodude'),[
     ('historical-l5-l5',('Numel',5,'oblivious',['ember','tackle','growl']),('Numel',5,'oblivious',['ember','tackle','growl']),'tackle','ember','tackle','growl',2,2,2),
     ('source-revised-l5-l3',('Numel',5,'oblivious',['tackle','ember','growl']),('Numel',3,'oblivious',['tackle']),'tackle','ember','tackle','growl',1,4,3),
     ('quarry-watch-l5-l2',('Numel',5,'oblivious',['tackle','ember','growl']),('Dwebble',2,'shellarmor',['furycutter']),'tackle','ember','furycutter','growl',1,4,3),
     ('quarry-watch-l5-l3',('Numel',5,'oblivious',['tackle','ember','growl']),('Dwebble',3,'shellarmor',['furycutter']),'tackle','ember','furycutter','growl',1,4,3)])
}
ACCESSIBLE={
 'cinderline':[
 ('warm-ash-l5-l2-numel',('Numel',5,'oblivious',['tackle','ember','growl']),('Numel',2,'oblivious',['tackle']),'tackle','ember','tackle','growl',1,4,3),
 ('warm-ash-l5-l2-slugma',('Numel',5,'oblivious',['tackle','ember','growl']),('Slugma',2,'magmaarmor',['smog']),'tackle','ember','smog','growl',1,4,3),
 ('warm-ash-l5-l2-sandile',('Numel',5,'oblivious',['tackle','ember','growl']),('Sandile',2,'moxie',['rage']),'tackle','ember','rage','growl',1,4,3),
 ('warm-ash-l5-l1-numel',('Numel',5,'oblivious',['tackle','ember','growl']),('Numel',1,'oblivious',['tackle']),'tackle','ember','tackle','growl',1,4,3)]
}
def verify_geometry(geometry):
    need(sha(geometry.read_bytes())==GEOMETRY,'wrong exact Stage33 map')
    raw=Path(__file__).with_name('guardian_multi_arenas-full-v3-physical-commercial-stage33.json').read_bytes();need(sha(raw)==PAIR_MANIFEST,'wrong exact separate paired layout')
    rows={r['site']:r for r in json.loads(raw)['physicalRows']};out={}
    with ZipFile(geometry) as z:
        @lru_cache(None)
        def region(n):
            raw=z.read(n);return records(raw),sha(raw)
        @lru_cache(None)
        def cells(n,cx,cz):
            packed=region(n)[0].get(chunk_key(cx,cz));need(packed is not None,'missing exact native cell chunk')
            return decode(payload(packed),cx,cz)
        for site in SITES:
            row=rows[site];seen=set()
            for x,y,q,name in row['witnesses']:
                n=f'region/r.{x//512}.{q//512}.mca'
                need((x,y,q) not in seen and region(n)[1]==row['stage33RegionSha256'][n] and cells(n,x//16,q//16).get((x%16,y,q%16),AIR)==name,'changed exact '+site+' witness')
                seen.add((x,y,q))
            out[site]=len(seen)
    return out
def study(geometry,catalog,jar,out,node,seeds,seed_start,selected_site,accessible=False,selected_variant=None):
    witnesses=verify_geometry(geometry);need(sha(catalog.read_bytes())==CATALOG and sha(jar.read_bytes())==JAR and 4<=seeds<=32 and 1<=seed_start<=10000,'wrong exact native inputs')
    registry=json.loads(catalog.read_bytes())['registry'];idx=native_index(jar)
    with ZipFile(jar) as z:
        engine=z.read('data/cobblemon/showdown.zip');need(sha(engine)==SHOWDOWN,'wrong actual bundled engine')
        def wild(spec):
            name,level,ability,moves=spec;d=json.loads(z.read(idx[norm(name)]))
            need(ability in d['abilities'] and not ability.startswith('h:') and all(any(m.split(':')[0].isdigit() and int(m.split(':')[0])<=level and m.split(':')[1]==move for m in d['moves']) for move in moves),'illegal native draft '+name)
            return dict(species=name,level=level,ability=ability,moves=moves)
        cases=[]
        for site,(realm,count,partners,variants) in SITES.items():
            if selected_site and site!=selected_site:continue
            roots={r['species']:r for r in registry if realm in r['realms']}
            need(len(roots)==count,'wrong eligible roots')
            def mon(name):
                d=json.loads(z.read(idx[norm(name)]));r=roots[name]
                moves=list(dict.fromkeys(m.split(':')[1] for m in d['moves'] if m.split(':')[0].isdigit() and int(m.split(':')[0])<=3))
                need(moves,'missing natural root moves')
                return dict(species=name,level=3,ability=d['abilities'][0],moves=moves[:4],availableNaturalMoves=moves,root=r['id'],role=r['class'])
            if accessible:variants=ACCESSIBLE.get(site,[])
            if selected_variant is not None:variants=[v for v in variants if v[0]==selected_variant]
            need(variants,"no selected profile variants")
            for variant,a,b,basic,sig,helper,opening,ot,rhythm,pressure in variants:
                for name in roots:
                    for partner in partners:
                        if name==partner:continue
                        for seat in (1,3):
                            cases.append(dict(site=site,label=f'{site}:{variant}:{name}:{partner}:{seat}',variant=variant,rootSeat=seat,root=mon(name),partner=mon(partner),
                                guardian=wild(a),support=wild(b),basic=basic,signature=sig,supportBasic=helper,opening=opening,openingTurn=ot,
                                rhythm=rhythm,pressureRhythm=pressure,offsetMode='typed',coordinated=False,fixedDamageSelection=True))
    with TemporaryDirectory() as d:
        p=Path(d)
        with ZipFile(BytesIO(engine)) as z:
            for f in z.infolist():
                target=(p/f.filename).resolve();need(p.resolve() in target.parents or target==p.resolve(),'unsafe pinned archive')
            z.extractall(p)
        inp=p/'input.json';inp.write_text(json.dumps(dict(cases=cases,seeds=seeds,seedStart=seed_start)))
        result=json.loads(subprocess.check_output([node,str(Path(__file__).with_name('study_fulgar_stock_counterplay.cjs')),str(p),str(inp)],text=True,timeout=300))
    result.update(schema='origins/stage33-realm-l3-pair-stock-coverage-study/1',geometrySha256=GEOMETRY,geometryManifestSha256=PAIR_MANIFEST,rawWitnesses=witnesses,
        cobblemonSha256=JAR,showdownSha256=SHOWDOWN,catalogSha256=CATALOG,ordinaryNaturalFirstFour=True,actualClassEffect=False,
        actualNativeClient=False,actualNativeBattle=False,actualNativeServer=False,approval=False,activation=False)
    with out.open('x') as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('geometry','catalog','jar','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--node',default='node');p.add_argument('--seeds',type=int,default=4);p.add_argument('--seed-start',type=int,default=801);p.add_argument('--site',choices=tuple(SITES));p.add_argument('--accessible',action='store_true');p.add_argument('--variant')
    a=p.parse_args();study(a.geometry,a.catalog,a.jar,a.out,a.node,a.seeds,a.seed_start,a.site,a.accessible,a.variant)
