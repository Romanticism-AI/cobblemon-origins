"""Author the optional Dove Gully western windbreak, from sealed sparse source, not a save."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
from math import exp, hypot, pi, sin
from pathlib import Path
import json

from dove_gully_native_join import need, reconstruct, stance_graph, walk
from dove_gully_west_bank import CENTER, ROUTE_SHA, connected_columns, job_for, smooth, sparse, tops, trace

BANK_SHA = 'b7d04dcdb9a8c08dbaeabe679c89d93ce83545fa63cfecef5a98918840b72b2a'
RED_SHA = 'c0e36d7fb0f100521eb0e0478a011631943aff75dc7f48f58e3937d3f7b102ae'
# Road ties defined by the Ash Crease survey. These are signed road stances,
# not the new bank interface; witnessing a bank rim alone is not sufficient.
ROAD_N = (-1586, 95, 872)
ROAD_S = (-1594, 95, 884)
SITE_XZ = (-1710, 876)
CAP = 5500
CHECK_OFFSETS = (-78, -48, -22, 0, 22, 64, 96)
SHAS = {'ashford_gate': '7d33a452487fc6e1848d8e07e2e45485a1a75a1780050b0f3281a9143331a082',
 'channel_knee': '1da228106b96837ee9a0d7d7dfce75a0a268ab05f2a628a33bcc05ab27a0c432',
 'cinderline_lanes': '2b266e5ff7d5d1a9ec2a5d293bddf0aaa3a4462e6ce73f3d4edbd27a2d8d4ddf',
 'dove_gully': '439a738dee793302fe8cc3c544650cf55f0c9245dfcbcdd099424e4f551f7595',
 'quarry_apron': '6f80195530750fe494e68da13ac5580737aa9def1f2db10a651e1a966e440359',
 'redwash_gate': '5cca5bc6d251a64409a14a16760c413a9a1b9f2764c64b76e72d128627e88b5b',
 'saddle_works': '8183ba4736bfd0c06fe8a9cedd582a8502492d04fd78e7ec57467cf0ab8c694c',
 'slag_fan': '5b96288204d2a27c8e6184a060461862301b9a2cd95993986aa3c3aa1180c680',
 'strata_cut': '03c80a9ef1056dff9184e4d458524f2e5b1f17ac0bb80fccf0e078eb32da5219',
 'survey_shelf': 'fd115e1b467ab34f153027e491e4f049218c2191a919eb0d477cb2d26e3c59ef',
 'vent_bench': '59eb2675dcc3cb69995d7db8effe56d960e4f4298c18dc83d2b6798c38dcafcf',
 'wind_cut': '2e14a38623b4584dabb93ec0cb07a0a2bb06f66839dd591d9ea3608d3a5967d9'}


def pinned(path, expected):
    raw = sparse.bounded_read(path)
    need(sha256(raw).hexdigest() == expected, f'Unexpected bytes in {path.name}')
    return sparse.strict(raw)


def unpack(source, mask_sha, masks):
    _, chunks = sparse.parse_job(source, mask_sha, masks)
    need(all(chunk['realm']=='moltres' for chunk in source['chunks']), 'Wrong realm source')
    return {(c.cx*16+x,y,c.cz*16+z):m.removeprefix('minecraft:')
            for c in chunks for (x,y,z),m in c.cells.items()}


def sculpt(old):
    """Sweeping downwind trough, with a split erosion shoulder on its windward side."""
    surface = tops(old)
    edges = defaultdict(list)
    for (x, z), y in surface.items():
        if 799 <= z <= 936:
            edges[z].append(x)
    # Irregular at both ends, flattening into the old slope only on the seam.
    # The trough curves off the skyline rather than telegraphing a flat arena.
    controls = ((802, 5), (819, 17), (833, 25), (847, 40), (863, 41), (875, 48),
                (886, 45), (901, 38), (913, 27), (925, 18), (935, 7))
    new = {}
    for ((a, left), (b, right)) in zip(controls, controls[1:]):
        for z in range(a, b if b < controls[-1][0] else b+1):
            edge = min(edges[z])
            rim = surface[edge,z]
            u = (z-a)/(b-a)
            width = round(left+(right-left)*smooth(u))
            for d in range(1, width+1):
                x = edge-d
                # Degree of inheritance decays gradually near each real edge;
                # adjacent rows cannot acquire abrupt retaining walls from the join.
                floor = 111 + .06*(z-876)
                bed = 7*exp(-((z-876)/18)**2 - ((x+1710+(z-876)*.17)/14)**2)
                spine = 12*exp(-((x+1725+(z-872)*.24)/6.4)**2-((z-879)/27)**2)
                shoulder = 7*exp(-((x+1702)/12)**2-((z-902)/11)**2)
                ash = 1.05*sin(z/9+x/11) + .44*sin(z/4.3)
                raw = floor-bed+spine+shoulder+ash
                top = round(rim+(raw-rim)*smooth((d-1)/15))
                for y in range(top-9,top+1):
                    band = y + .09*(z-870) + .064*(x+1700) + .7*sin(x/12)
                    if y==top and bed>4 and spine<2:
                        m='terracotta' if bed>5.4 else 'tuff'
                    elif 110.95<=band<=112.35:
                        m='calcite'
                    elif band>=114 or band<=102:
                        m='basalt'
                    elif y>=top-3:
                        m='tuff'
                    else:
                        m='terracotta'
                    new[x,y,z] = m
    need(not any(q[::2] in surface for q in new),'Windbreak would rewrite inherited terrain')
    return new


def resolve_site(scene):
    top = tops(scene)
    x,z=SITE_XZ
    candidates=[]
    for dx in range(-4,5):
        for dz in range(-5,6):
            a,b=x+dx,z+dz
            if (a,b) not in top:
                continue
            y=top[a,b]+1
            pad={(a+i,y,b+j) for i in range(-2,3) for j in range(-2,3)
                 if abs(i)+abs(j)<4}
            if all(top.get((c,d))==h-1 for c,h,d in pad):
                candidates.append((hypot(dx,dz),a,y,b,pad))
    need(bool(candidates),'Downwind floor no longer offers a flat central footprint')
    _,x,y,z,pad=min(candidates,key=lambda row:row[:4])
    return (x,y,z),pad


def disjoint_retreats(scene, g, site, terrain):
    """Require exits through different shoulders, not adjacent edges of one notch."""
    steps=((-1,0),(1,0),(0,-1),(0,1))
    seam={(x,y,z) for (x,z),ys in g.items() if (x,z) not in terrain and
          any((x+dx,z+dz) in terrain for dx,dz in steps) for y in ys}
    permits={ROAD_N:{p for p in seam if p[2]<=866},
             ROAD_S:{p for p in seam if p[2]>=893}}
    blocks={target:seam-allowed for target,allowed in permits.items()}
    for a,b in ((ROAD_N,ROAD_S),(ROAD_S,ROAD_N)):
        prev,d = walk(scene,g,site,blocks[a])
        if a not in d:
            continue
        first=reconstruct(prev,a)
        alt, distances=walk(scene,g,site,blocks[b] | set(first[1:]))
        if b not in distances:
            continue
        second=reconstruct(alt,b)
        for path,against in ((first,second),(second,first)):
            bridge=next(p for p in path if p[::2] not in terrain)
            need(bridge in permits[path[-1]],'Path left the new claim at the wrong shoulder')
            _, inbound=walk(scene,g,path[-1],blocks[path[-1]] | set(against[1:]))
            need(inbound.get(site)==len(path)-1,'Retreat is not reciprocal at dry step grade')
        return first,second
    raise ValueError('One shoulder still serves both windbreak routes')


def build(mask, redwash, ashford, bank, out):
    raw = sparse.bounded_read(mask)
    mask_sha = sha256(raw).hexdigest()
    masks = sparse.parse_masks(sparse.strict(raw))
    read_job = lambda source: unpack(source, mask_sha, masks)
    wash=read_job(pinned(redwash,RED_SHA))
    route=pinned(ashford/'ashford-corridor-proof.json',ROUTE_SHA)
    need(set(SHAS)=={v['id'] for v in route['jobs']}, 'Incomplete source hash index')
    old = wash
    for name, digest in SHAS.items():
        cells = read_job(pinned(ashford/(name+'.json'),digest))
        need(not (cells.keys() & old.keys()), 'Repeated corridor voxel')
        old.update(cells)
    cells=read_job(pinned(bank,BANK_SHA))
    need(not (cells.keys() & old.keys()),'Repeated west bank voxel')
    old.update(cells)
    new=sculpt(old)
    new_tops=tops(new)
    need(3000<=len(new_tops)<=CAP and connected_columns(new_tops),f'Windbreak footprint is too small or disconnected: {len(new_tops)}, {connected_columns(new_tops)}')
    scene=old | new
    surface=tops(scene)
    site,pad=resolve_site(scene)
    need(all(q[::2] in new_tops for q in pad),'Survey footprint escaped the new trough')
    g, before = stance_graph(scene), stance_graph(old)
    for x,y,z in pad:
        need(y in g[(x,z)] and (x,y+2,z) not in scene,'Habitat lacks three-block clearance')
    need(all((x+i,z+j) in surface for i in range(-14,15) for j in range(-14,15)
             for x,_,z in (site,)), 'Near scenery still contains a hole')
    routes=disjoint_retreats(scene,g,site,new_tops)
    _,reach=walk(scene,g,site)
    reachable=sum(y+1 in g.get((x,z),()) and (x,y+1,z) in reach for (x,z),y in new_tops.items())
    need(reachable*100>=len(new_tops)*95,'Most new ground is not traversable')
    # Reject a back-door that makes the campaign road artificially shorter.
    main=list(map(tuple,route['main_route']))
    idx=main.index(CENTER)
    witnesses=[main[idx+off] for off in CHECK_OFFSETS]+[ROAD_N, ROAD_S]
    for p in witnesses:
        _, prior=walk(old,before,p)
        _, changed=walk(scene,g,p)
        need(all(prior.get(q)==changed.get(q) and q in prior for q in witnesses),
             'New terrain bypasses a signed road segment')
    # Document the two separate inherited-bank contacts. Interior rays measure
    # line of sight to authored relief, without claiming rendered visibility.
    views=[]
    for path in routes:
        entry=next(v for v in path if v[::2] not in new_tops)
        views.append(entry)
    x,y,z=site
    shell=[trace(scene,surface,(x+.5,y+1.62,z+.5), j*pi/6,0,38) for j in range(12)]
    contained=sum(hit is not None and gaps==0 for hit,_,gaps in shell)
    need(contained>=8,'Trough does not provide an enclosed sightline at player-eye height')
    job=job_for('moltres','dove_windbreak',new,raw)
    _,chunks=sparse.parse_job(job,mask_sha,masks)
    need(read_job(job)==new,'Serialized and decoded sparse terrain diverges')
    out.mkdir(exist_ok=False)
    output=out/'Dove-Gully-Windbreak-Sparse-Job.json'
    output.write_text(json.dumps(job,separators=(',',':'))+'\n')
    report=dict(schema='origins/dove-gully-windbreak/1', maskSHA256=mask_sha,
                jobSHA256=sha256(output.read_bytes()).hexdigest(),
                inheritedColumns=len(tops(old)), addedColumns=len(new_tops), addedBlocks=len(new),
                reachableAddedColumns=reachable, selectedChunks=len(chunks),
                signedRoadDistancesUnchanged=len(witnesses)**2,
                surveyFeet=site, threeBlockClearSurveyStances=sorted(pad),
                disjointReciprocalRetreats=routes, inheritedBankJoins=views,
                containedLocalRays=contained, eyeRays=shell,
                liveRuntime=False, spawnAuthority=False, clientVerified=False, install=False)
    (out/'Dove-Gully-Windbreak-Proof.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    return report


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('mask','redwash','ashford','bank','out'):
        p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args()
    result=build(a.mask,a.redwash,a.ashford,a.bank,a.out)
    print(json.dumps({k:result[k] for k in ('jobSHA256','addedColumns','reachableAddedColumns','containedLocalRays')}))
