"""Review-only erosion/material variant; consumes and protects exact V1 bytes."""
from argparse import ArgumentParser
from collections import Counter
from gzip import decompress
import json
from math import cos, exp, sin
from pathlib import Path
from zipfile import ZipFile

import thunderhead_lee_catchment as v1
from compose_landscape_review import decoded, zip_item
from compare_landscape_routes import OFF, distances, feet_masks
from sparse_world import parse_masks

V1='859b97c41372be29ab73f6408710dbeff1283d0bc967a8420c07406ad1a3caf7'
# Hand-sited runoff motors: erosion begins between hard outcrops;
# knuckles stand longest at the head of the central throat.
RIBS=((2238,-365,22,7,7),(2261,-343,17,8,5),(2273,-317,17,8,4),
      (2256,-283,15,5,6),(2273,-252,14,9,5),(2291,-219,18,8,5),
      (2269,-200,14,7,4),(2253,-167,16,7,5),
      (2381,-327,18,9,4),(2390,-289,23,8,5),(2411,-227,16,7,4),(2401,-183,20,9,3))
# The pools stay dry. Their shallower deposits curl downslope at the edges.
SCOURS=((-362,9,3),(-314,16,4),(-262,19,5),(-224,15,4),(-180,9,3))


def treed():
    return {(x+dx,z+dz) for x,z,_ in v1.LEE_SPRUCE for dx in range(-3,4) for dz in range(-3,4)}


def support_graph(vox):
    blocks={}
    for (x,y,z),m in vox.items():
        if m not in v1.PASSABLE:blocks[x,z]=blocks.get((x,z),0)|(1<<(y+OFF))
    return blocks,feet_masks(blocks)


def signed_v1(old,area,prior):
    f=v1.levels(area,old)
    actual=v1.footing(prior,f)
    ((oa,a),(ob,b))=v1.route_pins(old,actual,{})
    agraph=v1.paths(actual,a);bgraph=v1.paths(actual,b)
    low=min((p for p in agraph if -349<=p[1]<=-193 and abs(v1.landform(*p)[1])<=12),key=lambda p:(f[p],p))
    high=max((p for p in agraph if 2170<=p[0]<=2245 and -365<=p[1]<=-222),key=lambda p:(f[p],p))
    to_low=(v1.route(agraph,low),v1.route(bgraph,low))
    signed=set(to_low[0])|set(to_low[1])|set(v1.route(agraph,b))|{high}
    guard=set(signed)
    for p in sorted(signed):
        for q in v1.neighbors(p):guard.add(q);guard.update(v1.neighbors(q))
    # Rooted trees and the breached deflector are literal V1 voxels.
    guard|=treed()
    guard|={(x,z) for x in range(2256,2333) for z in range(-297,-274)}
    return f,guard,to_low,(oa,ob,low,high),signed


def field(x,z):
    _,d,ridge=v1.landform(x,z)
    r=0.0
    for px,pz,w,l,a in RIBS:
        dz=z-pz
        dx=x-px-(dz*(.46 if px<2320 else -.31))
        t=(dx/w)**2+(dz/l)**2
        if t<4:r+=a*exp(-t)
    pulse=sum(a*exp(-((z-pz)/w)**2) for pz,w,a in SCOURS)
    run=d-(2.9*sin(z/13)+1.04*sin(z/4.8))
    slot=abs(run)<6.7+2.5*sin(z/16)
    pool=abs(run)<13+4*sin(z/19)
    bed=pulse*exp(-(run/(10.1+2.6*sin(z/21)))**2)
    shelf=(2.9+1.6*sin(z/20))*exp(-((abs(run)-26)/10)**2)
    erosion=r+shelf-bed
    return d,run,ridge,r,pulse,slot,pool,erosion


def alter(v1vox,base,area,f,guard):
    extra={k:m for k,m in v1vox.items() if k not in base}
    unchanged=set()
    for p in sorted(area-guard):
        if any(q not in area for q in v1.neighbors(p)):
            unchanged.add(p)
    for _ in range(8):
        unchanged|={q for p in tuple(unchanged) for q in v1.neighbors(p) if q in area}
    protected=guard|unchanged
    relief={};palette=Counter()
    target={}
    f2={}
    for x,z in sorted(area):
        y=f[x,z]
        if (x,z) in protected:
            f2[x,z]=y
            continue
        d,run,ridge,r,pulse,slot,pool,erosion=field(x,z)
        # Some banks are shelves, not uniformly convex green planes.
        local=max(abs(f.get(q,y)-y) for q in v1.neighbors((x,z)))
        old_m=extra[x,y,z]
        noise=sin(x/9+z/37)+.46*cos(x/22-z/17)+.19*sin(x/2.5+z/5)
        shadow=abs(run)<43 and x>ridge+9 and local<=1
        ridge_teeth=sin((x+z*.44)/7)+.55*cos(x/21-z/13)+.22*sin(z/3.4)
        # Finite talus lenses rather than a sinus stripe running the full
        # slope. The two frequencies break edges into rough aggregate.
        gravel=(sin(x/17+z/21)*cos(z/21)+.34*cos(z/5-x/9)+.23*sin(x/4+z/6)>.43)
        if slot:
            surface='clay' if pulse>2.5 and noise>-.7 else 'andesite' if ridge_teeth<-.26 else 'tuff'
        elif pool:
            surface='diorite' if gravel and noise>.14 else 'tuff' if noise<.59 else 'clay'
        elif 17<abs(run)<43:
            surface='moss_block' if shadow and noise<-.1 and r<1.5 else 'calcite' if noise>1.34 and abs(run)>30 else ('granite' if noise<-.42 else 'diorite' if noise>.33 else 'tuff') if gravel else 'andesite' if noise>.63 else 'tuff'
        elif r>2.22 or (local>=2 and ridge_teeth>.1):
            surface='smooth_basalt' if r>3.9 and noise<-.63 else 'andesite' if ridge_teeth>.13 else 'tuff'
        elif old_m=='moss_block' and (shadow or (x>ridge-5 and ridge_teeth<.2)) and noise<.37:
            surface='moss_block'
        elif r<1.35 and gravel and ridge_teeth<-.36 and noise>.35:
            surface='diorite' if noise>.72 else 'tuff'
        elif x<ridge+8:
            surface='andesite' if noise>.34 else 'tuff'
        else:
            surface='tuff' if noise>.29 else 'andesite' if noise<-.61 else 'moss_block'
        # Taper relief near the signed paths. Color strata need not taper,
        # but the exact path itself does not move or lose any native voxels.
        near=sum(q in protected for q in v1.neighbors((x,z)))
        delta=0 if near else max(-4,min(5,round(erosion)))
        yp=y+delta
        f2[x,z]=yp
        relief[delta]=relief.get(delta,0)+1
        palette[surface]+=1
        target[x,z]=(y,yp,surface,noise,run,r)
    # Rewrite only the original authored cap and upper strata; deep substrate
    # remains literal V1. Flora persists only where a leeward shelf stays rooted.
    for (x,z),(oldy,y,surface,noise,run,r) in target.items():
        oldplant=extra.pop((x,oldy+1,z),None)
        v1.require(oldplant is None or oldplant in v1.PASSABLE,'unnamed above-surface geometry outside protection')
        for yy in range(min(oldy,y)-3,max(oldy,y)+1):
            key=x,yy,z
            if yy>y:extra.pop(key,None);continue
            dep=y-yy
            if dep==0:mat=surface
            elif abs(run)<18 and dep==1 and surface=='clay':mat='clay'
            elif r>2.8 and (yy+z//6+x//11)%7<2:mat='smooth_basalt'
            elif abs(run)<42 and surface in ('granite','diorite') and dep==1:mat='tuff'
            elif dep==1 and surface=='calcite':mat='calcite'
            elif dep<=2:mat='tuff'
            else:mat='andesite'
            extra[key]=mat
        if surface=='moss_block' and (oldplant or ((x*13+z*19+x*z)%113)<2):
            extra[x,y+1,z]=oldplant or 'fern'
    return extra,f2,relief,palette,protected


def build(base,v1path,mask_path,out,proof):
    v1.require(v1.h(base.read_bytes())==v1.PARENT and v1.h(v1path.read_bytes())==V1,'wrong exact V1 or comparative base')
    rawmask=mask_path.read_bytes();v1.require(v1.h(rawmask)==v1.MASK,'wrong reserve mask')
    mask=parse_masks(json.loads(decompress(rawmask)))['zapdos']
    with ZipFile(base) as src,ZipFile(v1path) as earlier:
        a=src.read(v1.REG);b=earlier.read(v1.REG)
        pa,oldvox=decoded(a,4,-1,plants=True);pb,prior=decoded(b,4,-1,plants=True)
        old=v1.top(oldvox)
        area=v1.envelope(old,mask)
        oldfloor,guard,signed,ends,protected_stances=signed_v1(old,area,prior)
        added,floor,relief,mats,protected=alter(prior,oldvox,area,oldfloor,guard)
        v1.require(not {k[::2] for k in added}&old.keys(),'old columns touched')
        old_protected={k:m for k,m in prior.items() if k[::2] in protected and k[::2] in area}
        v1.require({k:m for k,m in added.items() if k[::2] in protected and k[::2] in area}==old_protected,'literal V1 stance or fixture voxels changed')
        prior_count=len(prior)
        del prior,old_protected
        oa,ob,low,high=ends
        afoot=(oa[0],old[oa]+1,oa[1]);bfoot=(ob[0],old[ob]+1,ob[1])
        lf=(low[0],floor[low]+1,low[1]);hf=(high[0],floor[high]+1,high[1])
        raw=v1.write_region(a,added)
        pk,native=decoded(raw,4,-1,plants=True)
        v1.require(len(native)==len(oldvox)+len(added)
            and all(native.get(p)==m for p,m in oldvox.items())
            and all(native.get(p)==m for p,m in added.items()),'native readback changed')
        del added, oldvox
        touched={((z//16)%32)*32+(x//16)%32 for x,z in area}
        v1.require(all(pk.get(k)==v for k,v in pa.items() if k not in touched),'unaffected packet drift')
        blocks,feet=support_graph(native)
        a_dist,_=distances(blocks,feet,afoot,{bfoot,lf,hf})
        b_dist,_=distances(blocks,feet,bfoot,{lf})
        v1.require(len(signed[0])==235 and len(signed[1])==161,'wrong V1 signed route')
        v1.require(a_dist[bfoot]>=190,'relief created a travel bypass')
        total=0
        for p in area:
            y=floor[p]+1
            if feet.get(p,0)&(1<<(y+OFF)):total+=1
        rec=json.loads(earlier.read('geometry-receipt.json'))
        rec['regions'][v1.REG]={'chunks':len(pk),'dry_blocks':len(native),'sha256':v1.h(raw)}
        rec['terrain_chunks']+=len(pk)-len(pb);rec['dry_blocks']+=len(native)-prior_count
        names=rec['regions']
        v1.require(len(names)==42 and len(earlier.namelist())==44,'unexpected old member census')
        rec['composition']={'sourceV1':V1,'standardComparisonParent':v1.PARENT,'changedRegions':[v1.REG],
                            'visualApproval':False,'runtimeVerified':False}
        with ZipFile(out,'x') as z:
            for n in sorted(names):
                r=raw if n==v1.REG else earlier.read(n)
                v1.require(v1.h(r)==names[n]['sha256'],'wrong installed region input')
                zip_item(z,n,r)
            zip_item(z,'geometry-receipt.json',json.dumps(rec,sort_keys=True).encode())
            zip_item(z,'README.txt',b'OFF: Thunderhead Lee Catchment erosion review V2. No runtime or approval.')
    result={'sourceV1':V1,'standardComparisonParent':v1.PARENT,'archive':v1.h(out.read_bytes()),
            'changedRegion':v1.REG,'sourceV1Region':v1.h(b),'replacementRegion':v1.h(raw),'unchangedRegions':41,
            'authoredColumns':len(area),'newColumnsOverV1':0,'availableSurfaceFeet':total,'oldOccupiedColumnsChanged':0,
            'v1ProtectedColumns':len(protected&area),'v1SignedStances':len(protected_stances),
            'v1RoutesToClayRetained':[len(d) for d in signed],
            'nativeShortest':{'oldRoadTies':a_dist[bfoot],'northToClay':a_dist[lf],'southToClay':b_dist[lf],'northToUpperSpur':a_dist[hf]},
            'changedReliefColumns':sum(v for k,v in relief.items() if k!=0),'gradeDeltas':relief,'surfaceMaterialsInRevision':dict(mats),
            'visualApproval':False,'historicalTwelveFieldsCompatible':False,'runtimeVerified':False,'deploymentAuthorized':False,
            'fluids':False,'resourcesPlaced':False,'population':False}
    proof.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    return result


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','v1path','mask-path','out','proof'):p.add_argument('--'+k,type=Path,required=True)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
