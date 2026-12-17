"""Private authored volcanic collapse beside the preserved Ashen Crown mouth."""
from hashlib import sha256
from math import atan2, degrees, floor, hypot

from freight_and_outwash import job_for, vox_walk
from moltres.ashford_channel import independent_walk
from sparse_world import bounded_read, parse_job, parse_masks, strict

JOB = 'crown_collapse'
SOURCE = 'f5fc6643384b52db4c73a3fdca46068ef43262f1faf9d970df6f892678af8718'
PROOF = '14f347f164f0d43a47c2ed7117b3f36e49993674a654767351e42d2c39dbd6ca'
WAYPOINT = (90,158,2150)
OLD_FRONT = (106,161,2144)
FRONT = (107,161,2144)
OLD_RIM = (104,165,2160)
RIM = (105,165,2160)

# Hand-cut cross-sections of one fallen roof plate. The high end stopped
# beside the entry; its outer surface rolled down into the collapsed runout.
# Each tuple is a row of actual X heights, not a mirrored ring or noise pass.
SECTIONS = {
    2146:(109,(165,167,169,170,171,169,166,163,159,155)),
    2147:(108,(164,166,169,172,175,175,173,170,166,162,158,155,151)),
    2148:(108,(164,167,170,173,176,176,174,170,167,163,159,155,152,149)),
    2149:(108,(163,165,169,172,174,174,172,170,166,162,158,154,151,148)),
    2150:(108,(162,164,166,169,171,171,170,168,165,161,157,154,150,148)),
    2151:(109,(163,165,167,169,169,168,166,163,160,157,153,150,148)),
    2152:(109,(163,165,166,167,167,166,164,162,160,157,154,151,149)),
    2153:(110,(164,165,165,165,164,163,162,161,158,156,153,150,148)),
    2154:(110,(158,160,162,163,164,163,161,159,157,154,151,148)),
    2155:(110,(156,158,160,161,161,160,158,155,153,150,148)),
    2156:(111,(154,156,158,159,158,156,154,152,149,147)),
    2157:(112,(153,155,156,157,156,154,152,149,147)),
    2158:(113,(152,153,154,154,152,150,147)),
}
# Irregular hinged cooling seams on the solid slope. Obsidian is a cooled
# fracture face, not a reward-bearing vein. Tuff below is lithified ash.
FRACTURE = (
    (108,2147,161,164),(108,2148,161,164),(108,2149,159,162),
    (109,2146,162,165),(110,2146,164,167),(111,2146,166,169),
    (112,2146,168,170),(113,2146,168,171),(114,2146,167,169),
    (109,2150,160,162),(110,2151,162,164),(112,2152,164,166),
)
CUES = (
    ('crest_spall',(100,162,2150),(108,161,2148),'obsidian'),
    ('entry_hinge',OLD_FRONT,(109,164,2146),'obsidian'),
)


def sculpture():
    mass={}
    for z,(left,heights) in SECTIONS.items():
        for i,top in enumerate(heights):
            x=left+i
            base=144 + (z-2146)//5 - min(2,i//6)
            band=151+(x-109)//4-(z-2147)//4
            for y in range(base,top+1):
                m='basalt'
                if y<=149:
                    m='blackstone'
                if band-1<=y<=band:
                    m='tuff' if y==band or x<=115 else 'terracotta'
                elif y==band+1 and x<118:
                    m='polished_tuff'
                if y==top and x>=115:
                    m='smooth_basalt' if top>=157 else 'tuff'
                mass[x,y,z]=m
    for x,z,bottom,top in FRACTURE:
        for y in range(bottom,top+1):
            if (x,y,z) not in mass:
                raise ValueError('Cooling seam must be embedded in the actual slab')
            mass[x,y,z]='obsidian'
    return mass


def first_eye_hit(world,feet,target):
    a=(feet[0]+.5,feet[1]+1.62,feet[2]+.5)
    b=tuple(v+.5 for v in target)
    for i in range(1,1001):
        p=tuple(floor(u+(v-u)*i/1000) for u,v in zip(a,b))
        if p in world:
            return p,world[p]
    return None


def verify(prior,doc):
    local={p:m for p,m in prior.items() if 64<=p[0]<=226 and 2095<=p[2]<=2196}
    new=sculpture()
    columns={(x,z) for x,_,z in new}
    if columns & {(x,z) for x,_,z in local}:
        raise ValueError('Ashen Crown collapse intersects a previously authored column')
    contacts=sum(any((x+u,y,z+v) in local for u,v in ((-1,0),(1,0),(0,-1),(0,1)))
                 for x,y,z in new)
    if contacts<45:
        raise ValueError('Collapsed roof floats rather than attaching to the old volcanic strata')
    composed=local|new
    before=vox_walk(local,WAYPOINT)
    after=vox_walk(composed,WAYPOINT)
    if before!=after:
        raise ValueError(f'Collapse changes walking or route distances ({len(before)}->{len(after)})')
    stations=[tuple(p) for p in doc['anchors'].values()]
    for a,b in ((WAYPOINT,FRONT),(FRONT,RIM),(RIM,FRONT)):
        witnesses=[OLD_FRONT,OLD_RIM,*stations]
        if independent_walk(local,a,b,witnesses)!=independent_walk(composed,a,b,witnesses):
            raise ValueError('Ashen Crown original reaches or foot clearance changed')
    lanes=(doc['main_route'],doc['return_route'],*doc['room_return_spurs'])
    protected={(x+dx,y+h,z+dz) for lane in lanes for x,y,z in lane
               for dx,dz in ((0,0),(-1,0),(1,0),(0,-1),(0,1)) for h in range(4)}
    if protected & new.keys():
        raise ValueError('Collapsed rock intrudes on the authored canonical lanes or adjacent headroom')
    rays=[]
    for label,feet,target,material in CUES:
        if feet not in before or new.get(target)!=material or first_eye_hit(composed,feet,target)!=(target,material):
            raise ValueError(f'Summit cue occluded: {label} {first_eye_hit(composed,feet,target)}')
        dx,dz=target[0]-feet[0],target[2]-feet[2]
        rays.append(dict(id=label,feet=feet,target=target,first_hit=material,
                         degrees_from_east=degrees(atan2(dz,dx)),
                         degrees_above_level=degrees(atan2(target[1]-feet[1]-1.12,hypot(dx,dz)))))
    return new,dict(job=JOB,blocks=len(new),columns=len(columns),bedrock_contacts=contacts,
                    unchanged_standable_route_cells=len(before),first_eye_rays=rays,
                    old_and_new_contacts=[OLD_FRONT,FRONT,OLD_RIM,RIM],
                    unchanged_role_stances=stations,no_existing_column_changed=True,canonical_body_envelope_unchanged=True,
                    fluids_or_heat=False,mutates_runtime=False,client_visual_approval=False)


def compose(mask,source,proof,prior):
    a,b=bounded_read(source),bounded_read(proof)
    if (sha256(a).hexdigest(),sha256(b).hexdigest())!=(SOURCE,PROOF):
        raise ValueError('Require the exact Ashen Crown L10 sparse job and associated original proof')
    new,summary=verify(prior,strict(b))
    raw=bounded_read(mask)
    job=job_for('moltres',JOB,new,raw)
    parse_job(job,sha256(raw).hexdigest(),parse_masks(strict(raw)))
    return job,summary
