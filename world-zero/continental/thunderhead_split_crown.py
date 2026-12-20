"""An asymmetric broken sky altar behind Thunderhead Array's dry guardian bowl."""
from argparse import ArgumentParser
from gzip import decompress
import json
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/x) for x in ('platform','wildlife','qa','qa/gameplay')]
from rimecross_valley import MASK,digest,distances,floors,neighbors,pinned,read,req,top,write_packets,zip_item
from thunderhead_campaign_plan import rise_has_clearance
from thunderhead_array_l10 import ANCHORS,MAIN,LEE,RETURN,ROAD,CONTACT,JOIN
from moraine_seam import cross
from outwash_starter_habitats import voxels_between
import sparse_world as sparse

HOST='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
NATIVE='50310239213132bb100774c72d2263262e3a62bf3e2db87bea4f5b51e38cb3a0'
JOB='ca076a661c89788f526bb9a7265171bf37518f5f44a963d943af635913182f24'
PROOF='c3959864b00aa8c58aa249a477f169b4beda8d3fe1a561ae3f5c2cd4252b484a'
REGION='region/r.3.-2.mca'
RC=(3,-2)
# Back of the arena, with a broad northern wing, narrow broken southern wing
# and exposed sky in the original cleft. Each row is a hand-scored section,
# not a mirrored silhouette nor an axis-aligned retaining wall.
# z, far support x, crown nose x, wing crest y
NORTH=((-931,1906,1908,145),(-930,1905,1908,146),(-929,1904,1908,148),
       (-928,1904,1908,149),(-927,1904,1909,150),(-926,1903,1909,151),
       (-925,1903,1909,150),(-924,1903,1909,149),(-923,1904,1909,148),
       (-922,1904,1909,146),(-921,1903,1908,144))
SOUTH=((-917,1904,1908,145),(-916,1904,1908,147),(-915,1903,1909,149),
       (-914,1903,1909,150),(-913,1903,1908,151),(-912,1903,1908,150),
       (-911,1904,1908,148),(-910,1904,1908,147),(-909,1905,1907,146))
VIEWS={'array-threshold':(ANCHORS['combine'],(1907.9,145,-920.9)),
       'guardian-ground':(ANCHORS['guardian'],(1907.7,146,-922.3)),
       'lee-return':((1913,138,-914),(1907.2,146,-920.7))}
OLD_RAYS=(((1956.5,138.62,-917.5),(1952.5,138.63,-917.5)),
          ((1927.5,139.62,-918.5),(1924.5,139.63,-917.5)))


def eye(k):return k[0]+.5,k[1]+1.62,k[2]+.5


def first(b,a,c):return next((p for p in voxels_between(a,c) if p in b),None)


def monument(old):
    t=top(old);art={}
    for section in (NORTH,SOUTH):
        for i,(z,x0,x1,crest) in enumerate(section):
            for x in range(x0,x1+1):
                if x>=1908 and (x-1913)**2+(z+918)**2<=25:continue
                k=x,z
                req(k in t,'Original solid rim absent at a crown footing')
                # Coarse plinth, three setback levels, and foot-like wide
                # masonry knees. Leave the pre-existing basin lamps intact.
                foot=t[k]
                if foot>137 and old[x,foot,z]=='copper_block':
                    continue
                ridge=x0+int(i>2)+int(i>5)
                height=crest-abs(x-ridge)-int(x>ridge)
                if x==x1:height=min(height,foot+(3 if i%3!=1 else 4))
                for y in range(foot+1,height+1):
                    relief=height-y
                    if relief==0:
                        mat='tuff_bricks' if abs(x-ridge)<=1 else 'polished_tuff'
                    elif x==x1 or x==x1-1:
                        mat='tuff_bricks' if y%4==0 else 'polished_tuff'
                    else:
                        mat='basalt' if relief<3 else 'tuff'
                    art[x,y,z]=mat
    # A pre-collapse carved panel survived as four offsets across the
    # eastern faces. The two portions almost connect, but the torn
    # narrow central gap exposes the old weathered slope between them.
    seam={-929:(145,),-928:(145,146),-927:(144,145),-926:(143,144),
          -925:(143,),-924:(143,144),-923:(143,144),-922:(142,143),
          -921:(141,142),-917:(141,),-916:(142,143),-915:(143,),
          -914:(143,144),-913:(144,145),-912:(145,),-911:(144,145)}
    pale={(-929,145),(-927,144),(-924,144),(-922,142),(-916,143),(-913,145),(-911,145)}
    east={}
    for x,y,z in art:
        if (x+1,y,z) not in old and (x+1,y,z) not in art:
            east[y,z]=max(east.get((y,z),x),x)
    for (y,z),x in east.items():
        if y in seam.get(z,()):
            art[x,y,z]='yellow_terracotta' if (z,y) in pale else 'copper_block'
        elif y in (141,146) and z%3!=0:
            art[x,y,z]='andesite' if y==141 else 'tuff_bricks'
        elif z in (-929,-927,-922,-916,-913,-909) and y%3==0:
            art[x,y,z]='tuff_bricks'
    return art


def check(old,art,owned):
    after=old|art
    req(not old.keys()&art.keys(),'An old solid block would be altered')
    req(all(k[::2] in owned and k[0]<=1909 for k in art),'Crown escaped its historical west shoulder')
    signed=[[(x,y,z) for (x,z),y in cross(seq).items()] for seq in (MAIN,LEE,RETURN)]
    anchors=set(ANCHORS.values())|{ROAD,CONTACT,JOIN}
    pads={(x+i,y+h,z+j) for x,y,z in anchors for i in (-1,0,1) for j in (-1,0,1) for h in (-1,0,1,2)}
    paths={(x,y+h,z) for seq in signed for x,y,z in seq for h in (-1,0,1,2)}
    req(not art.keys()&(paths|pads),'Signed route or guardian/control space would change')
    start=ANCHORS['guardian']
    # Keep the complete flat five-block combat footprint, not only the
    # exact signed guardian cell or its 3x3 release witness.
    sx,sy,sz=start
    arena={(sx+x,sy+h,sz+z) for x in range(-5,6) for z in range(-5,6)
           if x*x+z*z<=25 for h in (-1,0,1,2,3)}
    req(not art.keys()&arena,'The guardian arena footprint changed')
    f,g=floors(old),floors(after)
    a,b=distances(old,f,start),distances(after,g,start)
    for seq in signed:
        for u,v in zip(seq,seq[1:]):
            req(v in neighbors(after,g,u) and u in neighbors(after,g,v),'Signed crossing ceased to be reciprocal')
            for low,high in ((u,v),(v,u)):
                req(high[1]<=low[1] or rise_has_clearance(after,low,high),'Signed ascent has less physical clearance')
    req(all(q in a and b.get(q)==a[q] for q in anchors|set(sum(signed,[]))),'Signed route distances altered')
    for k in ('test','lee_sill','guardian'):
        x,y,z=ANCHORS[k]
        req(not any((x,h,z) in after for h in range(y+1,165)),'A signed sky-facing control was roofed')
    # Prior paired/solo approach eyes and intentional old barrier first hit.
    role=tuple(ANCHORS[k] for k in ('entry','prepare','test','lee_sill','combine','guardian','record','return_'))
    old_rays={}
    for u,v in (*OLD_RAYS,*((eye(u),eye(v)) for i,u in enumerate(role) for v in role[i+1:])):
        hit=first(old,u,v)
        req(first(after,u,v)==hit,'An original direct approach or control-to-control view changed')
        old_rays[str(u)+'→'+str(v)]=hit
    escape=[]
    for cells in (old,after):
        closed=cells|{(x,y,z):'stone' for x in range(1922,1925) for z in range(-922,-914) for y in range(138,143)}
        q=distances(closed,floors(closed),start)
        req(all(k in q for k in (*signed[2],ROAD)),'Independent gate-blocked dry return failed')
        escape.append({str(k):q[k] for k in (*signed[2],ROAD)})
    req(escape[0]==escape[1],'Emergency return distances changed')
    new_sight={}
    for name,(feet,target) in VIEWS.items():
        req(feet in a and feet in b,'Camera is not a real standing eye')
        # Sightproof several points spread over the two wings; static
        # windows are not a client render or motion check.
        hits={p for ii in range(-8,9) for jj in range(-4,5)
              if (p:=first(after,eye(feet),(target[0],target[1]+jj,target[2]+ii))) in art}
        req(len(hits)>=4,f'New crown does not resolve from {name}')
        new_sight[name]=sorted(hits)
    lost=set(a)-set(b);fresh=set(b)-set(a)
    req(all(x<=1910 and -934<=z<=-907 for x,_,z in lost|fresh),'Crown altered travel outside its west shoulder')
    return dict(signedSamples=[len(s) for s in signed],protectedCells=len(pads|paths),oldStances=len(a),
                removedRimStances=len(lost),newRimStances=len(fresh),priorControlAndApproachRays=old_rays,
                gateBlockedDryReturn=q[ROAD],newCrownViews=new_sight)


def build(host,job,proof,mask,out,codec=None):
    j=json.loads(pinned(job.read_bytes(),JOB)); r=json.loads(pinned(proof.read_bytes(),PROOF))
    m=decompress(pinned(mask.read_bytes(),MASK))
    _,parts=sparse.parse_job(j,digest(m),sparse.parse_masks(json.loads(m)))
    native={(c.cx*16+x,y,c.cz*16+z):v.removeprefix('minecraft:') for c in parts for (x,y,z),v in c.cells.items()}
    req(r['name']=='Thunderhead Array' and r['approach']==list(ROAD),'Unexpected canonical capstone')
    pinned(host.read_bytes(),HOST)
    with ZipFile(host) as z:raw=pinned(z.read(REGION),NATIVE)
    packets,old=read(raw,RC)
    req(all(old.get(k)==v for k,v in native.items()),'Native chapter terrain differs')
    art=monument(old)
    p=check(old,art,{k[::2] for k in native})
    blob,n=write_packets(raw,packets,art)
    ps,b=read(blob,RC)
    touched={(x//16)%32+32*((z//16)%32) for x,_,z in art}
    req(b==old|art and n==len(touched) and all(ps[k]==v for k,v in packets.items() if k not in touched),
        'Unexpected native voxel changes')
    p.update(schema='origins/thunderhead-split-crown-offline/1',source=HOST,priorRegion=NATIVE,candidateRegion=digest(blob),
             sourceJob=JOB,sourceProof=PROOF,addedVoxels=len(art),installed=False,nativeClient=False,guardian=False,rewards=False)
    with ZipFile(out,'x') as z:
        zip_item(z,REGION,blob)
        zip_item(z,'Thunderhead-Split-Crown-Proof.json',json.dumps(p,sort_keys=True).encode()+b'\n')
    if codec:
        report=dict(schema='origins.world-zero.offline-anvil-receipt.v1',has_world_metadata=False,terrain_chunks=len(ps),
                    dry_blocks=len(b),regions={REGION:dict(sha256=digest(blob),chunks=len(ps),dry_blocks=len(b))})
        with ZipFile(codec,'x') as z:
            zip_item(z,REGION,blob)
            zip_item(z,'geometry-receipt.json',json.dumps(report,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'Offline geometry only. Never install with live world metadata.\n')
    return p


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('host','job','proof','mask','out'):p.add_argument(n,type=Path)
    p.add_argument('--codec',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
