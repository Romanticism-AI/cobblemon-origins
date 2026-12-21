"""Propose two distinct, inactive altar contact edits on exact native regions.

No map installation, egg object, boss or faction authority. Four narrow
edits per site preserve the already-reviewed separate return path.
"""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import product
import json
from math import dist
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'continental'),str(Path(__file__).resolve().parents[1]/'capstone_return')]
from rimecross_valley import read,floors,distances
from ashen_crown_rekindling_apse import first
from verify_capstone_return_routes import ROUTES,route,need
from verify_ashen_return_route import pinned

PROFILES={
    'WHITEOUT':dict(site='whiteout',realm='articuno',realmCode=1,siteCode=7,name='Frost Oath Reliquary',
        base=(-611,162,-2254),baseMaterial='polished_tuff',contactMaterial='blue_ice',
        pads=((-611,162,-2252),(-611,162,-2256)),floors=('chiseled_quartz_block','quartz_bricks'),
        oldFloor='polished_andesite',approach=(-605,162,-2253),avoid=((-605,162,-2253),(-605,162,-2243)),
        sources=(('whiteout/Whiteout-Roost-L10-Proof.json','53af2cf00e3904aa8d2d4823ebd813305c16ea498c060587ac611c6cd741062c'),
                 ('whiteout/whiteout_l10a.json','7563e36ddc34edc8cab97eead7137edb4c7175124d1eb4b5ecf0a2b963502051'),
                 ('whiteout/whiteout_l10b.json','fc72133cab076ed6d3132593a8276a4d97bc66d094438e7c766e79a9daa6870c'))),
    'THUNDERHEAD':dict(site='thunderhead',realm='zapdos',realmCode=2,siteCode=8,name='Storm Witness Reliquary',
        base=(1912,140,-909),baseMaterial='chiseled_tuff',contactMaterial='waxed_cut_copper',
        pads=((1912,140,-907),(1912,140,-911)),floors=('waxed_copper_block','waxed_exposed_copper'),
        oldFloor='polished_tuff',approach=(1915,140,-909),avoid=((1915,140,-909),(1917,141,-909),(1918,138,-905)),
        sources=(('thunderhead/Thunderhead-Array-L10-Proof.json','c3959864b00aa8c58aa249a477f169b4beda8d3fe1a561ae3f5c2cd4252b484a'),
                 ('thunderhead/Thunderhead-Array-L10-Sparse-Job.json','ca076a661c89788f526bb9a7265171bf37518f5f44a963d943af635913182f24'))),
}

def y(p,d):return p[0],p[1]+d,p[2]

def rays(blocks,p,contact):
    samples=0
    for dx,dz in product((-.29,0,.29),repeat=2):
        eye=(p[0]+.5+dx,p[1]+1.62,p[2]+.5+dz)
        for ox,oy,oz in ((.5,.5,.5),(.25,.35,.5),(.75,.65,.5)):
            aim=(contact[0]+ox,contact[1]+oy,contact[2]+oz)
            need(dist(eye,aim)<4.25 and first(blocks,eye,aim)==contact,'contact first-hit occluded')
            samples+=1
    return samples

def propose(name,blocks):
    p=PROFILES[name];base=p['base'];contact=y(base,1);pads=p['pads']
    original=route(name,blocks,ROUTES[name][-1]);f=floors(blocks)
    need(len(set((base,contact,*pads)))==4,'overlapping contact or seats')
    need(base not in original and all(k not in original for k in pads),'old signed return clearance')
    need(all(base!=a and dist(base,a)>=3 for a in p['avoid']),'existing control not an altar')
    old_dist=distances(blocks,f,p['approach'])
    need(all(k in old_dist for k in pads),'old dry seat unavailable')
    need(all(y(base,h) not in blocks for h in (0,1,2)),'contact pedestal space occupied')
    need(blocks.get(y(base,-1))==p['oldFloor'],'existing base support changed')
    edits={base:p['baseMaterial'],contact:p['contactMaterial']}
    for pad,material in zip(pads,p['floors']):
        need(blocks.get(y(pad,-1))==p['oldFloor'] and all(y(pad,h) not in blocks for h in (0,1)),
             'seat floor/headroom changed')
        need(all(pad!=a and dist(pad,a)>=2 for a in p['avoid']),'old control position used as role seat')
        edits[y(pad,-1)]=material
    changed=blocks|edits
    need(route(name,changed,ROUTES[name][-1])==original,'old return route changed')
    ff=floors(changed)
    distances_from_approach=distances(changed,ff,p['approach'])
    distances_to_return=distances(changed,ff,original[-1])
    checked=[]
    for i,pad in enumerate(pads):
        need(pad in distances_from_approach and pad in distances_to_return,'seat cannot retreat')
        checked.append(dict(role=i+1,feet=pad,floor=p['floors'][i],firstHitRays=rays(changed,pad,contact),
                            approachEdges=distances_from_approach[pad],returnEdges=distances_to_return[pad]))
    # Positive geometry alone is insufficient. A single intervening full block
    # in the nearer seat's eyes must refuse the native contact proposal.
    mid=(base[0],base[1]+1,(base[2]+pads[0][2])//2)
    try:rays(changed|{mid:'basalt'},pads[0],contact)
    except ValueError as e:need('first-hit occluded' in str(e),'wrong blocked ray refusal')
    else:raise ValueError('blocked first-hit accepted')
    return dict(site=p['site'],realm=p['realm'],realmCode=p['realmCode'],siteCode=p['siteCode'],name=p['name'],
                base=base,baseMaterial=p['baseMaterial'],contact=contact,contactMaterial=p['contactMaterial'],
                roles=checked,world='minecraft:overworld',minimumLevel=10,partyMinimum=2,
                exactGuardianVictoryRequired=True,originalFactionAuthorityRequired=True,
                separateNativeRitualApprovalRequired=True,eggObject=False,activation=False,
                baselineRouteEdges=len(original)-1,baselineRouteUnchanged=True,
                edits=[dict(pos=k,before=blocks.get(k,'air'),after=v) for k,v in sorted(edits.items())])

def compile_contacts(regions,dungeons):
    out=[]
    for name,p in PROFILES.items():
        region,rc,digest,*_=ROUTES[name]
        for path,sha in p['sources']:pinned(dungeons/path,sha)
        blocks=read(pinned(regions/region.removeprefix('region/'),digest),rc)[1]
        result=propose(name,blocks)
        result['sourceRegion']=region;result['sourceRegionSha256']=digest
        result['sourceProofJobs']={k:v for k,v in p['sources']}
        out.append(result)
    return dict(schema='origins/proposed-capstone-contacts/1',activation=False,bossApproved=False,
                eggRitualApproved=False,nativeInstalled=False,rows=out)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('regions','dungeons','out'):p.add_argument(key,type=Path)
    a=p.parse_args()
    payload=compile_contacts(a.regions,a.dungeons)
    raw=json.dumps(payload,indent=2,sort_keys=True).encode()+b'\n'
    with a.out.open('xb') as f:f.write(raw)
    print(sha256(raw).hexdigest(),[(r['site'],r['baselineRouteEdges'],r['roles']) for r in payload['rows']])
