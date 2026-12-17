"""The same physically verified waypoints drive the inspection guide and in-game discovery."""
from collections import defaultdict
import json
import re
from canonical_arrival import REALMS

REALM_SITE={'articuno':'stillwing','zapdos':'stormlee','moltres':'emberwell'}

FIELDS={
    'Frostpine Woodland':('articuno','early'),
    'Rushwater Washlands':('zapdos','early'),
    'Scoria Foothills':('moltres','early'),
    'Hangingwater Cirque':('articuno','late'),
    'Galespine Pasture':('zapdos','late'),
    'Clinker Lee':('moltres','late'),
}
DUNGEONS={
    'Moraine Intake':'articuno','Iceglass Relay':'articuno','Whiteout Roost':'articuno',
    'Reedglass Sluice':'zapdos','Fulgar Runworks':'zapdos','Thunderhead Array':'zapdos',
    'Cinderline Quarry':'moltres','Blackglass Hoist':'moltres','Ashen Crown':'moltres',
}
HUNTS=(
    ('articuno','Frostpine Hollow','Frostpine-Hollow-Proof.json','mouth'),
    ('zapdos','Rushwater Flats','Rushwater-Flats-Hunt-Proof.json','entry'),
    ('moltres','Ember Scrape','Ashford-Ember-Scrape-Proof.json','field'),
)

def slug(s):
    return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')

def candidates(sites, hunts=None, dungeons=(), fields=None):
    out=[]
    def add(realm,category,name,point,**extra):
        if len(point)!=3 or any(type(x) is not int for x in point):
            raise ValueError(f'Invalid waypoint: {name}')
        out.append(dict(id=slug(name),realm=realm,category=category,name=name,feet=list(point),**extra))
    for r,info in REALMS.items():
        add(r,'sanctuary',info[1],sites[REALM_SITE[r]])
    if hunts:
        for r,name,filename,anchor in HUNTS:
            proof=json.loads((hunts/filename).read_text())
            if proof.get('name')!=name or str(proof.get('realm','')).lower()!=r:
                raise ValueError(f'Mismatched habitat proof: {name}')
            add(r,'hunt',name,proof[anchor])
    if dungeons:
        if {row['site'] for row in dungeons}!=DUNGEONS.keys() or len(dungeons)!=9:
            raise ValueError('Expected nine distinct dungeon entrances')
        for row in dungeons:
            name=row['site']
            add(DUNGEONS[name],'dungeon',name,row['rooms'][0],level=row['level'])
        tiers=defaultdict(list)
        for row in out:
            if row['category']=='dungeon':tiers[row['realm']].append(row['level'])
        if any(sorted(levels)!=[3,6,10] for levels in tiers.values()):
            raise ValueError('Each realm needs the same three level milestones')
    if fields:
        expected=set(FIELDS) if len(fields)==6 else {k for k,v in FIELDS.items() if v[1]=='early'}
        if set(fields)!=expected:
            raise ValueError('Unexpected field distribution across realms')
        for name,points in fields.items():
            realm,band=FIELDS[name]
            add(realm,'field',name,points[0],band=band)
    if len({row['id'] for row in out})!=len(out):raise ValueError('Duplicate waypoint')
    return out

def attest(rows,dry,decisions):
    distances={tuple(site['feet']):site['approach_steps'] for site in decisions}
    out=[]
    for item in rows:
        x,y,z=item['feet']
        ground=dry.get((x,y-1,z))
        if not ground or not re.fullmatch('[a-z0-9_]+',ground) or (x,y,z) in dry or (x,y+1,z) in dry:
            raise ValueError(f"Unsafe waypoint floor: {item['name']}")
        out.append(dict(item,floor=ground,steps_from_archive=distances[x,y,z]))
    return out

def home_routes(rows, distances):
    progression={r:{} for r in REALMS}
    for w in rows:
        realm=w['realm']
        steps=distances[realm][tuple(w['feet'])]
        if steps<0 or (steps==0)!=(w['category']=='sanctuary'):
            raise ValueError(f"Invalid home route for {w['name']}")
        w['steps_from_sanctuary']=steps
        if w['category']=='dungeon':
            progression[realm][w['level']]=steps
    for realm,tiers in progression.items():
        if tiers and (set(tiers)!={3,6,10} or not tiers[3]<tiers[6]<tiers[10]):
            raise ValueError(f"Non-progressive dungeon route from {realm} sanctuary")
    return progression

def guide(rows):
    if not rows:return ''
    out=['RECORRIDO DE ORIGINS · Java 1.21.1', '',
         'Usa F3 para ver X, Y, Z. Estas coordenadas son puntos de pie, no destinos de teletransporte.',
         'Los pasos son el mínimo por suelo seco desde el santuario de cada reino, no una ruta recta.',
         'La visita es creativa: no habilita encuentros, recompensas ni profesiones.','']
    order={'sanctuary':0,'hunt':1,'field':2,'dungeon':3}
    for r in REALMS:
        out.extend([r.title(),''])
        for w in sorted((a for a in rows if a['realm']==r),
                        key=lambda a:(order[a['category']],a.get('level',0),a.get('band',''),a['name'])):
            detail=f" [level {w['level']}]" if 'level' in w else ''
            xyz=', '.join(map(str,w['feet']))
            steps=w.get('steps_from_sanctuary',w['steps_from_archive'])
            out.append(f"- {w['name']}{detail}: {xyz} · {steps} pasos")
        out.append('')
    return '\n'.join(out)+'\n'
