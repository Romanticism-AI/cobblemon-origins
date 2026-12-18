"""Bind exact compiled OFF resource declarations to actual dry native stances."""
from hashlib import sha256
from io import BytesIO
import json
from zipfile import ZipFile

# These are private artifact names and snapshot professions, not discovery
# of an installed pack or an inference based on color/material in the atlas.
DECLARATIONS=(
    ('articuno','Frostpine','Frostpine Timber','Lumberjack','Frostpine Woodland',
     'origins-canonical-frostpine-evidence.json','origins_canonical_frostpine'),
    ('zapdos','Stormfern','Stormfern Fiber','Herbalist','Rushwater Flats',
     'origins-canonical-stormfern-proof.json','origins_canonical_stormfern'),
    ('moltres','Blackglass-Copper','Blackglass Copper','Miner','Scoria Foothills',
     'origins-canonical-blackglass-evidence.json','origins_canonical_blackglass'),
)


def need(ok,message):
    if not ok:
        raise ValueError(message)


def at(p,dy):
    x,y,z=p
    return x,y+dy,z


def points(rehearsal):
    resources=[]
    prefix='ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Canonical-'
    level=json.loads(rehearsal.read('Region-Preview-Verification.json'))
    # Presence in the reviewed artifact is not activation. Each embedded
    # pack's exact runtime node file and dormant initialization are checked.
    for realm,suffix,name,profession,field,evidence,namespace in DECLARATIONS:
        filename=prefix+suffix+'-OFF.zip'
        raw=rehearsal.read(filename)
        with ZipFile(BytesIO(raw)) as pack:
            paths=pack.namelist()
            need(len(paths)==len(set(paths)),'Duplicate embedded resource member')
            packet=json.loads(pack.read(evidence))
            rows=packet if isinstance(packet,list) else packet['nodes']
            pre=f'data/{namespace}/function/'
            need(any('#armed' in line and line.endswith(' 0') for line in
                 pack.read(pre+'load.mcfunction').decode().splitlines()),'Resource pack lacks OFF initialization')
            node_ids={n[len(pre+'node/'):-len('.mcfunction')] for n in paths
                      if n.startswith(pre+'node/') and n.endswith('.mcfunction')}
            need(len(rows)==3 and len(node_ids)==3 and {p['id'] for p in rows}==node_ids,
                 'Unexpected executable resource declarations')
            need(any(p['name']==field and p['realm']==realm for p in level['waypoints']),
                 'Resource field is not an existing atlas waypoint')
            for p in rows:
                feet=tuple(p.get('feet',p.get('standing_feet')))
                host=tuple(p['host'])
                need(feet[1]==host[1] and abs(feet[0]-host[0])+abs(feet[2]-host[2])==1,
                     'Resource is not a direct work face')
                floor=p.get('foot_support',p.get('floor',p.get('standing_floor'))).removeprefix('minecraft:')
                point=dict(id=namespace+'/'+p['id'],category='resource',realm=realm,
                           name=name,profession=profession,field=field,
                           site=p.get('label',p['id'].replace('_',' ').title()),
                           feet=feet,host=host,floor=floor,startsOff=True,
                           sourcePack=filename.rsplit('/',1)[1],sourceSha256=sha256(raw).hexdigest())
                witness={at(feet,-1):floor,feet:None,at(feet,1):None,at(feet,2):None}
                if realm=='articuno':
                    witness.update({at(host,i):'stripped_spruce_log' for i in range(p['shaft_height'])})
                    witness[at(host,-1)]=p['root_support']
                    detail='Authored trunk; gathering runtime starts OFF.'
                elif realm=='zapdos':
                    witness.update({host:None,at(host,-1):None,at(host,1):None,at(host,-2):p['soil']})
                    detail='Dry soil host; fern placement and gathering start OFF.'
                else:
                    witness.update({host:None,at(host,1):None,at(host,-1):p['host_base'].removeprefix('minecraft:')})
                    detail='Natural rock support; copper placement and gathering start OFF.'
                point.update(witness=witness,detail=detail)
                resources.append(point)
    need(len(resources)==9 and len({p['feet'] for p in resources})==9,'Duplicate resource stances')
    return resources


def validate(resources,observed):
    for p in resources:
        for where,material in p['witness'].items():
            need(observed.get(where)==material,
                 f'Native resource witness mismatch: {p["id"]} at {where}')
    return [{k:v for k,v in p.items() if k!='witness'} for p in resources]
