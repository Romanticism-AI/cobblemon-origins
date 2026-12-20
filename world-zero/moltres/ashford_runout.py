"""Continuous low ash outwash on the old road edge; split from the throat study."""
from argparse import ArgumentParser
from collections import deque
from hashlib import sha256
import json
from math import dist,exp,pi,sin
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

W=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(W/p) for p in ('','wildlife','continental','platform','qa')]
from ashford_channel import OUTWASH,ease,interpolate
from ashford_lower_wash import BED,HOST,MINE,NORTH,NUMEL,QUARRY,SOUTH,STAND,measure,read
from ashford_wash_entrances import sculpt
from dove_gully_native_join import audit,need,stance_graph,walk
from dove_gully_west_bank import connected_columns,tops
from freight_and_outwash import job_for,mask_lookup
from galespine_lee_spall import first_hit
from offline_anvil import export
from sparse_world import bounded_read,strict

Z0,Z1=690,825
WINDOW=(-1670,-1505,685,831)
D=((1,0),(-1,0),(0,1),(0,-1))

def grade(old,mask):
    skin=tops(old)
    seam={}
    for z in range(Z0-3,Z1+3):
        xs=[x for x in range(-1570,-1500) if (x,z) in skin]
        need(bool(xs),'Existing southwest rim incomplete')
        x=min(xs);seam[z]=(x,skin[x,z])
    add={};top={}
    for z in range(Z0,Z1):
        x,h=seam[z]
        median=sorted(seam[j][1] for j in range(z-3,z+4))[3]
        lens=sin(pi*(z-Z0+1)/(Z1-Z0+1))
        width=round((77+9*sin((z-716)/11)+4*sin((z-722)/4))*lens**.83)
        center=-1586+.30*(z-750)+6*sin((z-746)/19)
        for d in range(1,width+1):
            u=x-d
            if (u,z) in skin:break
            rows=mask.get((u//16,z//16))
            if not rows or not ((rows[z%16]>>(u%16))&1):break
            need(WINDOW[0]<=u<=WINDOW[1],'Runout exceeds authorized comparison window')
            # Lower terrace is one continuous diagonal swale. Two offset
            # tributary sediment fans follow different axes and leave a
            # stitched, low west shoulder, not a standing mound.
            drift=u-center
            swale=6.1*exp(-(drift/8.8)**2)
            fan_a=6*exp(-((u+1573+.28*(z-723))/17)**2-((z-724)/18)**2)
            fan_b=7*exp(-((u+1600-.45*(z-793))/23)**2-((z-784)/26)**2)
            inland=2.3*sin((z-710)/24)+.81*sin((u+z)/9)+.95*sin((u-2*z)/16)
            out_terrace=5.4*ease((-drift-4)/37)
            base=85+inland+fan_a+fan_b+out_terrace-swale
            h0=h+(median-h)*ease(d/11)
            y=round((h0-1)*(1-ease(d/23))+base*ease(d/23))
            top[u,z]=y
            spread=sin((u+z*.52)/8)+.58*sin((u-z*.31)/4.4)
            near=d<6
            if near or (fan_a+fan_b>3 and spread>.05):mat='terracotta'
            elif swale>2.7:mat='tuff' if spread>-.65 else 'andesite'
            elif spread>.86 and d>11:mat='basalt'
            elif spread<-.88 and d>14:mat='stone'
            else:mat='tuff'
            if 3<d<13 and spread>.89 and max(fan_a,fan_b)>3.5:mat='calcite'
            for lift in range(y-12,y+1):
                add[u,lift,z]=mat if lift==y else ('stone' if lift<y-8 else 'tuff')
    need(4000<=len(top)<=10000 and connected_columns(top),'Runout must be contiguous and broad')
    roots={p for p in add if any((p[0]+a,p[1],p[2]+b) in old for a,b in D)}
    seen=set(roots);queue=deque(roots)
    while queue:
        x,y,z=queue.popleft()
        for p in ((x+1,y,z),(x-1,y,z),(x,y,z+1),(x,y,z-1),(x,y+1,z),(x,y-1,z)):
            if p in add and p not in seen:seen.add(p);queue.append(p)
    need(seen==add.keys() and len(roots)>=650,'Runout has floating geology')
    return add,top,roots


def build(bundle,mask,out,java,jar):
    need(not out.exists() and not out.is_symlink(),'Expected absent output')
    old,sig=read(bundle);raw=bounded_read(mask)
    near,near_report=sculpt(old)
    add,top,roots=grade(near,mask_lookup(strict(raw),'moltres'))
    after=near|add
    # This designed alternate can affect shortest travel, but cannot
    # change any old occupied terrain or invalidate the approved old treads.
    before=measure(old)
    road=[p for p in interpolate(OUTWASH) if 708<=p[2]<=788]
    ga,gb=stance_graph(old),stance_graph(after)
    for r in (road,before['northRetreat'],before['southRetreat']):
        need(all(p[1] in gb.get(p[::2],()) for p in r),'Old signed dry stance changed')
        need(all(sum(abs(p[i]-q[i]) for i in (0,2))==1 and abs(p[1]-q[1])<=1 and
                 (p[0],min(p[1],q[1])+2,p[2]) not in after and (q[0],min(p[1],q[1])+2,q[2]) not in after
                 for p,q in zip(r,r[1:]) if p[1]!=q[1]),'Original rising route headroom changed')
    m={}
    for p,q,label in ((NUMEL,QUARRY,'Numel to quarry'),(NUMEL,BED,'Numel to wash'),
                       (BED,QUARRY,'wash to quarry'),(NORTH,SOUTH,'across old wash road')):
        _,u=walk(old,ga,p);_,v=walk(after,gb,p)
        m[label]=[u[q],v[q],v[q]-u[q]]
    need(-65<=m['Numel to quarry'][2]<=0,'Alternate was too large for this pre-L3 leg')
    xyz={q[::2] for q in road+before['northRetreat']+before['southRetreat']}
    need(not xyz&top.keys(),'New basin overlaps the old signed road')
    need(all(dist(pos,QUARRY)>400 for pos in add),'Outwash enters dungeon world space')
    for p in (BED,MINE,HOST,STAND):
        x,y,z=p
        need(all(old.get((x,y+i,z))==after.get((x,y+i,z)) for i in (-1,0,1,2)),
             'Runout changes exact habitat or Copper work profile')
    _,distance=walk(after,stance_graph(after),STAND)
    views=[]
    for p in (NORTH,SOUTH,STAND):
        eye=(p[0]+.5,p[1]+1.62,p[2]+.5)
        at=[(-1605,y,z+.5) for z in (714,728,744,759,779) for y in (78,83,88,93)]
        hits=sum(first_hit(after,eye,q) in add for q in at)
        views.append({'feet':p,'newFirstHits':hits,'rays':len(at)})
    need(sum(v['newFirstHits'] for v in views)>=20,'New earth not visible from intended old angle')
    proof=dict(variant='combined low runout and separately tested near-throat',
        sourceSHA256=sig,newRunoutColumns=len(top),newRunoutDryBlocks=len(add),
        rootedOldVoxelContacts=len(roots),visibleRays=views,
        nearThroatMaterialChanges=near_report['colorChanges'],
        nearThroatOffRouteRecesses=near_report['offRouteErodedBlocks'],
        nearThroatRootedBlocks=near_report['newRootedCheekVoxels'],
        nearThroatVisibleTreads={k:v['visibleChangedTreads'] for k,v in near_report['cue'].items()},
        accessibleNewColumns=len({p[::2] for p in distance if p[::2] in top}),
        traversalComparisons=m,oldSignedThroughAndRetreatStancesPreserved=True,
        newColumnsReachNoCanonicalDungeon=True,retreat=[len(before[k])-1 for k in ('northRetreat','southRetreat')],
        installed=False,serverStarted=False,clientVerified=False)
    a,b,c,d=WINDOW
    def local(voxels):return {p:m for p,m in voxels.items() if a<=p[0]<=b and c<=p[2]<=d}
    with TemporaryDirectory(dir=out.parent,prefix='.ashford-runout-') as tmp:
        work=Path(tmp)/'review';work.mkdir()
        for key,model in (('before',old),('candidate',after)):
            (work/f'{key}-window-job.json').write_text(json.dumps(job_for('moltres','runout_'+key,local(model),raw),
                        separators=(',',':'))+'\n')
        pack=work/'Ashford-Low-Runout-Local-OFF.zip'
        r=export(mask,[work/'candidate-window-job.json'],pack);audit(pack,java,jar)
        proof.update(archiveSHA256=sha256(pack.read_bytes()).hexdigest(),localChunks=r['terrain_chunks'],
                     localDryBlocks=r['dry_blocks'],nativeOfflineRead=True)
        (work/'Ashford-Low-Runout-Proof.json').write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n')
        need(not out.exists() and not out.is_symlink(),'Output appeared during audit')
        work.rename(out)
    return proof


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ('terrain','mask','out','server-jar'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--java',default='java')
    a=p.parse_args()
    print(json.dumps(build(a.terrain,a.mask,a.out,a.java,a.server_jar),indent=2))
