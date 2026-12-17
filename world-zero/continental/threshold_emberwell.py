"""Physical Confluence to Emberwell join, no live migration or install."""
import argparse
from collections import defaultdict
from hashlib import sha256
import gzip
import json
from math import hypot,sin
from pathlib import Path

import continental as geo
import freight_and_outwash as sparse
from moraine_seam import cross,ease
from moraine_approach import through_surface
import threshold_archive as archive

ARCHIVE=archive.ARCHIVE
SOUTH=archive.SOUTH_END
EMBER=(-896,102,605)
NEUTRAL_EDGE=(-141,79,301)
REALM_EDGE=(-887,97,605)
BOUNDARY=((-147,79,301),(-148,79,301))
KNOTS=((-142,79,301),(-151,79,301),(-171,79,316),(-197,81,319),
       (-226,81,351),(-257,82,363),(-282,83,387),(-315,83,383),
       (-343,84,405),(-388,86,410),(-414,87,439),(-450,88,446),
       (-490,89,433),(-521,89,456),(-556,91,466),(-578,93,498),
       (-616,93,518),(-652,94,523),(-685,95,549),(-728,95,557),
       (-759,95,570),(-807,96,579),(-837,96,601),(-864,97,598),(-879,97,605),
       (-886,97,605))
LOOK=((-414,87,439),(-409,89,458),(-421,89,471),(-432,90,475))
NEUTRAL_MASK_SHA='56ba8d194f29ab94bf3fb9863f9f6d3c4d820a62e23cd048beb2f57e187d1fd2'
NEUTRAL_JOB_SHA='721042ba7160cc7a2dc83943782249543c2f86c85b33d24a1298944351c284d4'
ASHFORD_PROOF_SHA='accb8a11330ad05c3afcb207263fa34109f144886d063d9bc0e1048c103fd606'
ASHFORD_ALL_SHA='4cefcfda9433c394d90722a0300964e1f27ca1eb2849686f131e517d6ac5420a'
ASHFORD_GATE_SHA='7d33a452487fc6e1848d8e07e2e45485a1a75a1780050b0f3281a9143331a082'
REALM_SHA='7c98557263b003b069171d5923f07ac39300d8725d710da63dd6f4cd78b2ea2c'


def read_earlier(raw,neutral_mask,neutral_job,ashford,owner):
    if (sha256(raw).hexdigest(),sha256(neutral_mask).hexdigest(),sha256(neutral_job).hexdigest())!=(REALM_SHA,NEUTRAL_MASK_SHA,NEUTRAL_JOB_SHA):
        raise ValueError('Wrong original realm or archive input digest')
    neutral=archive.validate_export(raw,neutral_mask,json.loads(neutral_job),owner)
    proof_data=(ashford/'ashford-corridor-proof.json').read_bytes()
    if sha256(proof_data).hexdigest()!=ASHFORD_PROOF_SHA:raise ValueError('Wrong exact Ashford geometry proof')
    proof=json.loads(proof_data)
    realm={};digests=[]
    for k in proof['jobs']:
        name=k['id']; job=(ashford/f'{name}.json').read_bytes()
        if name=='ashford_gate' and sha256(job).hexdigest()!=ASHFORD_GATE_SHA:
            raise ValueError('Emberwell approach occupation must be exact')
        digests.append(name+':'+sha256(job).hexdigest()+'\n')
        obj=json.loads(job)
        if obj['mask_sha256']!=REALM_SHA or obj['job_id']!=name or not obj['private_test']:
            raise ValueError('Ashford staged job identity mismatch')
        for b in obj['chunks']:
            if b['realm']!='moltres':raise ValueError('Ashford job is not Moltres')
            for x,z,a,c,m in b['columns']:
                x+=16*b['cx'];z+=16*b['cz']
                if geo.realm_at(owner,x,z)!='moltres':raise ValueError('Prior Ashford job outside owner')
                for y in range(a,c+1):
                    if (x,y,z) in realm:raise ValueError('Prior Ashford job overlap')
                    realm[x,y,z]=m
    if sha256(''.join(digests).encode()).hexdigest()!=ASHFORD_ALL_SHA:
        raise ValueError('Full prior Ashford source contains modified job')
    return neutral,realm


def surface(v):
    t={}
    for x,y,z in v:t[x,z]=max(y,t.get((x,z),y))
    return t


def blocks(owner,neutral,realm):
    n=surface(neutral);m=surface(realm);protected=set(n)|set(m)
    main,look=cross(KNOTS),cross(LOOK)
    start=through_surface(n,SOUTH,NEUTRAL_EDGE)
    end=through_surface(m,REALM_EDGE,EMBER)
    path={**start,**main,**end};floor={**main,**look}
    best={}
    for (x,z),y in floor.items():
        for u in range(x-12,x+13):
            for v in range(z-12,z+13):
                if (u,v) in protected:continue
                owner_key=geo.realm_at(owner,u,v)
                if owner_key not in ('central','moltres'):continue
                d=hypot(x-u,z-v)
                if d>8.5+2.3*sin(x*.096+z*.171):continue
                cand=d,y,x,z,owner_key
                if (u,v) not in best or cand<best[u,v]:best[u,v]=cand
    additions={'central':{},'moltres':{}}
    for (x,z),(d,y,u,v,k) in best.items():
        flank=(z-v)+(x-u)*.23
        relief=(4 if flank>0 else -6)*ease((d-1.4)/7)
        texture=1.2*sin(x*.185+z*.11)*ease((d-1.8)/9)
        top=round(y-1+relief+texture)
        if (x,z) in floor:top=floor[x,z]-1
        for h in range(top-6,top+1):
            base='stone' if k=='central' else ('terracotta' if (h+int(x*.04))%7<2 else 'tuff')
            top_mat='polished_tuff' if d<1.7 else 'tuff'
            if k=='moltres' and d>4.5 and flank<0:top_mat='terracotta'
            additions[k][x,h,z]=top_mat if h==top else base
    if protected&{(x,z) for a in additions.values() for x,y,z in a}:raise ValueError('Potential overwrite of either prior site')
    return additions,path,look


def neutral_export(raw,land,rows):
    bits=defaultdict(lambda:[0]*16)
    staged=defaultdict(list)
    for (x,y,z),material in sorted(land.items()):
        if geo.realm_at(rows,x,z)!='central':raise ValueError('Moltres block in neutral extension')
        a,u=divmod(x,16);b,v=divmod(z,16)
        bits[a,b][v]|=1<<u
        col=staged[a,b]
        if col and col[-1][:2]==[u,v] and col[-1][3]+1==y and col[-1][4]==material:
            col[-1][3]=y
        else:col.append([u,v,y,y,material])
    m=dict(schema='origins.world-zero.neutral-mask.v1',chunk_size=16,jurisdiction='central',
        pinned_realm_mask_sha256=sha256(raw).hexdigest(),
        chunks=[dict(cx=x,cz=z,rows=[f'{r:04x}' for r in bits[x,z]]) for x,z in sorted(bits)])
    encoded=(json.dumps(m,separators=(',',':'))+'\n').encode()
    job=dict(schema='origins.world-zero.neutral-job.v1',jurisdiction='central',private_test=True,
        neutral_mask_sha256=sha256(encoded).hexdigest(),pinned_realm_mask_sha256=sha256(raw).hexdigest(),
        chunks=[dict(cx=x,cz=z,columns=ops) for (x,z),ops in sorted(staged.items())])
    if archive.validate_export(raw,encoded,job,rows)!=land:raise ValueError('Neutral job replay mismatch')
    return encoded,job


def make(raw,neutral_mask,neutral_job,ashford):
    rows,ov=geo.ownership(json.loads(geo.PLAN.read_text()))
    if ov:raise ValueError('Original territory contours now overlap')
    neutral,realm=read_earlier(raw,neutral_mask,neutral_job,ashford,rows)
    new,path,look=blocks(rows,neutral,realm)
    world={**neutral,**realm,**new['central'],**new['moltres']}
    forward=archive.vox_dist(world,ARCHIVE);reverse=archive.vox_dist(world,EMBER)
    for f in (forward,reverse):
        for lane in (path,look):
            missing=[(x,y,z) for (x,z),y in lane.items() if (x,y,z) not in f]
            if missing:raise ValueError(('Physically disconnected',len(missing),missing[:7]))
    if forward[EMBER]!=reverse[ARCHIVE]:raise ValueError('Route not reciprocal')
    keys=[geo.realm_at(rows,x,z) for x,z in path]
    if [k for i,k in enumerate(keys) if i==0 or keys[i-1]!=k]!=['central','moltres']:
        raise ValueError('Route changes ownership other than at canonical south boundary')
    for i,p in enumerate(path):
        if keys[i]=='moltres':
            x,z=p
            if (x,path[p],z)!=BOUNDARY[-1]:raise ValueError('Boundary moved')
            break
    jobs={}
    for (x,y,z),b in new['moltres'].items():
        idx=(-1-x//16-8)//9
        jobs.setdefault('redwater_'+str(idx+1).zfill(2),{})[x,y,z]=b
    if not all(len(v)<55_000 for v in jobs.values()):raise ValueError('Bulk realm job forbidden')
    m,j=neutral_export(raw,new['central'],rows)
    report=dict(status='exact_physical_join_neutral_to_moltres_not_installed',source=list(ARCHIVE),prior_south=list(SOUTH),
        target=list(EMBER),neutral_old_contact=list(NEUTRAL_EDGE),moltres_old_contact=list(REALM_EDGE),
        ownership_transition=[list(x) for x in BOUNDARY],steps=forward[EMBER],reverse_steps=reverse[ARCHIVE],
        physical_reference_s=round(forward[EMBER]/geo.PACE,1),lookout=list(LOOK[-1]),steps_to_lookout=forward[LOOK[-1]],
        new_neutral_voxels=len(new['central']),new_moltres_voxels=len(new['moltres']),old_neutral_voxels=len(neutral),
        original_realm_mask_sha=REALM_SHA,old_moltres_voxels=len(realm),new_bands=list(sorted(jobs)),
        realm_lab_unchanged=True,private_geometry_only=True)
    return m,j,report,jobs


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('mask','neutral-mask','neutral-job','ashford-dir','out'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--band')
    a=p.parse_args();raw=a.mask.read_bytes()
    if raw[:2]==b'\x1f\x8b':raw=gzip.decompress(raw)
    m,j,r,b=make(raw,a.neutral_mask.read_bytes(),a.neutral_job.read_bytes(),a.ashford_dir)
    if a.band and a.band not in b:p.error('Pick one of '+', '.join(b))
    a.out.mkdir(parents=True,exist_ok=True)
    (a.out/'Redwater-Join-Neutral-Mask.json').write_bytes(m)
    (a.out/'Redwater-Join-Neutral-Job.json').write_text(json.dumps(j,separators=(',',':'))+'\n')
    (a.out/'Threshold-Emberwell-Proof.json').write_text(json.dumps(r,indent=2)+'\n')
    if a.band:
        v=sparse.job_for('moltres',a.band,b[a.band],raw)
        (a.out/f'Emberwell-{a.band}-Sparse-Job.json').write_text(json.dumps(v,separators=(',',':'))+'\n')
    print(r)


if __name__=='__main__':main()
