"""Exact optional Emberwell terrain only: hand-graded quarry and lee beds."""
import argparse
import json
from collections import Counter
from gzip import decompress
from hashlib import sha256
from math import exp
from pathlib import Path
from zipfile import ZipFile
from cinderseed_apron_siting import PAD,breadth,neighbors
from compose_private_three_broad_fields import MASK,parse_masks,read,strict,req
from stage_private_three_broad_fabric import GEO
from driftbreak_cornice import first_hit
from galespine_lee_spall import payload,records
from offline_anvil import parse_chunk
from rimefold_basin import line,write_packets,zip_item

REGIONS={(-3,1):'9f96e560253455413421900a386f12af0e0182fb084a0aa2dd9a8f974ab3607f',
         (-2,1):'1dc9ff2bbfe4da269e682a779cf8e3837d71388bda016cf64ec31adbc8b4569c'}
CONTACTS=((-917,97,708),(-925,100,728))
BANDS=((685,-937,-928),(696,-941,-918),(708,-948,-914),(721,-953,-917),
       (733,-964,-927),(742,-980,-930),(752,-1039,-933),(757,-1042,-935),
       (764,-1041,-939),(771,-1037,-943),(776,-1022,-967))
NORTH=(CONTACTS[0],(-923,97,708),(-932,96,711),(-941,94,717))
SOUTH=(CONTACTS[1],(-935,100,728),(-936,98,740),(-949,96,740))
DRAW=(NORTH[-1],(-945,92,735),(-963,90,742),(-973,87,745),(-978,85,756),
      (-968,88,763),(-957,92,755),SOUTH[-1])
LEE=(NORTH[-1],(-943,97,718),(-948,103,730),(-949,104,733))

def decode(raw,place):
    packets=records(raw)
    cells={}
    for i,packet in packets.items():
        cx,cz=place[0]*32+i%32,place[1]*32+i//32
        for (x,y,z),material in parse_chunk(payload(packet),cx,cz,
                extra_dry={'moss_block'},persistent_spruce=True).items():
            cells[cx*16+x,y,cz*16+z]=material.removeprefix('minecraft:')
    return packets,cells

def design(old,mask,*,rooted=False,bedrock=False):
    tops={}
    for x,y,z in old:
        tops[x,z]=max(y+1,tops.get((x,z),-64))
    routes=[line(p) for p in (NORTH,SOUTH,DRAW,LEE)]
    tread={}
    for route in routes:
        for x,y,z in route:
            if (x,y,z) not in CONTACTS:
                req(tread.setdefault((x,z),y)==y,f'conflicting signed tread {x,y,z,tread[x,z]}')
    footprint={(x,z) for (a,l,r),(b,k,s) in zip(BANDS,BANDS[1:])
      for z in range(a,b+1) for x in range(round(l+(k-l)*(z-a)/(b-a)),round(r+(s-r)*(z-a)/(b-a))+1)}
    req(not set(tread)&tops.keys(),f'signed tread on old ground {set(tread)&tops.keys()}')
    core={p for p in footprint|tread.keys() if p not in tops and
          mask.get((p[0]//16,p[1]//16),(0,)*16)[p[1]%16]&(1<<(p[0]%16)) and
          (p in tread or not any((p[0]+i,p[1]+j) in tops
                                 for i in range(-5,6) for j in range(-5,6) if i*i+j*j<=25))}
    req(tread.keys()<=core and len(core)>=3500,f'vacant parcel size {len(core)}')
    blend={}
    for (x,z),y in tread.items():
        for i in range(-8,9):
            for j in range(-8,9):
                p=(x+i,z+j)
                if p not in core:continue
                d2=i*i+j*j
                if d2<blend.get(p,(999,0))[0]:blend[p]=d2,y
    add={}
    for x,z in sorted(core):
        draw=exp(-((x+965+.23*(z-746))/14)**2-((z-750)/20)**2)
        ribs=exp(-((x+958-.46*(z-740))/10)**2-((z-738)/18)**2)
        red=exp(-((x+998)/22)**2-((z-764)/12)**2)
        y=96-12*draw+10*ribs+3*red
        d2,h=blend.get((x,z),(100,0))
        w=max(0,1-d2/52)
        feet=round(y*(1-w)+h*w)
        # Exposed tuff sediment sorts into the bottom; welded basalt/ash strata
        # follow the same strata continuously rather than speckling each column.
        if (x,z) not in tread and x>=-942 and abs(z-(723-.08*(x+942)))<=3.25:feet=min(feet,87)
        skirt=feet-7-round(8*ribs+4*red)
        for layer in range(skirt,feet):
            v='tuff' if draw>.49 else 'terracotta'
            if layer<feet-2:v='blackstone' if ribs>.42 or red>.5 else 'basalt'
            elif ribs>.57:v='basalt'
            elif abs((layer-89)-.1*(z-745))<1.1:v='andesite'
            if (x,z) in tread and layer==feet-1:v='tuff' if draw>.34 else 'terracotta'
            add[x,layer,z]=v
    # Root beds are shallow convex soil shelves, distinct from the quarry's
    # rough tuff cuts. They are scenery only; no profession target is emitted.
    top_new={}
    for x,y,z in add:
        top_new[x,z]=max(top_new.get((x,z),-64),y+1)
    beds=set()
    for cx,cz,width,length in ((-951,730,3,2),(-948,735,2,3)):
        for x in range(cx-width,cx+width+1):
            for z in range(cz-length,cz+length+1):
                if (x,z) in core and (x,z) not in tread and ((x-cx)/width)**2+((z-cz)/length)**2<=1:
                    feet=top_new[x,z]
                    add[x,feet-1,z]='clay' if abs(x-cx)<2 else 'terracotta'
                    beds.add((x,z))
    ornament={'lowerTalusBlocks':0,'scrubSupportBlocks':0,'persistentScrubFoliage':0}
    if rooted:
        # Root the exposed western cut vertically into the candidate itself:
        # descending feet, no new columns filling the historical air gap.
        for x,z in sorted(core):
            axis=-949-.70*(z-726)
            flank=exp(-((x-axis)/8)**2-((z-742)/13)**2)
            if not (722<=z<=758 and -986<=x<=-949 and flank>.37):continue
            levels=[y for y in range(55,110) if (x,y,z) in add]
            req(levels,'talus must overlap the existing native skirt')
            floor=min(levels)
            depth=round(2+16*flank)
            for y in range(floor-depth,floor):
                add[x,y,z]='blackstone' if y>=floor-4 else 'basalt'
                ornament['lowerTalusBlocks']+=1
        # Asymmetric rooted conifer scrub rendered as a low branch mat.
        # This is native decoration only, never the proposed Cinder Thyme item.
        for x,z,twigs in (
             (-953,731,((0,0,1),(-1,0,1),(0,0,2),(0,-1,2),(-1,-1,2))),
             (-952,734,((0,0,1),(-1,0,1),(-1,0,2),(-1,1,2))),
             (-947,734,((0,0,1),(1,0,1),(1,0,2)))):
            seat=top_new[x,z]
            req((x,z) not in tread and (x,seat,z) not in add,'scrub root obstructs the signed tread')
            add[x,seat,z]='stripped_spruce_log'
            ornament['scrubSupportBlocks']+=1
            for dx,dz,dy in twigs:
                a,b=x+dx,z+dz
                q=(a,seat+dy,b)
                if (a,b) in core and (a,b) not in tread and q not in add:
                    add[q]='spruce_leaves'
                    ornament['persistentScrubFoliage']+=1
        req(ornament['lowerTalusBlocks']>=100 and ornament['persistentScrubFoliage']>=7,
            'visual study must contain rooted stone and real persistent foliage')
        for x,y,z in add:
            top_new[x,z]=max(y+1,top_new[x,z])
    if bedrock:
        # The western camera rays pass *beneath* the existing distal lobe.
        # Two backed basalt toes with independent bedrock roots give the
        # underside real mass without narrowing the protected lateral gap.
        req(rooted,'bedrock aprons apply only to the pinned rooted study')
        lower={}
        for x,y,z in add:
            lower[x,z]=min(y,lower.get((x,z),320))
        toes=(((-1020,756),(9,8)),((-1031,762),(9,7)))
        counts=Counter()
        for x,z in sorted(core):
            values=[1-((x-cx)/a)**2-((z-cz)/b)**2 for (cx,cz),(a,b) in toes]
            prominence=max(values)
            if prominence<=0:continue
            q=values.index(prominence)
            floor=lower[x,z]
            y0=-64 if prominence>=.58 else round(floor-9-61*prominence)
            for y in range(y0,floor):
                add[x,y,z]='bedrock' if y==-64 else 'blackstone' if y>floor-5 else 'basalt'
                counts[str(q)]+=1
        req(set(counts)=={'0','1'} and 4000<sum(counts.values())<48_000,'unbounded apron mass')
        ornament['distalApronBlocks']=sum(counts.values())
        ornament['distalApronBedrockColumns']=sum(y==-64 and v=='bedrock' for (x,y,z),v in add.items())
    old_tops=tops.copy()
    combined=old|add
    for x,y,z in add:
        tops[x,z]=max(y+1,tops.get((x,z),-64))
    def edge(p):
        x,y,z=p
        for a,b in neighbors(x,z):
            h=tops.get((a,b),-100)
            if abs(h-y)<=1 and all((i,max(y,h)+e,j) not in combined for i,j in ((x,z),(a,b)) for e in (0,1)):
                yield a,h,b
    seam=set()
    for x,z in core:
        for a,b in neighbors(x,z):
            if (a,b) in tops and (a,b) not in core:
                for dest in edge((x,tops[x,z],z)):
                    if dest[::2]==(a,b):seam.add(dest)
    req(seam==set(CONTACTS),f'exact native seam mismatch: {sorted(seam)}')
    for route in routes:
        req(all(q in set(edge(p)) for p,q in zip(route,route[1:])), 'actual signed grade broke')
    reach=breadth(CONTACTS[0],lambda p:(q for q in edge(p) if q[::2] in core or q in CONTACTS))
    def old_edge(p):
        x,y,z=p
        for a,b in neighbors(x,z):
            h=old_tops.get((a,b),-100)
            if abs(h-y)<=1 and all((i,max(y,h)+e,j) not in old for i,j in ((x,z),(a,b)) for e in (0,1)):
                yield a,h,b
    old_distance=breadth(CONTACTS[0],old_edge)[CONTACTS[1]]
    from_spawn=breadth(PAD,old_edge)
    req(old_distance==32 and [from_spawn[p] for p in CONTACTS]==[56,86],'legacy access distance changed')
    req(reach.get(CONTACTS[1],0)>38,f'interior shortcut: {reach.get(CONTACTS[1])}')
    # Deliberate conservative near-gap detector, NOT a vanilla jump simulation.
    # All old landing heights within 5 horizontal blocks / 3 elevation blocks
    # of any added top must lie in one of the two small road collars.
    near=set()
    for (x,z),h in top_new.items():
        for i in range(-5,6):
            for j in range(-5,6):
                if 0<i*i+j*j<=25 and abs(h-old_tops.get((x+i,z+j),-200))<=3:
                    near.add((x+i,z+j))
    req(all(min((x-i)**2+(z-j)**2 for i,_,j in CONTACTS)<=49 for x,z in near),'near-gap crossing outside collars')
    req(len(beds)>=16,'missing physical rooting bed')
    return add,core,routes,reach,old_distance,near,beds,ornament

def build(base,mask,out,*,rooted=False,bedrock=False):
    owners=parse_masks(strict(decompress(read(mask,MASK,'exact realm mask'))))['moltres']
    raw={};before={};packets={};old={}
    with ZipFile(base) as archive:
        req(sha256(base.read_bytes()).hexdigest()==GEO,'exact broad terrain required')
        for place,pin in REGIONS.items():
            name='region/r.%d.%d.mca'%place
            raw[place]=archive.read(name)
            req(sha256(raw[place]).hexdigest()==pin,'independent old region pin')
            packets[place],before[place]=decode(raw[place],place)
            old.update(before[place])
    add,core,routes,reach,old_distance,near,beds,ornament=design(old,owners,rooted=rooted,bedrock=bedrock)
    if rooted:
        original,prior_core,prior_routes,prior_reach,prior_distance,prior_near,_,_=design(old,owners)
        req(all(add.get(p)==v for p,v in original.items()) and core==prior_core and routes==prior_routes
            and reach[CONTACTS[1]]==prior_reach[CONTACTS[1]] and old_distance==prior_distance and near==prior_near,
            'visual refinement changed any old candidate state, tread, or crossing')
        req({p[::2] for p in add}==core,'visual refinement added exterior columns')
    if bedrock:
        protected,old_core,old_routes,old_reach,_,old_near,_,_=design(old,owners,rooted=True)
        def elevations(cells):
            out={}
            for x,y,z in cells:
                out[x,z]=max(out.get((x,z),-65),y)
            return out
        req(all(add.get(p)==v for p,v in protected.items()) and old_core==core and old_routes==routes
            and reach==old_reach and near==old_near and elevations(add)==elevations(protected),
            'lower apron changed any surface, old voxel, or step/jump-envelope witness')
    material={}
    audits={}
    for place in REGIONS:
        added={p:v for p,v in add.items() if (p[0]//512,p[2]//512)==place}
        if not added:continue
        name='region/r.%d.%d.mca'%place
        encoded,touched=write_packets(raw[place],packets[place],added)
        current,cells=decode(encoded,place)
        keys={(x//16)%32+32*((z//16)%32) for x,y,z in added}
        req(len(keys)==touched and cells==before[place]|added and all(current[k]==v for k,v in packets[place].items() if k not in keys),
            'old states or unaffected packets changed')
        material[name]=encoded
        audits[name]={'chunks':len(current),'dry_blocks':len(cells),'sha256':sha256(encoded).hexdigest(),
                      'oldSHA256':REGIONS[place],'changedPackets':touched}
    eyes={}
    for name,route,index,aim,exact in (
         ('Quarry-Draw',routes[2],39,(-976.5,84.65,756.5),(-974,85,753)),
         ('Thyme-Lee',routes[3],22,(-950.5,102.5,731.5),(-950,103,731))):
        x,y,z=route[index]
        eye=(x+.5,y+1.62,z+.5)
        hit=first_hit(old|add,eye,aim)
        req(hit==exact and hit in add,'signed direction cannot see authored parcel')
        eyes[name]=dict(eye=eye,aim=aim,firstSolid=hit,material=add[hit])
    report=dict(schema='origins/cinderseed-apron-terrain-only/1',sourceGeometry=GEO,mask=MASK,defaultActive=False,
        nativePlayTested=False,worldBlocksReplaced=0,regions=audits,newColumns=len(core),newBlocks=len(add),
        physicallyConnectedColumns=len(reach)-2,oldRoadEdges=old_distance,
        oldRoadAccessFromEmberwell=[56,86],nearGapOldColumns=len(near),decorativeRootBedColumns=len(beds),shortestCardinalInteriorEdges=reach[CONTACTS[1]],
        routes=dict(zip(('north','south','draw','lee'),routes)),grade='ordinary cardinal step elevation no greater than 1',
        exactOldContacts=CONTACTS,materials=dict(sorted(Counter(add.values()).items())),
        proposedFutureActivities={'Quarry Draw':'Lv2 Miner starter tuff sorting, dry return stirrup',
         'Thyme Lee':'Lv2 Herbalist, Cinder Thyme for first Cook smoke-salt broth (all inactive)'},
        eyes=eyes)
    if rooted:
        report['rootedVisualStudy']={**ornament,'newFootprintColumns':0,
           'baselineCandidateSHA256':'15f67d5221d556b5208a2d4cb59ad995388b2e6f6b16c3a9347f81f93d20efae',
           'allOriginalCandidateBlockStatesPreserved':True,'oldNearGapRosterIdentical':True,
           'sameSignedViews':True,'perimeterGapClosed':False,
           'scrubIsNotCinderThyme':True}
    if bedrock:
        report['bedrockApronStudy']={'rootedStudySHA256':'facd863c17f344c9e64268819aad16aa8b83f6d8c92318145d3e8756065fda0a',
          'allRootedStudyVoxelsPreserved':True,'surfaceHeightmapIdentical':True,'fullCardinalDistanceMapIdentical':True,
          'entireNearGapRosterIdentical':True,'newFootprintColumns':0,'fillsOldOccupiedColumns':False,
          'closesPerimeterGap':False}
    out.mkdir()
    for proof in [True,False]:
        with ZipFile(out/('Cinderseed-Apron-OFF.zip' if proof else 'Cinderseed-Apron-Anvil-Audit.zip'),'x') as z:
            for n,v in material.items():zip_item(z,n,v)
            if proof:
                zip_item(z,'Cinderseed-Apron-Proof.json',(json.dumps(report,indent=2)+'\n').encode())
            else:
                zip_item(z,'geometry-receipt.json',json.dumps(dict(
                   schema='origins.world-zero.offline-anvil-receipt.v1',terrain_chunks=sum(d['chunks'] for d in audits.values()),
                   dry_blocks=sum(d['dry_blocks'] for d in audits.values()),regions=audits)).encode())
                zip_item(z,'README.txt',b'Private geometry only. No save, packs, or runtime.')
    print(json.dumps({k:v for k,v in report.items() if k!='routes'},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('base','mask','out'):p.add_argument(n,type=Path)
    p.add_argument('--rooted',action='store_true',help='separate additive visual study')
    p.add_argument('--bedrock',action='store_true',help='extend the rooted study only, below distant unchanged surfaces')
    build(**vars(p.parse_args()))
