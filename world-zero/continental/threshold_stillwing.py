"""Physical Threshold Archive→Stillwing Sanctuary link on the pinned Articuno mask."""
import argparse
import gzip
from hashlib import sha256
import json
from math import hypot,sin
from pathlib import Path

import continental as geo
import freight_and_outwash as sparse
import moraine_approach as moraine
from moraine_seam import cross,ease
import threshold_archive as archive
import threshold_emberwell as redwater

NEUTRAL_EDGE=(-222,80,-227)
ARTICUNO_EDGE=(-223,80,-227)
COURT_EDGE=(-1159,116,-502)
COURT=(-1176,116,-502)
COURT_SHA='d931835e4ca2bc01ce484fb05da32c40f60c8a37c87d8d91c82b7616d4766f3a'
REDWATER_MASK_SHA='1a4c13b3c83241bc1f8bb1b9b6173c9832978aeb9119b81c8e900ad54c0e3d78'
REDWATER_JOB_SHA='c1b9dfc27515d143ed7a24a9d99c80de70660949e75a25c395153c7ea17413ad'
KNOTS=(ARTICUNO_EDGE,(-242,81,-238),(-272,81,-252),(-312,82,-246),
       (-341,84,-273),(-374,85,-276),(-406,85,-295),(-438,86,-303),
       (-461,88,-331),(-502,90,-325),(-540,90,-358),(-576,91,-359),
       (-620,94,-380),(-656,96,-382),(-681,97,-404),(-718,98,-395),
       (-761,99,-412),(-791,100,-448),(-828,102,-455),(-858,104,-468),
       (-886,104,-454),(-926,106,-458),(-951,108,-481),(-989,109,-485),
       (-1012,111,-464),(-1055,111,-469),(-1081,113,-481),(-1109,114,-481),
       (-1130,115,-492),(-1145,116,-502),(-1158,116,-502))
LOOK=((-681,97,-404),(-687,96,-423),(-705,96,-437),(-724,97,-437))


def topo(v):
    return redwater.surface(v)


def load_prior(raw,mask,job,redmask,redjob,court,rows):
    expected=(redwater.REALM_SHA,redwater.NEUTRAL_MASK_SHA,redwater.NEUTRAL_JOB_SHA,REDWATER_MASK_SHA,REDWATER_JOB_SHA,COURT_SHA)
    if tuple(sha256(b).hexdigest() for b in (raw,mask,job,redmask,redjob,court))!=expected:
        raise ValueError('Expected precise previous realm, archive, Redwater and court files')
    neutral=archive.validate_export(raw,mask,json.loads(job),rows)
    branch=archive.validate_export(raw,redmask,json.loads(redjob),rows)
    if set(topo(neutral))&set(topo(branch)):raise ValueError('Prior Redwater addition overlaps old archive')
    base,new,*_=moraine.terrain(raw)
    court_job=json.loads(court)
    if court_job['mask_sha256']!=expected[0] or {v['realm'] for v in court_job['chunks']}!={'articuno'}:
        raise ValueError('Wrong court reservation')
    court_blocks=moraine.unpack(court_job)
    if set(topo(court_blocks))&set(topo({**base,**new})):raise ValueError('Court alters prior moraine terrain')
    return neutral,branch,{**base,**new},court_blocks


def shape(rows,earlier):
    neutral,branch,road,court=earlier
    existing={**neutral,**branch,**road,**court}
    exclusion=set(topo(existing))
    lane,look=cross(KNOTS),cross(LOOK)
    levels={**lane,**look}
    wanted={}
    for (x,z),h in levels.items():
        for u in range(x-13,x+14):
            for v in range(z-13,z+14):
                if (u,v) in exclusion or geo.realm_at(rows,u,v)!='articuno':continue
                d=hypot(x-u,z-v)
                if d>9.8+2.8*sin(x*.123-z*.079):continue
                q=(d,h,x,z)
                if (u,v) not in wanted or q<wanted[u,v]:wanted[u,v]=q
    cells={};top={}
    for (x,z),(d,h,u,v) in wanted.items():
        p=(z-v)+.29*(x-u)
        relief=ease((d-1.6)/7)*(7 if p<0 else -8) if x>-740 else ease((d-1.6)/7)*(10 if p<0 else -6)
        crinkle=1.8*sin(x*.174+z*.108)*ease((d-2)/6)
        Y=round(h-1+relief+crinkle)
        if (x,z) in levels:Y=levels[x,z]-1
        top[x,z]=Y
        cap='polished_tuff' if d<1.4 else ('snow_block' if p<0 and sin(x*.145+z*.214)>.1 else 'andesite')
        for y in range(Y-6,Y+1):cells[x,y,z]=cap if y==Y else ('stone' if y<Y-2 else 'tuff')
    # Moraine drop framed by low broken tills. The high bank retains visible seams.
    for x,z,n in [(-455,-329,3),(-574,-365,5),(-674,-409,4),(-760,-418,6),(-878,-462,4),
                  (-1018,-473,5),(-1078,-486,3)]:
        if (x,z) in levels or (x,z) not in top:continue
        for h in range(top[x,z]+1,top[x,z]+n+1):cells[x,h,z]='andesite' if h<top[x,z]+n else 'snow_block'
    if exclusion&{(x,z) for x,y,z in cells}:raise ValueError('Would overwrite prior neutral, Redwater, court or moraine column')
    # Keep typed ownership separately for the authorization checks.
    if not all(geo.realm_at(rows,x,z)=='articuno' for x,y,z in cells):raise ValueError('Articuno art exceeds approved mask')
    start=moraine.through_surface(topo(neutral),archive.WEST_END,NEUTRAL_EDGE)
    end=cross((COURT_EDGE,COURT))
    # Court supports have an authored roof above the floor, not a heightmap-only walk.
    if not all((x,h-1,z) in court and (x,h,z) not in court and (x,h+1,z) not in court
               for (x,z),h in end.items()):raise ValueError('Court center aisle differs from its pinned block geometry')
    return cells,{**start,**lane,**end},look


def generate(raw,mask,job,redmask,redjob,court):
    rows,overlap=geo.ownership(json.loads(geo.PLAN.read_text()))
    if overlap:raise ValueError('Realm contours overlap')
    prior=load_prior(raw,mask,job,redmask,redjob,court,rows)
    additions,path,look=shape(rows,prior)
    terrain={**prior[0],**prior[1],**prior[2],**prior[3],**additions}
    f=archive.vox_dist(terrain,archive.ARCHIVE);r=archive.vox_dist(terrain,COURT)
    if f[COURT]!=r[archive.ARCHIVE]:raise ValueError('Court link is not reciprocal')
    for lane in (path,look):
        for (x,z),y in lane.items():
            if (x,y,z) not in f or (x,y,z) not in r:raise ValueError(('Route cell disconnected',x,y,z))
    ks=[geo.realm_at(rows,x,z) for x,z in path]
    if [k for i,k in enumerate(ks) if i==0 or k!=ks[i-1]]!=['central','articuno']:
        raise ValueError('Path crosses extra realms')
    if f[moraine.START]-f[COURT]!=67:raise ValueError('Original court through-route shape changed')
    jobs={}
    for (x,y,z),b in additions.items():
        id='crown_'+str((-1-x//16-13)//10+1).zfill(2)
        jobs.setdefault(id,{})[x,y,z]=b
    if not all(0<len(v)<58_000 for v in jobs.values()):raise ValueError('Articuno bridge job too large')
    result=dict(status='exact_physical_neutral_to_stillwing_court_not_installed',source=archive.ARCHIVE,
        west_approach=archive.WEST_END,actual_court=COURT,prior_approach_start=moraine.START,
        transition=[NEUTRAL_EDGE,ARTICUNO_EDGE],intact_court_edge=COURT_EDGE,
        forward_steps=f[COURT],reverse_steps=r[archive.ARCHIVE],archive_to_prior_moraine_start=f[moraine.START],
        reference_walk_seconds=round(f[COURT]/geo.PACE,1),lookout=LOOK[-1],lookout_steps=f[LOOK[-1]],
        old_neutral_archive_voxels=len(prior[0]),old_neutral_redwater_voxels=len(prior[1]),
        old_moraine_voxels=len(prior[2]),old_stillwing_court_voxels=len(prior[3]),
        new_articuno_voxels=len(additions),new_neutral_voxels=0,original_realm_mask_sha=redwater.REALM_SHA,
        bands=[dict(id=k,blocks=len(v)) for k,v in sorted(jobs.items())])
    return result,jobs


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for param in ('mask','neutral-mask','neutral-job','redwater-mask','redwater-job','court','out'):
        p.add_argument('--'+param,type=Path,required=True)
    p.add_argument('--band')
    a=p.parse_args();raw=a.mask.read_bytes()
    if raw[:2]==b'\x1f\x8b':raw=gzip.decompress(raw)
    proof,jobs=generate(raw,*(getattr(a,k).read_bytes() for k in ('neutral_mask','neutral_job','redwater_mask','redwater_job','court')))
    if a.band and a.band not in jobs:p.error('Pick one of '+', '.join(sorted(jobs)))
    a.out.mkdir(parents=True,exist_ok=True)
    (a.out/'Threshold-Stillwing-Proof.json').write_text(json.dumps(proof,indent=2)+'\n')
    if a.band:
        job=sparse.job_for('articuno',a.band,jobs[a.band],raw)
        (a.out/f'Stillwing-{a.band}-Sparse-Job.json').write_text(json.dumps(job,separators=(',',':'))+'\n')
    print(proof)


if __name__=='__main__':main()
