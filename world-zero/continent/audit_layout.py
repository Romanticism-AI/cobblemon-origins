"""Measure irregular territory and travel contracts. Never generates blocks or grants access."""
from argparse import ArgumentParser
from collections import defaultdict, deque
from heapq import heappop, heappush
import gzip
import json
from math import isfinite, hypot
from pathlib import Path
import re

REALMS = ('Articuno','Zapdos','Moltres')
SCHEMA = 'origins.continent.layout-audit.v1'
HEX = re.compile(r'[0-9a-fA-F]{4}\Z')
LAND_ROLES = {*REALMS,'Neutral'}
EXPECTED_LEVELS = {3,6,10}


def block_count(rows):
    return sum(x.bit_count() for x in rows)


def check_row(entry):
    cx,cz,encoded=entry['cx'],entry['cz'],entry['rows']
    if type(cx) is not int or type(cz) is not int or abs(cx)>1_000_000 or abs(cz)>1_000_000:
        raise ValueError('Chunk coordinates must be bounded signed integers')
    if not isinstance(encoded,list) or len(encoded)!=16 or any(not isinstance(x,str) or not HEX.fullmatch(x) for x in encoded):
        raise ValueError('Expected sixteen four-hex row masks, bit 0 is local X=0')
    rows=tuple(int(x,16) for x in encoded)
    if not any(rows):
        raise ValueError('Empty chunks must be omitted')
    return (cx,cz),rows


def touches(a,b,dx,dz):
    if dx==1:return any((ra&0x8000) and (rb&1) for ra,rb in zip(a,b))
    if dx==-1:return touches(b,a,1,0)
    if dz==1:return bool(a[-1]&b[0])
    if dz==-1:return touches(b,a,0,1)
    return False


def measure_mask(raw):
    chunks={}
    for entry in raw:
        p,rows=check_row(entry)
        if p in chunks:raise ValueError(f'Duplicate chunk: {p}')
        chunks[p]=rows
    if not chunks:raise ValueError('No territorial mask')
    x0=z0=float('inf')
    x1=z1=-float('inf')
    for (cx,cz),rows in chunks.items():
        for rz,row in enumerate(rows):
            if not row: continue
            left=cx*16+(row&-row).bit_length()-1
            right=cx*16+row.bit_length()-1
            vz=cz*16+rz
            x0,x1,z0,z1=min(x0,left),max(x1,right),min(z0,vz),max(z1,vz)
    dx,dz=x1-x0+1,z1-z0+1
    area=sum(block_count(rows) for rows in chunks.values())
    # Chunk graph here certifies shared sides between records, never claims
    # individual terrain-cell connectivity within an unsurveyed chunk.
    pending=set(chunks)
    components=[]
    while pending:
        node=pending.pop()
        frontier=deque([node])
        volume=block_count(chunks[node])
        while frontier:
            x,z=frontier.popleft()
            for sx,sz in ((1,0),(-1,0),(0,1),(0,-1)):
                near=(x+sx,z+sz)
                if near in pending and touches(chunks[x,z],chunks[near],sx,sz):
                    pending.remove(near);frontier.append(near)
                    volume+=block_count(chunks[near])
        components.append(volume)
    return chunks,{'cells':area,'chunks':len(chunks),'bounds':[x0,z0,x1,z1],
                   'envelope_fill':round(area/(dx*dz),5),
                   'shared_chunk_edge_components':len(components),
                   'largest_shared_component_ratio':round(max(components)/area,5)}


def get_paths(graph,start):
    distance={start:0.0}
    pq=[(0.0,start)]
    while pq:
        cost,u=heappop(pq)
        if cost!=distance[u]:continue
        for v,w in graph[u]:
            nxt=cost+w
            if nxt<distance.get(v,float('inf')):
                distance[v]=nxt;heappush(pq,(nxt,v))
    return distance


def route_metrics(route,specs,masks):
    nodes={}
    kinds={'sanctuary','dungeon','junction','shelter','settlement'}
    for item in route['nodes']:
        k=item['id']
        if k in nodes or item['kind'] not in kinds or item['realm'] not in LAND_ROLES:
            raise ValueError(f'Invalid or repeated road node: {k}')
        if len(item['xz'])!=2 or any(type(i) is not int for i in item['xz']):
            raise ValueError(f'Bad road node coordinates: {k}')
        x,z=item['xz']
        source=masks[item['realm']]
        rows=source.get((x//16,z//16),())
        if not rows or not rows[z%16] & (1<<(x%16)):
            raise ValueError(f'Road node {k} is outside its realm’s owned cell')
        nodes[k]=item
    graph=defaultdict(list)
    per_realm_edges=defaultdict(int)
    used=set()
    for edge in route['edges']:
        a,b=edge['a'],edge['b']
        pair=frozenset((a,b))
        path=edge['steps']
        if a==b or pair in used or a not in nodes or b not in nodes or not isinstance(path,(int,float)) or not isfinite(path):
            raise ValueError(f'Invalid or repeated route edge: {a} {b}')
        used.add(pair)
        p0,p1=nodes[a]['xz'],nodes[b]['xz']
        baseline=hypot(p0[0]-p1[0],p0[1]-p1[1])
        if path<max(1,baseline-0.001) or path>5*max(4,baseline):
            raise ValueError(f'Route length implausible versus straight-line geometry: {a} {b}')
        graph[a].append((b,path));graph[b].append((a,path))
        if nodes[a]['realm']==nodes[b]['realm']:
            per_realm_edges[nodes[a]['realm']]+=1
    result={}
    for realm,s in specs.items():
        start=s['start']
        if nodes.get(start,{}).get('realm')!=realm or nodes[start]['kind']!='sanctuary':
            raise ValueError(f'{realm}: arrival must be a same-realm sanctuary')
        internal={n:[(v,cost) for v,cost in graph[n] if nodes[v]['realm']==realm] for n in nodes if nodes[n]['realm']==realm}
        d=get_paths(internal,start)
        distances={}
        seen_milestones=set()
        if set(map(int,s['milestones']))!=EXPECTED_LEVELS:
            raise ValueError(f'{realm}: exactly levels 3, 6 and 10 required')
        for level in sorted(EXPECTED_LEVELS):
            node=s['milestones'][str(level)]
            if node not in d or nodes[node]['kind']!='dungeon' or node in seen_milestones:
                raise ValueError(f'{realm}: milestone {level} dungeon must be reachable inside the realm')
            seen_milestones.add(node)
            distances[level]=round(d[node],1)
        if not distances[3]<distances[6]<distances[10]:
            raise ValueError(f'{realm}: milestones must deepen the journey')
        result[realm]={'modeled_shortest_steps':distances,'internal_edges':per_realm_edges[realm],
                        'source':'topology_contract_not_player_traversal'}
    big=get_paths(graph,next(iter(specs.values()))['start'])
    if any(s['start'] not in big for s in specs.values()):
        raise ValueError('Realm road networks must connect through the proposed world graph')
    return result


def audit(doc):
    if doc.get('schema')!=SCHEMA or doc.get('status') not in ('trial','design_proposal'):
        raise ValueError('Projected layout only; runtime status must be explicit and inactive')
    specs=doc['realms']
    if set(specs)!=set(REALMS):
        raise ValueError('Layout audit requires exactly three realms')
    all_masks={}
    measured={}
    by_chunk=defaultdict(lambda: [0]*16)
    for realm,data in {**specs,'Neutral':doc['neutral']}.items():
        all_masks[realm],m=measure_mask(data['chunks'])
        if realm in REALMS:measured[realm]=m
        for p,rows in all_masks[realm].items():
            if any(a&b for a,b in zip(rows,by_chunk[p])):
                raise ValueError(f'Ownership overlap in chunk {p} for {realm}')
            by_chunk[p]=[a|b for a,b in zip(rows,by_chunk[p])]
    routes=route_metrics(doc['route_graph'],specs,all_masks)
    area_ratio=max(x['cells'] for x in measured.values())/min(x['cells'] for x in measured.values())
    distance_parity={}
    for level in sorted(EXPECTED_LEVELS):
        choices=[r['modeled_shortest_steps'][level] for r in routes.values()]
        distance_parity[level]=round(max(choices)/min(choices),5)
    failures=[]
    if area_ratio>1.25:failures.append('Owned-area parity exceeds 25% between smallest and largest realms.')
    if any(m['envelope_fill']>.77 for m in measured.values()):failures.append('A realm occupies more than 77% of its enclosing rectangle.')
    if any(m['largest_shared_component_ratio']<.98 for m in measured.values()):failures.append('A realm is split across substantial disconnected chunk components.')
    if any(v>1.30 for v in distance_parity.values()):failures.append('Comparable milestone travel differs by more than 30%.')
    if any(r['modeled_shortest_steps'][10]<3000 for r in routes.values()):failures.append('A final milestone is closer than 3,000 modeled steps from its sanctuary.')
    return {'status':doc['status'],'owned_area_ratio':round(area_ratio,5),'modeled_distance_parity':distance_parity,
            'territory':measured,'route':routes,'design_warnings':failures,'generated_blocks':0,
            'player_route_verified':False,'runtime_realms_enabled':[]}

def sample_polyline(vertices):
    previous=None
    for (x,z),(xx,zz) in zip(vertices,vertices[1:]):
        samples=max(1,abs(xx-x),abs(zz-z))
        for i in range(samples+1):
            cell=(round(x+(xx-x)*i/samples),round(z+(zz-z)*i/samples))
            if cell!=previous:
                yield cell
            previous=cell


def owns(chunks,x,z):
    rows=chunks.get((x//16,z//16))
    return rows is not None and bool(rows[z%16]&(1<<(x%16)))


def audit_sparse(plan,mask):
    if (plan.get('schema')!='origins.world-zero.continental-plan.v1' or
            plan.get('status')!='reserve_only_not_a_built_or_playable_continent' or
            mask.get('schema')!='origins.world-zero.sparse-mask.v1' or mask.get('chunk_size')!=16):
        raise ValueError('Expected inactive continental plan and sparse mask v1')
    ids=tuple(r.lower() for r in REALMS)
    if set(plan['realms'])!=set(ids) or set(mask['realms'])!=set(ids):
        raise ValueError('Expected exactly the same three homeland masks and route contracts')
    measured={}
    by_chunk={}
    warnings=[]
    for r in ids:
        rows, q=measure_mask(mask['realms'][r]['chunks'])
        source=plan['realms'][r]
        if q['cells'] != source['exact_reserved_columns']:
            raise ValueError(f'{r}: claimed land does not match exact bitmask area')
        if q['envelope_fill']>.77:
            warnings.append(f'{r}: enclosing rectangle mostly filled.')
        if q['largest_shared_component_ratio']<.98:
            warnings.append(f'{r}: substantial disconnected mask components.')
        for cell,rs in rows.items():
            if cell in by_chunk and any(a&b for a,b in zip(rs,by_chunk[cell])):
                raise ValueError(f'{r}: cross-realm ownership overlap in chunk {cell}')
            by_chunk[cell]=tuple(a|b for a,b in zip(rs,by_chunk[cell])) if cell in by_chunk else rs
        milestones={m['level']:m for m in source['milestones']}
        if set(milestones)!={1,3,6,10}:
            raise ValueError(f'{r}: exactly four ordered macro footholds expected')
        coords={tuple(m['feet'][::2]):m['level'] for m in milestones.values()}
        graph=defaultdict(list); roads=[]
        for spec in [*source['required'],*source['optional']]:
            points=spec['vertices']
            if len(points)<2 or any(len(v)!=2 or any(type(i) is not int for i in v) for v in points):
                raise ValueError(f'{r}: malformed polyline {spec["id"]}')
            first,last=tuple(points[0]),tuple(points[-1])
            if first not in coords or last not in coords:
                raise ValueError(f'{r}: route does not follow the stated footprints')
            measured_length=sum(hypot(xx-x,zz-z) for (x,z),(xx,zz) in zip(points,points[1:]))
            if abs(measured_length-spec['track_blocks'])>1.1:
                raise ValueError(f'{r}: route duration basis differs from measured polyline')
            seconds=spec['modeled_walk_s']
            if not isinstance(seconds,(int,float)) or not isfinite(seconds) or seconds<=0:
                raise ValueError(f'{r}: invalid modeled time')
            outside=[(x,z) for x,z in sample_polyline(points) if not owns(rows,x,z)]
            if outside:
                warnings.append(f'{r}/{spec["id"]}: {len(outside)} sampled positions cross the realm mask.')
            roads.append({'id':spec['id'],'off_mask_samples':len(outside),'first_unowned':outside[0] if outside else None,
                          'length_blocks':round(measured_length,1),'walk_seconds':seconds})
            graph[coords[first]].append((coords[last],seconds))
            graph[coords[last]].append((coords[first],seconds))
        modeled=get_paths(graph,1)
        if not {3,6,10}.issubset(modeled):
            raise ValueError(f'{r}: disconnected milestone itineraries')
        required=[milestones[m]['cumulative_walk_s'] for m in (3,6,10)]
        if any(a>=b for a,b in zip(required,required[1:])):
            raise ValueError(f'{r}: milestones are not progressively farther')
        q.update({'required_walk_s':dict(zip((3,6,10),required)),
                  'shortest_with_optional_walk_s':{k:round(modeled[k],1) for k in (3,6,10)},
                  'roads':roads})
        measured[r]=q
    area=max(q['cells'] for q in measured.values())/min(q['cells'] for q in measured.values())
    parity={n:round(max(q['required_walk_s'][n] for q in measured.values())/
                      min(q['required_walk_s'][n] for q in measured.values()),5) for n in (3,6,10)}
    if area>1.25:warnings.append('Realm territory parity exceeds 25%.')
    if any(r>1.30 for r in parity.values()):warnings.append('Comparable milestone travel exceeds 30% variance.')
    if any(q['required_walk_s'][10]<900 for q in measured.values()):
        warnings.append('At least one required capstone route is modeled under 15 minutes.')
    return {'status':plan['status'],'territory':measured,'owned_area_ratio':round(area,5),
            'required_walk_time_parity':parity,'design_warnings':warnings,
            'generated_blocks':0,'player_route_verified':False,'runtime_realms_enabled':[]}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('layout',type=Path);p.add_argument('--output',type=Path);p.add_argument('--sparse-mask',type=Path)
    a=p.parse_args()
    source=json.loads(a.layout.read_text())
    if a.sparse_mask:
        opener=gzip.open if a.sparse_mask.suffix=='.gz' else open
        with opener(a.sparse_mask,'rt',encoding='utf-8') as f:
            report=audit_sparse(source,json.load(f))
    else:
        report=audit(source)
    data=json.dumps(report,indent=2,ensure_ascii=False)+'\n'
    if a.output:a.output.write_text(data,encoding='utf-8')
    else:print(data,end='')
