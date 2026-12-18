"""Proof-only L9 Zapdos siting outside Rainwake, Gustbreak and the sealed Array."""
from argparse import ArgumentParser
from fractions import Fraction
from hashlib import sha256
import json
from math import dist
from pathlib import Path
from zipfile import ZipFile

from gustbreak_private_habitats import GUST, NATIVE as GUST_REGION, SITES as GUST_BEDS, read_region
from leegrass_stormfern import HOST as LEE_FERN, STANCE as LEE_FERN_STAND
from outwash_starter_habitats import MOD, sense, voxels_between
from slagveil_private_habitat import CAT, TEN, pin
from ten_field_coverage import distances, exact_graph
from thunderhead_approach import LOOK, LEE
from thunderhead_array_l10 import ANCHORS as ARRAY_ANCHORS, RETURN as ARRAY_RETURN, CONTACT as ARRAY_CONTACT, JOIN as ARRAY_JOIN
from moraine_seam import cross
from canonical_stormfern import ANCHORS as FERNS
from freight_and_outwash import ZAP_ORE, ZAP_USE

OLD = '55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
RAINWAKE = '54ed363b7de42e0a3f402229bce608292a0ba8225a6b45e22f3846a47e6cb2cc'
RAIN_NATIVE = '80729bd9c5a8a3ddeef1e7957b1b5de6ded695625c3d1f3512ef6500f6aec0c7'
MACRO = '7c3f2befb3569fddc53597c3b1e26d74371830e2431db9aadeb3981d986ae3b4'
REGION = 'region/r.4.-2.mca'
ARRAY_REGION = 'region/r.3.-2.mca'
ARRAY_SHA = '50310239213132bb100774c72d2263262e3a62bf3e2db87bea4f5b51e38cb3a0'
GUST_OLD = '4bd9323913eafc0b062cb7ab232bde3386571e61cdd21c1759ace7048d72362a'
HOME = (672,79,290)
ARRAY = ARRAY_ANCHORS['prepare']
BED = (2165,150,-936)
STAND = (2160,148,-936)
COURSE = (BED,(2164,150,-936),(2163,149,-936),(2162,149,-936),(2161,149,-936),
          STAND,(2160,147,-937),(2159,146,-937),(2159,145,-938),(2159,144,-939),
          (2159,144,-940),(2159,144,-941),(2159,144,-942),(2159,143,-943),
          (2158,142,-943),(2158,141,-944),(2157,140,-944),(2156,139,-944),
          (2155,138,-944),(2154,138,-944),(2153,138,-944))
DRY = {'smooth_basalt','basalt','tuff','polished_tuff','andesite'}


def verify(ten,old,gust,rain,rain_native,macro,catalog,mod):
    for p,h in ((ten,TEN),(old,OLD),(gust,GUST),(rain,RAINWAKE),(rain_native,RAIN_NATIVE),
                (macro,MACRO),(catalog,CAT),(mod,MOD)):
        pin(p,h)
    macro_proof=json.loads(macro.read_text())
    if (macro_proof['measured_steps']!=2187 or macro_proof['reverse_steps']!=2187 or
            macro_proof['realm']!='zapdos' or macro_proof['end']!=[1971,143,-918]):
        raise ValueError('Expected sealed main approach')
    track=[tuple(v) for v in macro_proof['route']]
    with ZipFile(ten) as t,ZipFile(old) as o,ZipFile(gust) as g,ZipFile(rain) as r:
        candidate=t.read(REGION);before=o.read('ORIGINS-Private-Rehearsal/'+REGION)
        array=t.read(ARRAY_REGION)
        rain_proof=json.loads(r.read('Rainwake-Scarp-Proof.json'))
        rain_region=r.read(rain_proof['region'])
        if (sha256(candidate).hexdigest()!=GUST_REGION or candidate!=g.read(REGION) or
                sha256(before).hexdigest()!=GUST_OLD or sha256(array).hexdigest()!=ARRAY_SHA
                or array!=o.read('ORIGINS-Private-Rehearsal/'+ARRAY_REGION)
                or rain_region!=t.read(rain_proof['region']) or sha256(rain_region).hexdigest()!=rain_proof['candidateRegion']):
            raise ValueError('Old terrain, Rainwake, Gustbreak or sealed Array region differs')
        gust_proof=json.loads(g.read('Gustbreak-Moor-Proof.json'))
        graph,_=exact_graph(t,json.loads(t.read('geometry-receipt.json'))['regions'],(605,2530,-1050,930),set())
    blocks,prior=read_region(candidate,4,-2), read_region(before,4,-2)
    if any(blocks.get(p)!=m for p,m in prior.items()):
        raise ValueError('Original pre-Gustbreak transit changed')
    old_cols={(x,z) for x,y,z in prior}
    new_gust={(x,z) for x,y,z in blocks}-old_cols
    lane={p[::2] for p in track}|set(cross(LEE))|set(cross(LOOK))
    other_gust={tuple(p)[::2] for row in gust_proof['routePoints'] for p in row}
    other_gust.add(tuple(gust_proof['splitGaugeEyeStance'])[::2])
    for v in GUST_BEDS.values():
        for x,y,z in (v['bed'],v['stand'],v['exit']):
            other_gust.add((x,z))
    minerals={(x,z) for (x,y,z),m in blocks.items() if m.endswith('_ore') or m in
              {'copper_block','iron_block','stone_bricks','dark_oak_planks','spruce_planks'}}
    workings={p[::2] for p in (ZAP_ORE,ZAP_USE,LEE_FERN,LEE_FERN_STAND,*(p for _,h,f in FERNS for p in (h,f)))}
    native=json.loads(rain_native.read_text())
    old_survey=native['checks']['rainwake']
    if (not native['passes'] or not native['cleanStop'] or set(old_survey['rays'])!={'sheltered swale','rim gauge'}):
        raise ValueError('Expected exact audited Rainwake witness reserve')
    rain_blocks=read_region(rain_region,4,-1)
    rain_eye=set()
    for title, row in old_survey['rays'].items():
        ray=voxels_between(tuple(Fraction(str(v)) for v in row['eye']),
                          tuple(Fraction(str(v)) for v in row['aim']))
        first=next((p for p in ray if p in rain_blocks),None)
        if first!=tuple(row['target']) or rain_blocks[first]!=row['material'] or not row['lookAwayRejected']:
            raise ValueError(f'Existing Rainwake positive eye proof differs: {title}')
        rain_eye.update(p[::2] for p in ray)
    rain_routes={tuple(p)[::2] for line in rain_proof['trails'] for p in line}
    rain_reserved=rain_eye|rain_routes
    array_routes={p[::2] for p in (ARRAY_CONTACT,ARRAY_JOIN,*ARRAY_ANCHORS.values(),*ARRAY_RETURN)}
    row=next(r for r in json.loads(catalog.read_text())['registry'] if r['id']=='F052')
    with ZipFile(mod) as j:
        native_species=json.loads(j.read('data/cobblemon/species/generation8/rookidee.json'))
    if (row['species']!='Rookidee' or row['class']!='Warrior' or 'Zapdos' not in row['realms']
            or native_species['name']!='Rookidee' or native_species['primaryType']!='flying'
            or not native_species['implemented']
            or any(native_species['hitbox'][k]*native_species['baseScale']>2 for k in ('width','height'))):
        raise ValueError('Species realm, role or nominal native size differs')

    def material(p):
        x,y,z=p;m=blocks.get((x,y-1,z))
        if (m not in DRY or prior.get((x,y-1,z))!=m
                or any((x,y+i,z) in blocks or (x,y+i,z) in prior for i in range(3))):
            raise ValueError(f'Old native footing or one of three air cells differs: {p}')
        return m
    x,y,z=BED
    pads=[(a,y,c) for a in range(x-1,x+2) for c in range(z-1,z+2)]
    def sep(pts,references):
        return min(max(abs(x-a),abs(z-c)) for x,y,z in pts for a,c in references)
    path_set=set(track)
    if COURSE[-1] not in path_set or BED[1]-COURSE[-1][1]!=12:
        raise ValueError('Missing genuine elevated perch and signed track contact')
    for i,p in enumerate(COURSE):
        material(p)
        a,b,c=p
        if i<len(COURSE)-1 and (a,c) in lane|new_gust|other_gust|minerals:
            raise ValueError('Retreat crosses existing route/field or resource footprint before return')
        if i:
            x0,y0,z0=COURSE[i-1]
            if abs(a-x0)+abs(c-z0)!=1 or abs(b-y0)>1:
                raise ValueError('Withdraw grade would force falling/teleportation')
    eye_length, ray=sense(STAND,BED)
    if (not 4.5<eye_length<8 or dist(STAND,BED)<5 or any(p in blocks for p in ray)
            or any((x,y+i,z) in blocks for i in range(3,12))):
        raise ValueError('No exposed and clearly visible genuine rocky perch')
    margins=dict(road=sep(pads,lane),rainwake=sep((*COURSE,*pads),rain_reserved),
                 rainwakeNativeEyes=sep((*COURSE,*pads),rain_eye),
                 gustbreakNewTerrain=sep((*COURSE,*pads),new_gust),
                 gustbreakWatchAndHabitats=sep((*COURSE,*pads),other_gust),
                 array=sep((*COURSE,*pads),array_routes),signedResource=sep((*COURSE,*pads),workings),
                 localStructureOrMineral=sep((*COURSE,*pads),minerals))
    if margins['road']<4 or min(v for k,v in margins.items() if k!='road')<12:
        raise ValueError(f'Insufficient separation from a reserved solver, route or production area: {margins}')
    progression={ARRAY,STAND,*(s['stand'] for s in GUST_BEDS.values())}
    home=distances(graph,HOME,progression)
    if progression-home.keys() or not all(home[s['stand']]<home[STAND] for s in GUST_BEDS.values()) or not home[STAND]==5904<home[ARRAY]==6287:
        raise ValueError('Expected late order after existing Gustbreak and before the sealed Array')
    to_array=distances(graph,STAND,{ARRAY})
    return dict(site='Thunderhead Scree Perch',species='Rookidee',family='F052',stageII=row['approval'],
                stageIIRole=row['class'],registryType=['flying'],nominalHitbox=native_species['hitbox'],
                level=9,bed=BED,stand=STAND,pins=[(*p,material(p)) for p in (STAND,*pads)],
                signedApproach='Fulgar to Thunderhead',signedTrailContact=COURSE[-1],
                signedTrailIndex=track.index(COURSE[-1]),withdraw=COURSE[COURSE.index(STAND):],bedExit=COURSE,
                eyeRayVoxels=ray,eyeDistance=round(eye_length,3),minProtectedDistances=margins,
                dryHomeEdges=home[STAND],toArrayDryEdges=to_array[ARRAY],arrayApproachDryEdges=home[ARRAY],
                previousGustbreak={s['root']:home[s['stand']] for s in GUST_BEDS.values()},
                terrain=TEN,region=GUST_REGION,untouchedArrayRegion=ARRAY_SHA,
                rainwakeNativeReceipt=RAIN_NATIVE,generatedFiles=['coverage JSON only'],
                registered=False,spawnProvider=False,runtimeTested=False,bossApproval=False,aggressionEnabled=False)


def main():
    p=ArgumentParser(description=__doc__)
    for name in ('ten','old','gust','rain','rain-native','macro','catalog','mod','out'):
        p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args()
    if a.out.suffix!='.json':
        p.error('This proof-only tool exports JSON, never a gameplay pack')
    proof=verify(a.ten,a.old,a.gust,a.rain,a.rain_native,a.macro,a.catalog,a.mod)
    with a.out.open('x') as f:
        json.dump(proof,f,indent=2)
        f.write('\n')


if __name__=='__main__':
    main()
