"""Folded Slate Road: dry bounded geometry joining old Archive and Stormlee anchors."""
import argparse
from collections import defaultdict
import gzip
from hashlib import sha256
import json
from math import hypot, sin
from pathlib import Path

import continental as geo
import freight_and_outwash as sparse
from moraine_seam import cross,ease
import threshold_archive as archive

MASK_SHA='7c98557263b003b069171d5923f07ac39300d8725d710da63dd6f4cd78b2ea2c'
ARCHIVE_PAIR=('56ba8d194f29ab94bf3fb9863f9f6d3c4d820a62e23cd048beb2f57e187d1fd2',
              '721042ba7160cc7a2dc83943782249543c2f86c85b33d24a1298944351c284d4')
REDWATER_PAIR=('1a4c13b3c83241bc1f8bb1b9b6173c9832978aeb9119b81c8e900ad54c0e3d78',
               'c1b9dfc27515d143ed7a24a9d99c80de70660949e75a25c395153c7ea17413ad')
FREIGHT_PROOF='7d95f45804d3ec5bec6a9db535d31262e52b3e948aea3d9da3b573e510eeb14b'
FREIGHT_SET='9ed9d777713bc5946d4b17cae589f26394777f5837f799e18459680df2367701'
COURT_JOB='caffff0435f9d98b56086b55adc88b2be0310413d7ed1bd14c8de2e652174c2d'
COURT_SPAWN=(672,79,290)
START=archive.ARCHIVE
END=(672,78,336)
OLD_WEST=(-81,73,-86)
OLD_EAST=(657,84,336)
BOUNDARY=((223,75,-99),(224,75,-99))
KNOTS=((-80,73,-86),(-67,73,-86),(-48,74,-96),(-26,74,-111),(2,74,-112),
       (36,74,-105),(64,75,-112),(101,76,-128),(143,75,-118),(177,74,-107),
       (207,75,-99),BOUNDARY[0],BOUNDARY[1],(239,75,-99),(269,75,-115),
       (299,76,-110),(329,78,-96),(353,81,-73),(366,83,-38),
       (372,85,4),(386,86,49),(414,85,89),(437,84,120),(460,85,151),
       (489,86,181),(525,88,215),(551,87,245),(574,86,270),
       (613,85,292),(635,84,316),(642,84,334),(656,84,336))
SHELTER=((460,85,151),(452,85,156),(451,86,164),(451,86,179),(455,86,187))

def digest(v):return sha256(v).hexdigest()

def read_prior(raw,neutral,redwater,freight,owner):
    if digest(raw)!=MASK_SHA:raise ValueError('Realm mask not the pinned macro reservation')
    sources=[]
    for folder,prefix,expected in [(neutral,'Threshold-Archive',ARCHIVE_PAIR),(redwater,'Redwater-Join',REDWATER_PAIR)]:
        m=(folder/f'{prefix}-Neutral-Mask.json').read_bytes()
        j=(folder/f'{prefix}-Neutral-Job.json').read_bytes()
        if (digest(m),digest(j))!=expected:raise ValueError('Prior neutral source drift')
        sources.append(archive.validate_export(raw,m,json.loads(j),owner))
    p=(freight/'Stormlee-Reedglass-Approach-Proof.json').read_bytes()
    if digest(p)!=FREIGHT_PROOF or tuple(json.loads(p)['start'])!=END:
        raise ValueError('Wrong prior Stormlee route proof')
    names=sorted(freight.glob('freight_*.json'))
    summaries=[];existing={}
    for file in names:
        b=file.read_bytes();j=json.loads(b)
        summaries.append(file.stem+':'+digest(b)+'\n')
        if j['mask_sha256']!=MASK_SHA or j['job_id']!=file.stem or not j['private_test']:
            raise ValueError('Prior freight stage is not exact')
        for ch in j['chunks']:
            if ch['realm']!='zapdos':raise ValueError('Prior realm ownership drift')
            for x,z,a,b,m in ch['columns']:
                x+=16*ch['cx'];z+=16*ch['cz']
                if geo.realm_at(owner,x,z)!='zapdos':raise ValueError('Prior freight taxon outside mask')
                for y in range(a,b+1):
                    if (x,y,z) in existing:raise ValueError('Prior freight overlap')
                    existing[x,y,z]=m
    if digest(''.join(summaries).encode())!=FREIGHT_SET:raise ValueError('Exact prior freight band set not found')
    old={}
    for d in (*sources,existing):
        if {(x,z) for x,_,z in d}&{(x,z) for x,_,z in old}:raise ValueError('Earlier sources overlap columns')
        old.update(d)
    return old, sources[0], existing

def lab(x,z):
    cx=x//16;cz=z//16
    return any(cx*16<=c and cx*16+15>=a and cz*16<=d and cz*16+15>=b
               for a,b,c,d in archive.CORE_EXCLUSIONS)

def author(owner,prior):
    occupied={(x,z) for x,y,z in prior}
    main=cross(KNOTS);side=cross(SHELTER)
    layers={**main,**side}
    if any(lab(x,z) or (x,z) in occupied or geo.realm_at(owner,x,z) not in ('central','zapdos')
           for x,z in layers):raise ValueError('Path overlaps old property or a Lab')
    best={}
    for (x,z),y in layers.items():
        for u in range(x-13,x+14):
            for v in range(z-13,z+14):
                if (u,v) in occupied or lab(u,v):continue
                realm=geo.realm_at(owner,u,v)
                if realm not in ('central','zapdos'):continue
                d=hypot(x-u,z-v)
                if d>9.4+2.15*sin(x*.112-z*.068):continue
                item=(d,y,x,z,realm)
                if (u,v) not in best or item<best[u,v]:best[u,v]=item
    new={'central':{},'zapdos':{}}
    # Sloped shelf and irregular shoulders; fixed road center is no-jump.
    # South-facing quarry scree remains below the path; dry northern wind lip
    # rises in scattered exposed knobs rather than a continuous retaining wall.
    for (x,z),(d,y,u,v,k) in best.items():
        flank=z-v+.28*(x-u)
        wind=5.4+1.55*sin(x*.038-z*.025)
        leeward=-4.4+1.35*sin(x*.054+z*.031)
        shoulder=(wind if flank>0 else leeward)*ease((d-1.45)/7.8)
        drift=1.35*sin(x*.16+z*.18)*ease((d-1.5)/8.6)
        top=round(y-1+shoulder+drift)
        if (x,z) in layers:top=layers[x,z]-1
        cap='polished_tuff' if d<1.35 else ('andesite' if flank>0 else 'gravel')
        # No gravity blocks in sparse installation: use dry tuff for scree.
        if cap=='gravel':cap='tuff'
        if d>4 and flank>2 and sin((x+z*.39)*.117)>.69:cap='basalt'
        if k=='central':cap={'andesite':'tuff','basalt':'smooth_basalt'}.get(cap,cap)
        for h in range(top-5,top+1):
            new[k][x,h,z]=cap if h==top else ('andesite' if h==top-1 and k=='zapdos' else 'stone')
    return main,side,new

def neutral_export(raw,land,owner):
    bits=defaultdict(lambda:[0]*16);staged=defaultdict(list)
    for (x,y,z),m in sorted(land.items()):
        if geo.realm_at(owner,x,z)!='central' or lab(x,z):raise ValueError('Neutral overlap')
        cx,lx=divmod(x,16);cz,lz=divmod(z,16)
        bits[cx,cz][lz]|=1<<lx
        ops=staged[cx,cz]
        if ops and ops[-1][:2]==[lx,lz] and ops[-1][3]==y-1 and ops[-1][4]==m:ops[-1][3]=y
        else:ops.append([lx,lz,y,y,m])
    mask=dict(schema='origins.world-zero.neutral-mask.v1',chunk_size=16,jurisdiction='central',pinned_realm_mask_sha256=MASK_SHA,
              chunks=[dict(cx=x,cz=z,rows=[f'{v:04x}' for v in bits[x,z]]) for x,z in sorted(bits)])
    encoded=(json.dumps(mask,separators=(',',':'))+'\n').encode()
    job=dict(schema='origins.world-zero.neutral-job.v1',jurisdiction='central',private_test=True,
              neutral_mask_sha256=digest(encoded),pinned_realm_mask_sha256=MASK_SHA,
              chunks=[dict(cx=x,cz=z,columns=ops) for (x,z),ops in sorted(staged.items())])
    if archive.validate_export(raw,encoded,job,owner)!=land:raise ValueError('Neutral replay differs')
    return encoded,job

def build(raw,neutral,redwater,freight,court=None):
    owner,overlap=geo.ownership(json.loads(geo.PLAN.read_text()))
    if overlap:raise ValueError('Current contours conflict')
    prior,old_archive,old_freight=read_prior(raw,neutral,redwater,freight,owner)
    if OLD_WEST not in archive.vox_dist(old_archive,START) or OLD_EAST not in archive.vox_dist(old_freight,END):
        raise ValueError('A physical earlier anchor vanished')
    court_cells={}
    if court is not None:
        payload=court.read_bytes()
        if digest(payload)!=COURT_JOB:raise ValueError('Wrong independently authored Stormlee court')
        job=json.loads(payload)
        original={(x,z) for x,y,z in prior}
        for chunk in job['chunks']:
            if chunk['realm']!='zapdos':raise ValueError('Court realm mismatch')
            for x,z,lo,hi,m in chunk['columns']:
                x+=16*chunk['cx'];z+=16*chunk['cz']
                if (x,z) in original or lab(x,z) or geo.realm_at(owner,x,z)!='zapdos':
                    raise ValueError('Court cannot occupy a prior or foreign column')
                for y in range(lo,hi+1):
                    if (x,y,z) in court_cells:raise ValueError('Court column-overlap')
                    court_cells[x,y,z]=m
        if COURT_SPAWN not in archive.vox_dist({**prior,**court_cells},END):
            raise ValueError('Court does not join old Stormlee start')
    main,side,new=author(owner,{**prior,**court_cells})
    scene={**prior,**new['central'],**new['zapdos'],**court_cells}
    forward=archive.vox_dist(scene,START);back=archive.vox_dist(scene,END)
    for lane in (main,side):
        for (x,z),y in lane.items():
            if (x,y,z) not in forward or (x,y,z) not in back:
                raise ValueError(f'Unreachable dry center line {(x,y,z)}')
    if forward[END]!=back[START]:raise ValueError('Nonreciprocal pass')
    ordered=[(x,y,z,geo.realm_at(owner,x,z)) for (x,z),y in main.items()]
    border=[((x,y,z),(a,b,c)) for (x,y,z,k),(a,b,c,j) in zip(ordered,ordered[1:]) if k!=j]
    if border!=[BOUNDARY]:raise ValueError(f'Unexpected ownership handoff {border}')
    bands={}
    for (x,y,z),m in new['zapdos'].items():
        slot=(x//16-14)//7+1
        bands.setdefault(f'folded_slate_{slot:02d}',{})[x,y,z]=m
    mask,neutral_job=neutral_export(raw,new['central'],owner)
    jobs={k:sparse.job_for('zapdos',k,v,raw) for k,v in sorted(bands.items())}
    report=dict(name='Folded Slate Road',status='physical_join_existing_stormlee_route_anchor_private_not_installed',
        source=START,target=END,existing_neutral_contact=OLD_WEST,existing_zapdos_contact=OLD_EAST,
        ownership_transition=BOUNDARY,steps=forward[END],reverse_steps=back[START],shelter_turnout=SHELTER[2],
        shelter_steps=forward[SHELTER[2]],reference_s=round(forward[END]/geo.PACE,1),
        known_old_columns=len({(x,z) for x,y,z in prior}),overwritten_columns=0,
        new_dry_neutral_voxels=len(new['central']),new_dry_zapdos_voxels=len(new['zapdos']),
        zapdos_jobs=list(jobs),realm_mask_sha256=MASK_SHA,lab_changes=0,
        scope='Existing macro Stormlee route anchor only; not a claim of a Stormlee spawn court connection or game installation.')
    if court_cells:
        court_reverse=archive.vox_dist(scene,COURT_SPAWN)
        if forward.get(COURT_SPAWN)!=court_reverse.get(START) or COURT_SPAWN not in forward:
            raise ValueError('Court replay is not reciprocal')
        report.update(court_spawn=COURT_SPAWN,steps_to_court=forward[COURT_SPAWN],court_reverse_steps=court_reverse[START],
                      court_source_sha256=COURT_JOB,court_overwrite_columns=0,
                      scope='Physical reciprocal connection to the separately authored canonical Stormlee court; private offline geometry only.')
    return mask,neutral_job,jobs,report

def main():
    p=argparse.ArgumentParser()
    for k in ('mask','neutral','redwater','freight','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--court',type=Path,help='Optional exact separate Stormlee courtyard job for replay, never rewritten.')
    a=p.parse_args();raw=a.mask.read_bytes()
    if raw[:2]==b'\x1f\x8b':raw=gzip.decompress(raw)
    mask,neutral,jobs,report=build(raw,a.neutral,a.redwater,a.freight,a.court)
    a.out.mkdir(parents=True,exist_ok=True)
    (a.out/'Folded-Slate-Neutral-Mask.json').write_bytes(mask)
    def emit(name,data,indent=None):(a.out/name).write_text(json.dumps(data,ensure_ascii=False,indent=indent,separators=None if indent else (',',':'))+'\n')
    emit('Folded-Slate-Neutral-Job.json',neutral)
    for key,j in jobs.items():emit(key+'-Sparse-Job.json',j)
    emit('Threshold-Stormlee-Proof.json',report,2)
    print(json.dumps(report,ensure_ascii=False))

if __name__=='__main__':main()
