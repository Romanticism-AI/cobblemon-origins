"""Explicit ecological candidate distribution; no spawn, stats, coordinates or active grants."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
import csv,json,re

from canonical_drop_tables import compile_tables
from propose_early_drop_tables import proposal

MATRIX=Path(__file__).with_name('Hunt-Cohort-Placement-Proposals.tsv')
REALMS={'Articuno':35,'Zapdos':39,'Moltres':32}
CLASSES={'Guardian','Warrior','Rogue','Hunter','Mage','Priest'}
BANDS=((1,3),(4,6),(7,10))
DISTRICTS={
 'Articuno':({'Shelterwood Basin','Moraine Intake'},{'Hangingwater Cirque','Iceglass Relay'},{'Iceglass Relay','Whiteout Roost'}),
 'Zapdos':({'Stormlee approaches','Rushwater Flats','Reedlock Fen'},{'Reedglass Sluice','Fulgar Runworks'},{'Thunderhead Divide'}),
 'Moltres':({'Emberwell approaches','Scoria Foothills','Cinderline Quarry'},{'Redwash Quarry','Blackglass Hoist'},{'Kilnward Switchbacks','Ashen Crown'}),
}
# Prior independently reviewed siting, not a claim of actor/spawn authority.
# Preserve these primary assignments instead of moving their levels for quotas.
WITNESSES={
 ('Articuno','F005'):(3,'fishing_candidate','fishing/native/settlement/MeltwaterF005Spawn.java'),
 ('Articuno','F007'):(3,'survey','continental/HUSHSTONE_FOLD.md'),
 ('Articuno','F008'):(6,'survey','wildlife/CALVING_HABITATS.md'),
 ('Articuno','F010'):(2,'survey','wildlife/FROSTPINE_STARTER_HABITATS.md'),
 ('Articuno','F011'):(1,'survey','wildlife/FROSTPINE_STARTER_HABITATS.md'),
 ('Articuno','F013'):(4,'survey','wildlife/KETTLECUT_PRIVATE_HABITATS.md'),
 ('Articuno','F023'):(5,'survey','wildlife/CALVING_HABITATS.md'),
 ('Articuno','F024'):(8,'survey','wildlife/WHITEOUT_CALCITE_LEE.md'),
 ('Articuno','F027'):(3,'survey','wildlife/EARLY-HUNT-PACING.md'),
 ('Articuno','F028'):(3,'survey','wildlife/FROSTPINE_STARTER_HABITATS.md'),
 ('Zapdos','F001'):(8,'survey','wildlife/GUSTBREAK_PRIVATE_HABITATS.md'),
 ('Zapdos','F004'):(2,'survey','wildlife/LEEGRASS_PRIVATE_HABITAT.md'),
 ('Zapdos','F005'):(3,'survey','wildlife/RUSHWATER_SEDGE_BACKSWALE.md'),
 ('Zapdos','F006'):(7,'survey','wildlife/GUSTBREAK_PRIVATE_HABITATS.md'),
 ('Zapdos','F033'):(4,'survey','wildlife/ZAPDOS_MID_HABITATS.md'),
 ('Zapdos','F047'):(6,'survey','wildlife/ZAPDOS_MID_HABITATS.md'),
 ('Zapdos','F052'):(9,'survey','wildlife/THUNDERHEAD_SCREE_PERCH.md'),
 ('Zapdos','F059'):(2,'survey','wildlife/CANONICAL_HUNT_PILOT.md'),
 ('Zapdos','F090'):(3,'rejected_prior_site','wildlife/HUNT_COHORT_PLACEMENT.md'),
 ('Moltres','F001'):(8,'survey','wildlife/TEN_FIELD_COVERAGE.md'),
 ('Moltres','F006'):(1,'survey','wildlife/OUTWASH_STARTER_HABITATS.md'),
 ('Moltres','F067'):(5,'survey','wildlife/HAUL_BASIN_ASH_LEE.md'),
 ('Moltres','F070'):(3,'rejected_prior_site','wildlife/ASHFORD_LOWER_WASH.md'),
 ('Moltres','F075'):(7,'survey','wildlife/KILNWARD_RIM_LEE.md'),
 ('Moltres','F078'):(2,'survey','wildlife/OUTWASH_STARTER_HABITATS.md'),
 ('Moltres','F081'):(3,'survey','wildlife/OUTWASH_STARTER_HABITATS.md'),
 ('Moltres','F083'):(3,'survey','continental/SPLITBASALT_RUN.md'),
 ('Moltres','F086'):(7,'survey','continental/EMBERCRUST_LEE.md'),
}
TEMPERAMENT={'passive','defensive','skittish','aggressive'}
FIELDS=('realm','family','level','district','niche','temperament','source')

def require(ok,why):
    if not ok:raise ValueError(why)

def compile_plan(raw,table=MATRIX):
    profiles=compile_tables(raw)
    design={d['id']:d for d in json.loads(raw)['registry']}
    by_family={p.family:p for p in profiles.values()}
    expected={(realm,p.family) for p in profiles.values() for realm in p.realms}
    draft={row['family'] for row in proposal(raw)['rows']}
    actual=set();result=[];class_counts={};level_counts={};realm_counts=Counter()
    with table.open(encoding='utf-8',newline='') as f:
        reader=csv.DictReader(f,delimiter='\t')
        require(tuple(reader.fieldnames or ())==FIELDS,'Unknown placement columns')
        for row in reader:
            require(None not in row and all(type(v) is str and v.strip()==v and v for v in row.values()),'Invalid placement row')
            realm,family=row['realm'],row['family'];key=realm,family
            require(key in expected and key not in actual,'Missing authority or duplicate realm-family')
            require(re.fullmatch(r'[1-9]|10',row['level']) is not None,'Level outside alpha')
            level=int(row['level']);band=next(i for i,(lo,hi) in enumerate(BANDS) if lo<=level<=hi)
            require(row['district'] in DISTRICTS[realm][band],'District incompatible with progression band')
            require(row['temperament'] in TEMPERAMENT and len(row['niche'])<=90,'Bad habitat proposal')
            require('approaches' not in row['district'] or row['temperament'] in ('passive','skittish'),'Aggressive proposal too close to arrival')
            source=WITNESSES.get(key)
            require((source is None and row['source']=='proposal') or (source is not None and (level,row['source'])==source[:2]),'Prior siting identity or status drifted')
            d=design[family];require(d['class'] in CLASSES,'Unknown Stage II class')
            actual.add(key);realm_counts[realm]+=1
            class_counts.setdefault((realm,band),Counter())[d['class']]+=1
            level_counts.setdefault(realm,Counter())[level]+=1
            result.append({**row,'level':level,'band':band+1,'class':d['class'],'types':d['types'],'species':by_family[family].native_id,
                'designAuthority':d['approval'],'dropTableStatus':'proposal_only' if family in draft else 'canonical_table_only',
                'previousSitingReference':source[2] if source else None,'actualSpawnApproved':False,'bossOrProgressionGate':False,
                'requiresDryPhysicalRoute':True,'requiresNativeObservation':True})
    require(actual==expected and dict(realm_counts)==REALMS,'Incomplete exact roster coverage')
    require(set(class_counts)=={(r,i) for r in REALMS for i in range(3)},'Incomplete progression bands')
    for key,c in class_counts.items():
        require(set(c)==CLASSES and 10<=sum(c.values())<=13,'Each realm band needs all six classes with comparable density')
    require(all(set(v)==set(range(1,11)) for v in level_counts.values()),'Every realm must have level 1–10 proposals')
    return {'schema':'origins/hunt-cohort-placement-proposals/1','catalogSha256':sha256(raw).hexdigest(),
      'matrixSha256':sha256(table.read_bytes()).hexdigest(),'realmFamilyPairs':len(result),'distinctRoots':len(profiles),
      'statusCounts':dict(Counter(r['source'] for r in result)),'levelCounts':{r:dict(sorted(v.items())) for r,v in level_counts.items()},
      'bandClasses':{r:{str(i+1):dict(class_counts[r,i]) for i in range(3)} for r in REALMS},
      'nativeSpawns':False,'mapInstalled':False,'allCohortsPhysicallySited':False,'bossesAssigned':False,
      'cohorts':result}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--catalog',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();report=compile_plan(a.catalog.read_bytes())
    with a.out.open('x') as f:json.dump(report,f,indent=2,sort_keys=True);f.write('\n')
