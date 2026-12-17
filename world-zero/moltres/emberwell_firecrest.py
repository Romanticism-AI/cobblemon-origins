"""An offline sanctuary wall relief, independent from Emberwell arrival ownership."""
from hashlib import sha256
from math import floor

from emberwell_court import ENTRY, OLD, PAD, SIDE, WELL
from freight_and_outwash import job_for
from moltres.ashford_channel import independent_walk
from sparse_world import bounded_read, parse_job, parse_masks, strict

JOB='ember_firecrest'
COURT_SHA='96cf8428a132950d3e8b8f07fb23d5be70af81899ed8d6f52aff1d09d690fdaf'
PROOF_SHA='c449bd9c0d14280810a3f05a05dfcda0c863ed5ce837093f1d076f31033b8db0'
# Single depth, hooked beak facing east, split dark tail and flared feather tips.
# Materials are baked wall tiles, not lit, falling, ore or encounter blocks.
PALETTE={'#':'blackstone','c':'copper_block','t':'terracotta','g':'yellow_terracotta'}
ROWS={
    115:'.......g.....',
    114:'c#....gg...#c',
    113:'##c...tgg.c##',
    112:'.#tc.gtg.ct#.',
    111:'.##tctgtct##.',
    110:'..##ttgtt##..',
    109:'...###g###...',
    108:'...#.#t#.#...',
    107:'...#.ttt.#...',
    106:'.....#.#.....',
}
HEAD=(-895,114,692)
VIEWS={'head':HEAD,'left_quill':(-902,114,692),'right_quill':(-890,114,692)}
OBSERVERS=(PAD,(-896,104,681))


def sculpture():
    return {(PAD[0]+i-6,y,692):PALETTE[mat] for y,row in ROWS.items()
            for i,mat in enumerate(row) if mat!='.'}


def ray_clear(world,feet,t):
    a=(feet[0]+.5,feet[1]+1.62,feet[2]+.5)
    b=tuple(n+.5 for n in t)
    return all(at==t or at not in world for at in
               (tuple(floor(u+(v-u)*i/256) for u,v in zip(a,b)) for i in range(1,256)))


def compose(mask,court,proof,prior):
    raw_court=bounded_read(court)
    raw_proof=bounded_read(proof)
    if (sha256(raw_court).hexdigest(),sha256(raw_proof).hexdigest())!=(COURT_SHA,PROOF_SHA):
        raise ValueError('Firecrest requires the exact reviewed Emberwell court and unchanged arrival')
    doc=strict(raw_proof)
    if tuple(doc['arrival'])!=PAD or tuple(doc['dry_well'])!=WELL:
        raise ValueError('Firecrest camera orientation must be reviewed again')
    local={p:m for p,m in prior.items() if -920<=p[0]<=-870 and 605<=p[2]<=698}
    blocks=sculpture()
    cols={(x,z) for x,y,z in blocks}
    if cols&{(x,z) for x,y,z in local}:
        raise ValueError('Firecrest relief overlaps an older court column')
    # The new tiles use the old broken wall frame as fixings, never a floating panel.
    fixed={p for p in blocks if (p[0],p[1],p[2]-1) in local}
    connected=set(fixed)
    wave=list(fixed)
    for x,y,z in wave:
        for p in ((x-1,y,z),(x+1,y,z),(x,y-1,z),(x,y+1,z)):
            if p in blocks and p not in connected:
                connected.add(p)
                wave.append(p)
    if len(fixed)<5 or connected!=blocks.keys():
        raise ValueError(('Firecrest is not a bonded single relief',len(fixed), sorted(blocks.keys()-connected)))
    merged=local|blocks
    before=independent_walk(local,PAD,OLD,[ENTRY,SIDE,WELL])
    after=independent_walk(merged,PAD,OLD,[ENTRY,SIDE,WELL])
    if before!=after:
        raise ValueError('Firecrest changes the designated court access, headroom or walk graph')
    for feet in OBSERVERS:
        x,y,z=feet
        if (x,y-1,z) not in local or any((x,y+i,z) in local for i in (0,1)):
            raise ValueError(('Firecrest observer lacks reviewed support',feet))
        for label,target in VIEWS.items():
            if target not in blocks or not ray_clear(merged,feet,target):
                raise ValueError(('Firecrest lost an identifying silhouette feature',feet,label))
    raw=bounded_read(mask)
    digest=sha256(raw).hexdigest()
    job=job_for('moltres',JOB,blocks,raw)
    parse_job(job,digest,parse_masks(strict(raw)))
    return job,dict(job=JOB,blocks=len(blocks),new_columns=len(cols),wall_contacts=len(fixed),
                    exact_arrival=PAD,eye_witnesses=OBSERVERS,silhouette=VIEWS,
                    unchanged_reachable_cells=after['reachable_foot_cells'],mutates_runtime=False)
