"""Two capstone ritual contacts proposed for geometric review, not approved or live."""
from argparse import ArgumentParser
from collections import deque
from dataclasses import dataclass
from gzip import decompress
from itertools import product
import json
from math import dist
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/x) for x in ('platform','wildlife','qa','qa/gameplay')]
from rimecross_valley import MASK,digest,distances,floors,neighbors,pinned,read,req,write_packets,zip_item
from outwash_starter_habitats import voxels_between
import sparse_world as sparse
import whiteout_roost_l10 as whiteout
from whiteout_crosswind import COMMANDS as WHITEOUT_COMMANDS,FEATURES as WHITEOUT_PAIR
import thunderhead_array_l10 as thunderhead
from thunderhead_split_crown import OLD_RAYS as THUNDERHEAD_ENTRY_RAYS
from thunderhead_campaign_plan import rise_has_clearance
from moraine_seam import cross

HOST='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'


@dataclass(frozen=True)
class Layout:
    site:str
    name:str
    region:str
    region_coords:tuple
    host_region:str
    prior:str
    prior_region:str
    proof:str
    jobs:tuple
    guardian:tuple
    target:tuple
    target_material:str
    pads:tuple
    floor:str
    bounds:tuple


WHITEOUT=Layout('whiteout','Frost Offering Niche','region/r.-2.-5.mca',(-2,-5),
    '32001860b905d79e110b65f1815aa159920bb0128759546e129b70a3544307d5',
    'b787ca91ab11a6fddb438ea71f7307d6879ca7fa832988df5cd0a0fdd6e1a6c0',
    'f6efcbb6b1f53da375c1259e1b094f356529a84c51b8805ccf5aabf2b5092817',
    '53af2cf00e3904aa8d2d4823ebd813305c16ea498c060587ac611c6cd741062c',
    ('7563e36ddc34edc8cab97eead7137edb4c7175124d1eb4b5ecf0a2b963502051',
     'fc72133cab076ed6d3132593a8276a4d97bc66d094438e7c766e79a9daa6870c'),
    (-605,162,-2253),(-614,163,-2253),'blue_ice',((-611,162,-2254),(-611,162,-2252)),
    'polished_andesite',(-617,-613,-2255,-2251))
THUNDERHEAD=Layout('thunderhead','Storm Votive Drum','region/r.3.-2.mca',(3,-2),
    '50310239213132bb100774c72d2263262e3a62bf3e2db87bea4f5b51e38cb3a0',
    '992b9dd4293240e02878f2da1148b1650fb3086d6eeab02832577ace41ad1002',
    'b42a33b3335546020811185bc742ab8aeba3d43f31908ef469e53d31c076e230',
    'c3959864b00aa8c58aa249a477f169b4beda8d3fe1a561ae3f5c2cd4252b484a',
    ('ca076a661c89788f526bb9a7265171bf37518f5f44a963d943af635913182f24',),
    (1913,138,-918),(1916,139,-927),'copper_block',((1915,138,-924),(1917,138,-924)),
    'polished_andesite',(1913,1919,-930,-926))
LAYOUTS={s.site:s for s in (WHITEOUT,THUNDERHEAD)}


def eye(k):
    return k[0]+.5,k[1]+1.62,k[2]+.5


def first(b,a,c):
    return next((p for p in voxels_between(a,c) if p in b),None)


def design(l,old):
    added={}
    def add(x,y,z,m):
        p=x,y,z
        req(p not in old and p not in added,f'Review proposal would replace authored geometry at {p}')
        req((x,y-1,z) in old or (x,y-1,z) in added,'Proposed masonry lacks a grounded column')
        added[p]=m
    if l==WHITEOUT:
        # Old dry wall-foot shaped as a recessed three-depth basin.
        # Packed ice wears into its carved rim; steel-blue center is
        # stone/ice only, not a modeled egg or a future asserted holder.
        bases={
            -2255:((-616,'polished_tuff'),(-615,'polished_tuff')),
            -2254:((-617,'polished_tuff'),(-616,'deepslate_bricks'),(-615,'calcite'),(-614,'calcite')),
            -2253:((-617,'polished_tuff'),(-616,'deepslate_bricks'),(-615,'packed_ice'),
                   (-614,'calcite'),(-613,'polished_diorite')),
            -2252:((-617,'polished_tuff'),(-616,'deepslate_bricks'),(-615,'calcite'),(-614,'calcite')),
            -2251:((-616,'polished_tuff'),(-615,'polished_tuff')),
        }
        for z,row in bases.items():
            for x,m in row:add(x,162,z,m)
        for x,z,m in ((-616,-2254,'polished_tuff'),(-616,-2253,'calcite'),(-616,-2252,'polished_tuff'),
                      (-615,-2254,'polished_diorite'),(-615,-2252,'packed_ice'),(-614,-2253,'blue_ice')):
            add(x,163,z,m)
        # Key the pale basin into an old recessed wall, rather than
        # suspending a white finial against the empty dark opening.
        for z in (-2254,-2253,-2252):
            for y in range(163,167):
                m='polished_tuff' if y==166 else 'tuff_bricks' if z==-2253 or y==163 else 'deepslate_bricks'
                add(-617,y,z,m)
        add(-616,164,-2254,'polished_tuff')
        add(-616,164,-2252,'tuff_bricks')
    else:
        # Arc built to face the open bowl, not the weather-record desk.
        # Two weathered basalt lips frame an exposed copper strike plate;
        # the inlet remains separate from original probe, gate and guardians.
        bases={
            -930:((1915,'tuff_bricks'),(1916,'basalt'),(1917,'basalt')),
            -929:((1914,'tuff_bricks'),(1915,'smooth_basalt'),(1916,'smooth_basalt'),
                   (1917,'smooth_basalt'),(1918,'tuff_bricks')),
            -928:((1913,'polished_tuff'),(1914,'tuff_bricks'),(1915,'smooth_basalt'),
                   (1916,'blackstone'),(1917,'smooth_basalt'),(1918,'tuff_bricks'),(1919,'polished_tuff')),
            -927:((1914,'smooth_basalt'),(1915,'basalt'),(1916,'smooth_basalt'),
                   (1917,'basalt'),(1918,'polished_tuff')),
            -926:((1914,'tuff_bricks'),(1916,'smooth_basalt'),(1918,'tuff_bricks')),
        }
        for z,row in bases.items():
            for x,m in row:add(x,138,z,m)
        for x,z,m in ((1915,-929,'smooth_basalt'),(1916,-929,'polished_tuff'),(1917,-929,'smooth_basalt'),
                      (1914,-928,'polished_andesite'),(1918,-928,'yellow_terracotta'),(1916,-927,'copper_block')):
            add(x,139,z,m)
        add(1916,140,-929,'basalt')
    req(added.get(l.target)==l.target_material,'Unapproved altar focus material')
    return added


def signed(l):
    sources=(whiteout.MAIN,whiteout.ESC,*whiteout.CROSS) if l==WHITEOUT else (
        thunderhead.MAIN,thunderhead.LEE,thunderhead.RETURN)
    return [[(x,y,z) for (x,z),y in cross(seq).items()] for seq in sources]


def shut(l,blocks):
    if l==WHITEOUT:
        return {p:m for p,m in blocks.items() if not(-669<=p[0]<=-654 and -2324<=p[2]<=-2315)}
    return blocks|{(x,y,z):'stone' for x in range(1922,1925) for z in range(-922,-914) for y in range(138,143)}


def walk(b,f,start,target,avoid):
    seen={start:0};q=deque([start])
    while q and target not in seen:
        a=q.popleft()
        for r in neighbors(b,f,a):
            if r not in seen and r not in avoid and a in neighbors(b,f,r):
                seen[r]=seen[a]+1;q.append(r)
    req(target in seen,'A reviewed owner depends on the other owner occupying the route')
    return seen[target]


def check(l,old,art,owned,proof):
    req(not art.keys()&old.keys(),'A proposed shrine alters an existing block')
    x0,x1,z0,z1=l.bounds
    req(all((x,z) in owned and x0<=x<=x1 and z0<=z<=z1 for x,_,z in art),
        'Proposal leaves its authored separate chamber footprint')
    after=old|art
    canon=signed(l)
    if l==WHITEOUT:
        a={whiteout.ENTRY,whiteout.RETURN,whiteout.ENTRY_OLD,whiteout.RETURN_OLD,whiteout.ANCHOR,*whiteout.ROOMS.values()}
        exit=whiteout.ANCHOR
        prior_views=[(name,eye(k),tuple(a+.5 for a in t),t) for name,(k,t,m) in WHITEOUT_PAIR.items()]
        for _,t,m in WHITEOUT_PAIR.values():req(old.get(t)==after.get(t)==m,'Old paired bearing target changed')
        escape_feet=whiteout.ROOMS
        for label,k in WHITEOUT_COMMANDS.items():
            x,y,z=k
            req(old.get((x,y-1,z))==after.get((x,y-1,z))==
                ('andesite' if label=='right' else 'polished_tuff')
                and all((x,y+h,z) not in after for h in (0,1,2)),
                'Old Crosswind compare or reader pad geometry changed')
    else:
        a={thunderhead.ROAD,thunderhead.CONTACT,thunderhead.JOIN,*thunderhead.ANCHORS.values()}
        exit=thunderhead.ROAD
        prior_views=[(f'entry/{i}',x,y,first(old,x,y)) for i,(x,y) in enumerate(THUNDERHEAD_ENTRY_RAYS)]
        old_seats=tuple(thunderhead.ANCHORS.values())
        prior_views.extend((f'court/{i}/{j}',eye(x),eye(y),first(old,eye(x),eye(y)))
                           for i,x in enumerate(old_seats) for j,y in enumerate(old_seats[i+1:],i+1))
        escape_feet={'guardian':l.guardian,'return':thunderhead.ANCHORS['return_']}
        for label in ('test','lee_sill','guardian'):
            x,y,z=thunderhead.ANCHORS[label]
            req(not any((x,h,z) in after for h in range(y+1,165)),'Reviewed operating sky was altered')
    r={(x,y+h,z) for seq in canon for x,y,z in seq for h in (-1,0,1,2)}
    r|={(x+u,y+h,z+v)for x,y,z in a for u,v in product((-1,0,1),repeat=2) for h in (-1,0,1,2)}
    req(not art.keys()&r,'Old path, control or guardian clearance was changed')
    for label,u,v,hit in prior_views:
        req(first(after,u,v)==first(old,u,v)==hit,'Old direct control sightline changed: '+label)
    f,g=floors(old),floors(after)
    d0,d1=distances(old,f,l.guardian),distances(after,g,l.guardian)
    req(all(k in d0 and d0[k]==d1.get(k) for k in a|set(sum(canon,[]))),
        'A signed control or walk distance changed')
    for seq in canon:
        for u,v in zip(seq,seq[1:]):
            req(v in neighbors(after,g,u) and u in neighbors(after,g,v),'Old signed edge is no longer reciprocal')
            for low,up in ((u,v),(v,u)):
                req(up[1]<=low[1] or rise_has_clearance(old,low,up)==rise_has_clearance(after,low,up),
                    'Prior native rising clearance has changed')
    e0,e1=shut(l,old),shut(l,after)
    k0,k1=floors(e0),floors(e1)
    x,y=distances(e0,k0,exit),distances(e1,k1,exit)
    req(all(x.get(k)==y.get(k) for seq in canon for k in seq),
        'A signed control or escape path changed with main entry cut')
    ret={}
    for label,k in escape_feet.items():
        req(k in x and x[k]==y.get(k),'Original closed-front escape altered')
        ret[label]=y[k]
    # Hold the old capstone contract itself, not only two equivalent rebuilt graphs.
    if l==WHITEOUT:req(ret==proof['retreat_when_primary_sealed'],'Original Whiteout proof distances differ')
    else:req(ret['guardian']==proof['return_when_array_gate_blocked_steps'],'Original Thunderhead return proof differs')
    target=l.target
    req(after.get(target)==l.target_material and (target[0],target[1]+1,target[2]) not in after,
        'New proposed inert marked target is obscured or occupied on top')
    pair=[]
    for idx,(px,py,pz) in enumerate(l.pads):
        foot=(px,py,pz);other=l.pads[1-idx]
        req(old.get((px,py-1,pz))==after.get((px,py-1,pz))==l.floor and
            all((px,py+h,pz) not in after for h in (0,1,2)),'Safe owner stance not dry and unchanged')
        rays=0
        for dx,dz in product((-.27,0,.27),repeat=2):
            src=(px+.5+dx,py+1.62,pz+.5+dz)
            for t in ((.5,.5,.5),(.2,.66,.45),(.7,.34,.55)):
                aim=tuple(x+h for x,h in zip(target,t))
                req(dist(src,aim)<=4.25 and first(after,src,aim)==target,
                    'Proposed owner does not first hit the marked surface')
                rays+=1
        pair.append(dict(role=idx+1,dryFeet=foot,floor=l.floor,
                         fromGuardianAvoidingOtherSeat=walk(after,g,l.guardian,foot,{other}),
                         returnToOldRoadWithMainClosedAvoidingOtherSeat=walk(e1,k1,foot,exit,{other}),
                         actualFirstHitRays=rays))
    return dict(oldFirstHitViews=len(prior_views),unchangedSignedPathSamples=[len(s) for s in canon],
                protectedCells=len(r),unchangedClosedFrontReturns=ret,priorReachable=len(d0),
                resultingReachable=len(d1),oldStancesReplaced=len(set(d0)-set(d1)),newStances=len(set(d1)-set(d0)),
                ownerWitnesses=pair,markedInertTarget=target,markedMaterial=l.target_material)


def build(l,host,prior,proof,jobs,mask,out,codec=None):
    p=json.loads(pinned(proof.read_bytes(),l.proof))
    masks=decompress(pinned(mask.read_bytes(),MASK))
    scope=sparse.parse_masks(json.loads(masks))
    known={}
    for j,sha in zip(jobs,l.jobs,strict=True):
        _,parts=sparse.parse_job(json.loads(pinned(j.read_bytes(),sha)),digest(masks),scope)
        known.update({(c.cx*16+x,y,c.cz*16+z):v.removeprefix('minecraft:') for c in parts for (x,y,z),v in c.cells.items()})
    pinned(host.read_bytes(),HOST);pinned(prior.read_bytes(),l.prior)
    with ZipFile(host) as z:a=pinned(z.read(l.region),l.host_region)
    with ZipFile(prior) as z:b=pinned(z.read(l.region),l.prior_region)
    _,canon=read(a,l.region_coords);pb,old=read(b,l.region_coords)
    req(all(canon.get(k)==old.get(k)==m for k,m in known.items()),'Canonical source job or preceding review voxel differs')
    art=design(l,old)
    r=check(l,old,art,{k[::2] for k in known},p)
    native,n=write_packets(b,pb,art)
    after,cells=read(native,l.region_coords)
    touched={(x//16)%32+32*((z//16)%32) for x,_,z in art}
    req(cells==old|art and n==len(touched) and all(after[k]==v for k,v in pb.items() if k not in touched),
        'Proposal drifts other native chunk packets')
    r.update(schema='origins/capstone-altar-geometry-proposal/1',site=l.site,name=l.name,
        canonicalArchive=HOST,canonicalRegion=l.host_region,priorVisualArchive=l.prior,priorVisualRegion=l.prior_region,
        candidateRegion=digest(native),region=l.region,artVoxels=len(art),originalSolidReplacements=0,
        geometryApproved=False,eggEntity=False,guardian=False,reward=False,installed=False,nativePlay=False)
    with ZipFile(out,'x') as z:
        zip_item(z,l.region,native)
        zip_item(z,'Review-Only-Capstone-Altar-Proposal.json',json.dumps(r,sort_keys=True,indent=2).encode()+b'\n')
    if codec:
        report=dict(schema='origins.world-zero.offline-anvil-receipt.v1',has_world_metadata=False,terrain_chunks=len(after),
                    dry_blocks=len(cells),regions={l.region:dict(sha256=digest(native),chunks=len(after),dry_blocks=len(cells))})
        with ZipFile(codec,'x') as z:
            zip_item(z,l.region,native)
            zip_item(z,'geometry-receipt.json',json.dumps(report,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'Geometry only. No approved egg, reward, installation or activation.\n')
    return r


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('site',choices=LAYOUTS)
    for n in ('host','prior','proof','mask','out'):p.add_argument(n,type=Path)
    p.add_argument('--job',type=Path,action='append',required=True,dest='jobs')
    p.add_argument('--codec',type=Path)
    a=p.parse_args()
    args=vars(a);args['l']=LAYOUTS[args.pop('site')]
    print(json.dumps(build(**args),indent=2))
