"""A walkable Ember rim survey gantry, independent of hunt and ore authority."""
from hashlib import sha256
from collections import deque,defaultdict

import sparse_world as sparse
from moltres import ashford_ember_scrape as ember

JOB='scoria_gantry'
SCORIA='d83bbc99bfaff569f57d3f9f8d41ff912204d445e5fb32f8ea6b1681b4d87b7e'
EMBER='ee53d7f726ab8585664bbbf2daf9912f6958889a354bd6f93ebc2bf0f9d42a0d'
DESK=(-985,95,624)
HUNT=(-1009,87,614)
DRY_FAN=(-968,91,675)
HOST=(-967,91,675)
ASHFORD=(-1042,106,592)
ENTRIES=((-995,91,625),(-995,92,626))
NEAR=((1,0),(-1,0),(0,1),(0,-1))


def structure():
    floors={}
    # A staggered two-lane access ramp becomes a proper survey apron rather
    # than a single thread. Calcite marks the accessible center direction.
    for x in range(-994,-988):
        for z in (625,626):
            floors[x,z]=92+(x+994)//2
    for x in range(-989,-981):
        for z in range(622,627):
            if (x,z) not in ((-989,622),(-982,622)):
                floors[x,z]=95
    walls={}
    for x,z in floors:
        for dx,dz in NEAR:
            p=x+dx,z+dz
            if p in floors or p in ((-995,625),(-995,626)):
                continue
            walls[p]=max(walls.get(p,0),floors[x,z])
    blocks={}
    for (x,z),h in floors.items():
        for y in range(h-7,h):
            blocks[x,y,z]=('calcite' if y==h-1 and (z==625 or (x==-985 and z<=625)) else
                           'polished_tuff' if y==h-1 else
                           'terracotta' if y==h-2 else 'basalt')
    for (x,z),h in walls.items():
        for y in range(h-7,h+2):
            blocks[x,y,z]='blackstone' if y==h+1 else 'basalt'
    # The protruding paired lanterns point back toward Ember, while the
    # southern line of copper-brown parapet bands faces the Dry Fan.
    for x,z in ((-991,624),(-986,627),(-983,627)):
        h=walls[x,z]
        blocks[x,h+2,z]='sea_lantern'
        blocks[x,h+3,z]='blackstone'
    for x in (-989,-987,-985,-984):
        h=walls[x,627]
        blocks[x,h,627]='yellow_terracotta'
    return blocks,floors


def distances(blocks,start,blocked=()):
    levels=defaultdict(list)
    for x,y,z in blocks:
        if (x,y+1,z) not in blocks and (x,y+2,z) not in blocks and (x,z) not in blocked:
            levels[x,z].append(y+1)
    if start[1] not in levels[start[0],start[2]]:
        raise ValueError(f'Missing walkable survey starting point: {start}')
    todo=deque([start]);seen={start:0}
    while todo:
        x,y,z=todo.popleft()
        for a,b in NEAR:
            v,w=x+a,z+b
            for h in levels[v,w]:
                next_step=(v,h,w)
                if next_step in seen or abs(y-h)>1 or h>y and (x,y+2,z) in blocks or h<y and (v,h+2,w) in blocks:
                    continue
                seen[next_step]=seen[x,y,z]+1
                todo.append(next_step)
    return seen


def compose(mask,scoria,ember_job,prior):
    if sha256(scoria.read_bytes()).hexdigest()!=SCORIA or sha256(ember_job.read_bytes()).hexdigest()!=EMBER:
        raise ValueError('Survey gantry expects the exact reviewed Scoria and Ember geometry')
    add,floors=structure()
    area={p:m for p,m in prior.items() if -1117<=p[0]<=-931 and 574<=p[2]<=717}
    columns={(x,z) for x,y,z in add}
    if any((x,z) in columns for x,y,z in area):
        raise ValueError('Survey gantry would change an owned column')
    if HOST in area or any((x,y,z) in add for x,y,z in (HOST,DRY_FAN)):
        raise ValueError('Survey gantry would change an ore position or the approved air host')
    # Also test the ore's intended obstructed geometry without placing it.
    with_host=area|add|{HOST:'copper_ore'}
    old=distances(area,HUNT)
    now=distances(with_host,HUNT)
    if not all(p in old for p in (*ENTRIES,DRY_FAN,ASHFORD)):
        raise ValueError('A reviewed start or existing hunt-to-resource route is missing')
    if not all(p in now for p in (*ENTRIES,DRY_FAN,ASHFORD,DESK)):
        raise ValueError('Survey landmark or existing retreat is not reachable')
    # Each mouth remains independently usable, with the other physically
    # blocked, and no route implies that a live realm/ore pack is active.
    lengths=[]
    for i in range(2):
        x,y,z=ENTRIES[i]
        trip=distances(with_host,DESK,{(x,z)})
        if HUNT not in trip or DRY_FAN not in trip or ASHFORD not in trip:
            raise ValueError('Survey gantry is not a two-entry optional loop')
        lengths.append(trip[HUNT])
    after=distances(with_host,DESK)
    if any((x,h,z) not in after for (x,z),h in floors.items()):
        raise ValueError('Some survey deck surfaces are inaccessible')
    raw=sparse.bounded_read(mask);digest=sha256(raw).hexdigest()
    masks=sparse.parse_masks(sparse.strict(raw))
    job=ember.sparse_job(add,digest,masks)
    job['job_id']=JOB
    sparse.parse_job(job,digest,masks)
    return job,dict(job=JOB,name='Cinder Survey Gantry',feet=DESK,entries=ENTRIES,blocks=len(add),
                    dry_columns=len(columns),usable_deck_cells=len(floors),
                    retreat_to_hunt_with_either_mouth_blocked=lengths,hunt_steps=after[HUNT],
                    dry_fan_copper_stance=DRY_FAN,dry_fan_steps=after[DRY_FAN],ashford_steps=after[ASHFORD],
                    geometry_only=True,host_simulated_for_path_audit=True)
