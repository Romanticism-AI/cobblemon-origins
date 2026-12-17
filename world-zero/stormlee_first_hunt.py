"""Read-only walking trail from the canonical Stormlee pad to Rushwater Flats."""
import re

HOME = (672,79,290)
# All feet markers are on the existing authored routes; no blocks are added.
TRAIL = (
    ('Levee Desk',(678,79,301),'Leave the arrival pad south and visit the desk on the right side of the court.'),
    ('South Court Gate',(672,76,320),'Take the court ramp south to its last dry block at the old-road seam.'),
    ('Freight Road',(672,78,336),'Stay on the dry road after the gate, continuing south to the start of the freight route.'),
    ('Upper Freight Bend',(730,74,452),'Follow the graded freight road as it first bends east, then south along the high ground.'),
    ('Lower Freight Bend',(785,72,547),'Keep following the road southeast to the lower levee; stay on the dry surface.'),
    ('Rushwater Junction',(893,71,617),'Follow the levee southeast and then east, leaving the road at the Rushwater turnoff.'),
    ('Rushwater Roadside',(919,69,615),'Find the lower roadside point east of the junction. The hunt entrance is one block north.'),
    ('Rushwater Entrance',(919,69,614),'Walk north across the old-road join into Rushwater Flats.'),
)
PROOF = 'stormlee_first_hunt_trail'
SCORE = 'owdsc_stormtrail'
INPUT = 'owdsc_journal'


def prove(dry):
    from moltres.ashford_channel import independent_walk
    local = {(x,y,z):material for (x,y,z),material in dry.items()
             if 644<=x<=966 and 265<=z<=650}
    last=HOME
    rows=[]
    for label,p,_ in TRAIL:
        x,y,z=p
        material=local.get((x,y-1,z))
        if not material or not re.fullmatch(r'[a-z0-9_]+',material):
            raise ValueError('Missing material witness for '+label)
        go=independent_walk(local,last,p,[])['shortest_four_neighbour_steps']
        back=independent_walk(local,p,last,[])['shortest_four_neighbour_steps']
        if not 0<go==back:
            raise ValueError('Nonreciprocal first-hunt leg '+label)
        rows.append(dict(label=label,feet=list(p),floor=material,steps_from_previous=go))
        last=p
    return rows


def verified(doc):
    rows=doc.get(PROOF)
    if rows is None:
        return ()
    if type(rows) is not list or len(rows)!=len(TRAIL):
        raise ValueError('Bad first-hunt trail proof length')
    for row,(label,feet,_) in zip(rows,TRAIL):
        if (row.get('label')!=label or row.get('feet')!=list(feet)
            or not re.fullmatch(r'[a-z0-9_]+',row.get('floor',''))
            or type(row.get('steps_from_previous')) is not int
            or not 0<row['steps_from_previous']<=300):
            raise ValueError('Bad Stormlee trail witness for '+label)
    return rows


def emit(rows,fn,select,ns):
    call=lambda name:f'function {ns}:stormlee_trail/{name}'
    def say(text,color='gray'):
        return select({'text':text,'color':color})
    def stand(feet,radius):
        x,y,z=feet
        return f'entity @s[x={x+.5},y={y+.1},z={z+.5},distance=..{radius},nbt={{OnGround:1b}}]'
    scope=[
        'execute unless score #armed owdsc_gate matches 1 run return 0',
        'execute unless score #armed owca_gate matches 1 run return 0',
        'execute unless dimension minecraft:overworld run return 0',
        'execute unless entity @s[type=minecraft:player,gamemode=adventure,scores={owz_realm=2}] run return 0',
    ]
    fn('stormlee_trail/menu',*scope,f'scoreboard players add @s {SCORE} 0',
       f'execute if score @s {SCORE} matches 0 run return run '+call('start'),
       *(f'execute if score @s {SCORE} matches {i} run return run '+call(f'direction/{i}')
         for i in range(1,len(rows)+1)),
       say('First Hunt Trail complete. You reached the Rushwater entrance.','green'))
    fn('stormlee_trail/start',
       f'execute unless {stand(HOME,2.5)} run return run '+say('Start this walking trail at the Stormlee arrival pad (672, 79, 290).','yellow'),
       'execute unless function origins_canonical_arrival:pad/zapdos run return run '+
       say('Stormlee is not ready for departures.','yellow'),
       f'scoreboard players set @s {SCORE} 1',call('direction/1'))
    advance=[]
    for i,(row,(_,_,hint)) in enumerate(zip(rows,TRAIL),1):
        x,y,z=row['feet']
        fn(f'stormlee_trail/direction/{i}',say(f'First Hunt Trail {i}/{len(rows)} · {row["label"]}','aqua'),
           say(hint),say(f'Feet: {x}, {y}, {z} · {row["steps_from_previous"]} dry steps from the prior stop.'))
        fn(f'stormlee_trail/check/{i}',
           f'execute unless loaded {x} {y-1} {z} run return 0',
           f'execute unless block {x} {y-1} {z} minecraft:{row["floor"]} run return 0',
           f'execute unless block {x} {y} {z} minecraft:air run return 0',
           f'execute unless block {x} {y+1} {z} minecraft:air run return 0','return 1')
        advance.append(f'execute if score @s {SCORE} matches {i} if {stand(row["feet"],.65)} '
                       f'if {call(f"check/{i}")} run return run '+call(f'visited/{i}'))
        fn(f'stormlee_trail/visited/{i}', f'scoreboard players set @s {SCORE} {i+1}',
           say('Reached '+row['label']+'.','green'),
           call(f'direction/{i+1}') if i<len(rows) else say('First Hunt Trail complete: Rushwater Flats.','green'))
    fn('stormlee_trail/advance',*scope,*advance)
