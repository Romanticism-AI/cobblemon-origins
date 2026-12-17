"""Rushwater Flats: first Zapdos hunt terrain, with dry retreat and offline retained pools."""
import argparse
import gzip
import json
from math import hypot,sin
from pathlib import Path

import continental as geo
import freight_and_outwash as sparse
import reedglass_approach as route
from moraine_seam import cross,ease

ENTRY_OLD=(919,69,615)
ENTRY=(919,69,614)
RETREAT=(959,67,612)
RETREAT_OLD=(959,67,613)
HUNT=(934,70,573)
OUTBOUND=(ENTRY,(917,69,606),(917,69,595),(919,70,582),(925,70,575),HUNT)
BACK=(HUNT,(942,70,573),(951,69,579),(955,69,588),(960,68,599),RETREAT)
LEVEL=63
MASK_SHA='7c98557263b003b069171d5923f07ac39300d8725d710da63dd6f4cd78b2ea2c'


def build():
    old_dry,old_wet,newer,*_=route.build_terrain()
    prior={**old_dry,**newer}
    prohibited={(x,z) for x,y,z in prior}|{(x,z) for x,y,z in old_wet}
    first,second=cross(OUTBOUND),cross(BACK)
    path={**first,**second}
    wet={}
    soils={}
    for z in range(558,615):
        for x in range(900,980):
            if (x,z) in prohibited:continue
            curve=936+3*sin((z-582)*.17)
            r=((x-curve)/7)**2+((z-592)/17)**2
            flood=r<1 and (x,z) not in path and z<607
            dh,level=min((hypot(x-u,z-v),y) for (u,v),y in path.items())
            # A hunt bench and narrow shoulder, not a flat full-width arena.
            hp=hypot((x-934)*.8,(z-572)*1.22)
            if not flood and r>1.65 and dh>8.5+2.4*sin(z*.18+x*.12) and hp>13.5:continue
            if flood:
                y=59+int(r>.47)
                for H in range(y+1,LEVEL+1):wet[x,H,z]='water'
            else:
                y=round(level-1+(2.0*sin(z*.19+x*.12)-3.3*ease((1.7-r)/1.3))*ease((dh-1.3)/7))
                if r<1.65:y=max(y,LEVEL+1)
                if hp<11:y=round(69+1.15*sin(x*.21-z*.18)*ease((hp-5)/6))
                if (x,z) in path:y=path[x,z]-1
            soils[x,z]=(y,flood,r,dh,hp)
    dry={}
    for (x,z),(y,flood,r,dh,hp) in soils.items():
        top='clay' if flood or r<1.5 else ('polished_tuff' if dh<1.4 else 'tuff')
        if hp>7 and hp<12 and not flood and dh>3 and sin(x*.34+z*.15)>.68:top='basalt'
        for h in range(y-6,y+1):
            dry[x,h,z]=top if h==y else ('stone' if h<y-2 else 'andesite')
    # Narrow, low stone backstop at the high bank. No scripted barriers/signs.
    for x,z,n in [(925,567,2),(928,565,2),(931,565,2),(938,564,2),(942,565,2),(944,568,1)]:
        if (x,z) not in soils or (x,z) in path:continue
        a=soils[x,z][0]
        for y in range(a+1,a+n+1):dry[x,y,z]='tuff'
    # Extend the clay lining below the taller bank rather than leaking beneath it.
    for x,y,z in wet:
        for u,h,v in ((x,y-1,z),(x-1,y,z),(x+1,y,z),(x,y,z-1),(x,y,z+1)):
            if (u,h,v) not in wet and (u,h,v) not in dry:
                if (u,v) in prohibited:raise ValueError('Water preview would depend on editing an earlier column')
                dry[u,h,v]='clay'
    contact=({(x,z) for x,y,z in dry}|{(x,z) for x,y,z in wet})&prohibited
    if contact:raise ValueError(('Earlier stage columns may not be modified',contact))
    if set(dry)&set(wet):raise ValueError('Retained lake and stable material intersect')
    for x,y,z in wet:
        for p in ((x,y-1,z),(x-1,y,z),(x+1,y,z),(x,y,z-1),(x,y,z+1)):
            if p not in wet and p not in dry:raise ValueError(('Unsealed retained preview water',x,y,z,p))
    return prior,old_wet,dry,wet,first,second


def reports(raw):
    rows,_=geo.ownership(json.loads(geo.PLAN.read_text()))
    p,w,n,l,a,b=build()
    if any(geo.realm_at(rows,x,z)!='zapdos' for x,y,z in {*n,*l}):
        raise ValueError('Wetland extension outside Zapdos')
    all_dry={**p,**n}
    start=sparse.vox_walk(all_dry,route.START)
    from_hunt=sparse.vox_walk(all_dry,HUNT)
    full_wet=sparse.vox_walk({**all_dry,**w,**l},route.START)
    assert all(v in start and v in full_wet and v in from_hunt for v in (ENTRY,RETREAT,ENTRY_OLD,RETREAT_OLD,HUNT))
    assert all((x,y,z) in start and (x,y,z) in full_wet for q in (a,b) for (x,z),y in q.items())
    # Remove both side ledges not used by the second exit near the first contact.
    # The retreat remains possible from the hunting area without that access.
    cutoff={k:v for k,v in all_dry.items() if not (908<=k[0]<=924 and 601<=k[2]<=616)}
    escaped=sparse.vox_walk(cutoff,HUNT)
    assert ENTRY not in escaped and RETREAT_OLD in escaped
    hunt=[]
    for x in range(925,945):
        for z in range(566,581):
            if (x+z)%2 or any((x+u,z+v) in a or (x+u,z+v) in b for u in (-1,0,1) for v in (-1,0,1)):continue
            for y in (69,70,71):
                if (x,y,z) in start and (x,y,z) in full_wet and (x,y-1,z) in n and ((x-934)*.8)**2+((z-572)*1.2)**2<105:
                    hunt.append((x,y,z))
    if len(hunt)<50:raise ValueError('Need usable disconnected-from-road habitat floor')
    job=sparse.job_for('zapdos','rushwater_flats',n,raw)
    if job['mask_sha256']!=MASK_SHA:raise ValueError('Unexpected realm ownership input')
    dry_to=from_hunt[RETREAT_OLD]
    return job,dict(schema='origins.world-zero.retained-water-preview.v1',private_test=True,
          realm='zapdos',mask_sha256=MASK_SHA,source_cells=[list(v) for v in sorted(l)]),dict(
        name='Rushwater Flats',realm='zapdos',level_band=[1,3],status='first_hunt_terrain_only_no_spawns_no_install',
        canonical_route='Stormlee→Reedglass',entry=ENTRY,entry_outer=ENTRY_OLD,retreat=RETREAT,retreat_outer=RETREAT_OLD,
        habitat_center=HUNT,navigable_from_stormlee_dry_steps=start[HUNT],
        navigable_from_stormlee_preview_wet_steps=full_wet[HUNT],
        retreat_steps=dry_to,retreat_survives_lost_entrance_steps=escaped[RETREAT_OLD],
        candidate_ground_cells=hunt,old_dry_voxels=len(p),old_offline_water_voxels=len(w),
        new_dry_voxels=len(n),new_offline_water_voxels=len(l),chunks=len(job['chunks']))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--mask',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();raw=a.mask.read_bytes()
    if raw[:2]==b'\x1f\x8b':raw=gzip.decompress(raw)
    j,w,r=reports(raw);a.out.mkdir(parents=True,exist_ok=True)
    for fn,blob in [('Sparse-Job',j),('Retained-Water-Preview',w),('Hunt-Proof',r)]:
        (a.out/f'Rushwater-Flats-{fn}.json').write_text(json.dumps(blob,separators=(',',':'))+'\n')
    print({**r,'candidate_ground_cells':len(r['candidate_ground_cells'])})


if __name__=='__main__':main()
