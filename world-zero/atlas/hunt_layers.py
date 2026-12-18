"""Read signed dry hunt geometry; never show mobs as available or battles as tested."""
from hashlib import sha256
from io import BytesIO
import json
from zipfile import ZipFile

ZAPDOS_LEDGER='5545695e072395a1b5c7c170d86fbf10a33504f91ea388bfb7f138135e6a127d'
TEN_TERRAIN='2ec22758b8b70df80a54c7b7806f9c91698282fa7b2c17ae6da9ac13c97ec25d'
ZAPDOS=(
    ('lee','Leegrass Moss Seam','Leegrass Trail Notch','Pidgey','F004',2,204,7,6.004),
    ('rush','Rushwater Open Bank','Rushwater Entrance Bank','Spearow','F059',2,634,49,8.336),
)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def adjacent(a,b):
    return abs(a[0]-b[0])+abs(a[2]-b[2]) == 1 and abs(a[1]-b[1]) <= 1


def zapdos(raw, region_pins):
    need(sha256(raw).hexdigest()==ZAPDOS_LEDGER, 'Wrong Zapdos hunt ledger input')
    with ZipFile(BytesIO(raw)) as z:
        proof=json.loads(z.read('origins-zapdos-field-ledger-proof.json'))
    need(proof['terrain']==TEN_TERRAIN and proof['defaultOff'] is True and
         proof['privateOnly'] is True and proof['livePlayerOrBattleVerified'] is False and
         proof['naturalSpawnEnabled'] is False and proof['maximumProfiles']==1 and
         proof['maxAttemptsPerSpecimen']==1 and proof['maxSimultaneousSpecimens']==2,
         'Unexpected hunt capabilities')
    need(set(proof['habitats'])=={s[0] for s in ZAPDOS},'Unexpected habitat identities')
    points=[]
    for order, spec in enumerate(ZAPDOS,1):
        key,label,retreat,species,stage,lv,approach,steps,length=spec
        datum=proof['habitats'][key]
        need((datum['specimen'],datum['stageI'],datum['level'],datum['dryEdgesFromStormlee'],
              datum['withdrawEdges'],datum['rayLength'])==(species,stage,lv,approach,steps,length) and
             datum['region'] in region_pins, f'Mismatched hunt territory or ledger identity: {label}')
        walk=datum['withdraw']
        need(len(walk)==steps+1 and len({tuple(r) for r in walk})==len(walk)
             and all(adjacent(a,b) for a,b in zip(walk,walk[1:])), 'Invalid signed withdrawal')
        witnesses=pin_witness(datum['pins'],datum['ray'],walk)
        points.append(dict(category='hunt survey',realm='zapdos',name=label,feet=walk[0],
                     species=species,speciesLevel=lv,recommendedLevels=[1,3],surveyOrder=order,
                     retreatName=retreat,paths=[walk],approachDryEdges=approach,retreatDryEdges=steps,
                     rayLength=length,startsOff=True,playerTested=False,battleTested=False,
                     sourceProof=ZAPDOS_LEDGER,witness=witnesses))
    return points


def validate(hunts, blocks):
    for h in hunts:
        for p,m in h['witness'].items():
            got=blocks.get(p)
            matches= (got is not None and not any(t in got for t in ('water','lava','leaves','vine','snow_layer'))
                       if m=='dry-support' else got==m)
            need(p in blocks and matches, f'Hunt bed differs from exact staged blocks: {h["name"]} at {p}')
    return [{k:v for k,v in h.items() if k!='witness'} for h in hunts]

MOLTRES_COVERAGE='3a02368c98185967cacff15585be77e8e8508bc069dbfc5850108b3a6d0a25d3'
MOLTRES=(
    ('silt-verge','Split Weir Silt Verge','Lower Split Weir Trail','Rattata','F006',1,111,5,7.228,1),
    ('basalt-shoulder','Outwash Basalt Shoulder','Upper Split Weir Trail','Rhyhorn','F081',3,198,4,7.495,3),
)


ARTICUNO_COVERAGE='2a0b20bf54f9d1f549dc01732cad8d6db9ab8aa930abe1e368b457599749abbf'
ARTICUNO=(
    ('calcite-bench','East Hollow Calcite Bench','High Shoulder','Cleffa','F011',1,165,13,6.004,1),
    ('snow-ledge','Frostpine Echo Ledge','Ridge Traverse','Chingling','F010',2,294,2,5.005,2),
)


def coverage(raw, region_pins, realm, specs, pin):
    need(sha256(raw).hexdigest()==pin, f'Wrong {realm} coverage input')
    proof=json.loads(raw)
    if realm=='moltres':
        existing=proof['existing']
        need(existing['emberScrapeObservation']==236 and existing['emberScrapeSpecies']=='Numel'
             and existing['scoriaApproach']==302,'Unexpected Moltres existing progression')
    need(set(proof['habitats'])=={s[0] for s in specs}, f'Unexpected {realm} habitats')
    points=[]
    for order,spec in enumerate(specs,1):
        key,label,retreat,species,stage,lv,approach,steps,length,recommended=spec
        datum=proof['habitats'][key]
        need((datum['species'],datum['family'],datum['level'],datum['dryHomeEdges'],
              datum['eyeDistance'],datum['profileMin'])==(species,stage,lv,approach,length,recommended)
             and datum['region'] in region_pins and datum['terrain']==TEN_TERRAIN
             and datum.get('site',label)==label
             and datum['defaultOff'] is True and datum['runtimeTested'] is False
             and datum['naturalGeneration'] is False, f'Unexpected habitat or scope for {label}')
        walk=datum['withdraw']
        need(len(walk)==steps+1 and walk[0]==datum['stand'] and
             len({tuple(r) for r in walk})==len(walk) and
             all(adjacent(a,b) for a,b in zip(walk,walk[1:])), f'Invalid retreat for {label}')
        goal=pin_witness(datum['pins'],datum['eyeRayVoxels'],walk)
        points.append(dict(category='hunt survey',realm=realm,name=label,feet=walk[0],
                     species=species,speciesLevel=lv,recommendedLevels=[recommended,3],surveyOrder=order,
                     retreatName=retreat,paths=[walk],approachDryEdges=approach,retreatDryEdges=steps,
                     rayLength=length,startsOff=True,playerTested=False,battleTested=False,
                     sourceProof=pin,witness=goal))
    return points


def moltres(raw, region_pins):
    return coverage(raw,region_pins,'moltres',MOLTRES,MOLTRES_COVERAGE)


def articuno(raw, region_pins):
    return coverage(raw,region_pins,'articuno',ARTICUNO,ARTICUNO_COVERAGE)


def pin_witness(pins, rays, walk):
    witness={}
    def mark(p,material):
        p=tuple(p)
        need(p not in witness or witness[p]==material,'Contradictory signed hunt blocks')
        witness[p]=material
    for x,y,z,m in pins:
        mark((x,y-1,z),m)
        for h in range(3):
            mark((x,y+h,z),None)
    for p in rays: mark(p,None)
    # The trail certificate checks geometry, not that the exact original
    # material every step remains one chosen material. Require occupancy
    # support and three body-clear voxels again on the same render input.
    for x,y,z in walk:
        witness.setdefault((x,y-1,z), 'dry-support')
        for h in range(3):
            mark((x,y+h,z),None)
    return witness

MIDDLE={
 'articuno':('d9f4fef61817645dc8fa9d198df5bdb5cc672bd8378ceaf470d9997ba35b4c8d',(
    ('','Hangingwater Snowlip','High Dry Benches','Snom','F023',5,2808,8,5.947,4,'From Moraine Intake, before Iceglass Relay'),
 )),
 'zapdos':('8b9f5988b8341fed69e97a6968eeb5d5c00fadd1cc3b53149091c1ec7f177c16',(
    ('fracture-lee','Reedglass Fracture Lee','Reedglass Road','Aron','F033',4,2349,10,6.398,4,'After Reedglass Sluice'),
    ('haul-brow','Fulgar High Haul Brow','Fulgar Haul Road','Magnemite','F047',6,3846,9,6.004,5,'Before Fulgar Runworks'),
 )),
 'moltres':('fdd20dee3bdcde1df2f7d7334cbe1f3e7c4589c77b634d61a972eeabbd57d0c4',(
    ('','Haul Basin Ash Lee','Quarry Drifts Road','Cyndaquil','F067',5,3319,7,6.543,4,'After Cinderline Quarry, before Blackglass Hoist'),
 )),
}

def mid(raw, region_pins, realm):
    pin, specs=MIDDLE[realm]
    need(sha256(raw).hexdigest()==pin,f'Wrong middle hunt coverage in {realm}')
    doc=json.loads(raw)
    results=[]
    for order,spec in enumerate(specs,1):
        key,label,retreat,species,stage,lv,steps,back,eye,low,bracket=spec
        p=doc['habitats'][key] if key else doc
        need((p['site'],p['species'],p['family'],p['level'],p['dryHomeEdges'],p['eyeDistance'])==
             (label,species,stage,lv,steps,eye) and p.get('profileMin',low)==low and p['region'] in region_pins and
             p['terrain']==TEN_TERRAIN and p['defaultOff'] is True and p['runtimeTested'] is False and
             p['naturalGeneration'] is False and (realm!='articuno' or p['includesSpecimenProvider'] is False),
             f'Differing middle hunt area or source: {label}')
        track=p['withdraw']
        need(len(track)==back+1 and track[0]==p['stand'] and
             len({tuple(r) for r in track})==len(track) and all(adjacent(a,b) for a,b in zip(track,track[1:])),
             f'Invalid middle hunt retreat at {label}')
        results.append(dict(category='hunt survey',realm=realm,name=label,feet=p['stand'],species=species,
            speciesLevel=lv,recommendedLevels=[low,6],surveyOrder=order,retreatName=retreat,
            paths=[track],approachDryEdges=steps,retreatDryEdges=back,rayLength=eye,startsOff=True,
            playerTested=False,battleTested=False,sourceProof=pin,progressionBand='Middle',campaignBracket=bracket,
            witness=pin_witness(p['pins'],p['eyeRayVoxels'],track)))
    return results

TWELVE_TERRAIN='83bac63c1ef83307fc5d6268bb92b8e5b118d04ddede1c541717db3fc8cbe856'
LATE={
 'articuno':('4dc99952d73ee4baecac2616464f04fb1526aa36c859b8947c63babc39cc53eb',
             ('Whiteout Calcite Lee','Whiteout approach','Snorunt','F024',8,4389,12,6.619,
              'After Iceglass Relay, before Whiteout Roost')),
 'zapdos':('44a22aa2114f58281726aafda67ffcfdc61d981b7eae8585e1b7cb9650259e3f',
           ('Thunderhead Scree Perch','Fulgar to Thunderhead approach','Rookidee','F052',9,5904,15,5.060,
            'After Gustbreak, before Thunderhead Array')),
 'moltres':('0f45ec1b2a2787fc43f055698281979b87776d452505c33d3bfd50e854c03c2f',
            ('Kilnward Rim Lee','Kilnward upper rim','Houndour','F075',7,4387,15,6.204,
             'After Blackglass Hoist, before Slagveil and Ashen Crown')),
}


def late(raw,region_pins,realm):
    pin, spec=LATE[realm]
    need(sha256(raw).hexdigest()==pin,f'Wrong late hunt coverage in {realm}')
    p=json.loads(raw)
    label,retreat,species,stage,lvl,approach,steps,eye,bracket=spec
    need((p['site'],p['species'],p['family'],p['level'],p['dryHomeEdges'],p['eyeDistance'])==
         (label,species,stage,lvl,approach,eye) and p['region'] in region_pins and
         p['terrain']==(TWELVE_TERRAIN if realm=='articuno' else TEN_TERRAIN) and
         p['runtimeTested'] is False and p['bossApproval'] is False and p['aggressionEnabled'] is False,
         f'Different signed late habitat: {label}')
    if realm in {'articuno','zapdos'}:
        need(p['registered'] is False and p['spawnProvider'] is False,'late survey unexpectedly active')
    else:
        need(p['defaultOff'] is True and p['naturalGeneration'] is False,'late candidate unexpectedly active')
    route=p['withdrawal'] if realm=='articuno' else p['withdraw']
    need(route[0]==p['stand'] and len(route)==steps+1 and
         len({tuple(x) for x in route})==len(route) and all(adjacent(a,b) for a,b in zip(route,route[1:])),
         f'No verified dry late retreat: {label}')
    return dict(category='hunt survey',realm=realm,name=label,feet=p['stand'],species=species,
            speciesLevel=lvl,recommendedLevels=[7,10],surveyOrder=1,retreatName=retreat,
            paths=[route],approachDryEdges=approach,retreatDryEdges=steps,rayLength=eye,startsOff=True,
            playerTested=False,battleTested=False,sourceProof=pin,progressionBand='Late',campaignBracket=bracket,
            witness=pin_witness(p['pins'],p['eyeRayVoxels'],route))
