"""Exact absolute block predicates for all 29 current-compatible OFF packs."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from io import BytesIO
from pathlib import Path
import json,sys
from zipfile import ZipFile
import compose_current_regional_cook as composition
from stormfern_usable_repair_reserve import read,need
WORLD=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(WORLD/'qa'))
import audit_expanded_runtime_block_contracts as native

REVIEW='def6adb9c6c41e7c9e140634b2f1d3ed16f85b102e5f2d9e5025f3d2812f8967'
NOOK_REVIEW='911ec3a8538c33ddd59457353513f263d9326c0d8831822be959afbfa3ec7a63'
SOURCES={'canonical':native.BASE,'habitats':native.CANDIDATES['authored-habitats'],'progression':native.CANDIDATES['progression']}
V3='f410ab4f2ab4b726e3e6a689b60481e3784541ac33e6ff3b9f28fdd5dbad6d8a'
TARGETS={native.CANDIDATES[k] for k in ('ashford-cave-final-v1','ashford-cave-final-v2')}|{V3}
WATER='minecraft:water[level=0]'

def truth(kind,block,actual):
    # Authored dry decoded palettes reject all fluid states; a non-water
    # actual material cannot match the wet-only Shore guard. No level=0
    # inference from a water block-name alone is permitted.
    if block==WATER:
        need(actual!='minecraft:water','fluid properties require native state decoding')
        return None if actual is None else kind=='unless'
    return native.truth(kind,block,actual)

def extract(review,*,relocated=False):
    need(type(relocated) is bool,'explicit reviewed relocation mode required')
    outer=read(review,NOOK_REVIEW if relocated else REVIEW);proof=json.loads(outer['Compatibility-Proof.json']);members=composition.c.manifest(outer)
    need(len(members)==29 and proof['members']==members and proof['defaultOff'] is True,'unexpected review membership')
    keep=set(proof['currentCanonicalExactRetained']);fixed=defaultdict(list);relative=[];groups=Counter();tag=None
    for pack,pin in sorted(members.items()):
        f=read(outer[composition.c.REVIEW+pack],pin)
        if native.TAGFILE in f:
            need(tag is None,'duplicate passable tag');tag=json.loads(f[native.TAGFILE]);need(set(tag)=={'values'} and frozenset(tag['values'])==native.PASSABLE,'passable tag changed')
        source='canonical' if pack in keep else 'progression' if pack=='ORIGINS-Regional-Cook-Expansion-OFF.zip' else 'habitats'
        for fn,data in sorted(f.items()):
            if not fn.endswith('.mcfunction'):continue
            for i,line in enumerate(data.decode().splitlines(),1):
                if not line.startswith(('execute ','return run execute ')):
                    need(not native.PRED.search(line),'unsupported block predicate command context');continue
                for match in native.PRED.finditer(line):
                    kind,x,y,z,block=match.groups();ref=f'{pack}:{fn}:{i}';groups[pack]+=1
                    if not all(native.INTEGER.fullmatch(v) for v in (x,y,z)):
                        relative.append({'pack':pack,'source':ref,'coordinate':[x,y,z],'expected':block});continue
                    need(native.LITERAL.fullmatch(block) or block in (native.TAG,WATER),'unsupported absolute predicate '+block)
                    fixed[(source,kind,(int(x),int(y),int(z)),block)].append(ref)
    need(tag is not None,'missing current exact passable tag')
    return fixed,relative,groups

def audit(review,canonical,habitats,progression,target,*,relocated=False):
    target_pin=native.digest(target);need(target_pin in TARGETS,'exact reviewed V1/V2/V3 geometry required')
    inputs={'canonical':canonical,'habitats':habitats,'progression':progression}
    need({k:native.digest(p) for k,p in inputs.items()}==SOURCES,'exact source geometry lineage required')
    fixed,relative,groups=extract(review.read_bytes(),relocated=relocated);differences=[];counts=Counter();classes=Counter();water=[];sourceCounts=Counter()
    with ZipFile(canonical) as b,ZipFile(habitats) as h,ZipFile(progression) as s,ZipFile(target) as t:
        before={source:native.reader(z) for source,z in [('canonical',b),('habitats',h),('progression',s)]};after=native.reader(t)
        for (source,kind,pos,block),refs in sorted(fixed.items()):
            a,z=before[source](pos),after(pos);u,v=truth(kind,block,a),truth(kind,block,z)
            status='UNLOADED' if u is None or v is None else 'TRUTH_CHANGED' if u!=v else 'MATERIAL_CHANGED_EQUIVALENT' if a!=z else 'EXACT';counts[status]+=1;sourceCounts[source]+=len(refs)
            classes['true' if u is True else 'false' if u is False else 'unknown']+=1
            row={'baseline':source,'condition':kind,'at':pos,'expected':block,'sourceActual':a,'targetActual':z,'sourceTruth':u,'targetTruth':v,'sources':refs,'status':status}
            if status!='EXACT':differences.append(row)
            if block==WATER:water.append(row)
    return {'schema':'origins/current-regional-cook-exact-geometry-audit/1','sourceReview':NOOK_REVIEW if relocated else REVIEW,'sourceGeometry':SOURCES,'targetGeometry':target_pin,
       'packCount':29,'fixedUniqueBySource':len(fixed),'fixedOccurrences':sum(map(len,fixed.values())),'status':dict(counts),'sourceTruthClasses':dict(classes),
       'packPredicateOccurrences':dict(groups),'sourcePredicateOccurrences':dict(sourceCounts),'differences':differences,'relativeOccurrences':len(relative),
       'unresolvedRelativePredicates':relative,'dryWaterStateWitnesses':water,'allFixedTruthPreserved':counts['UNLOADED']==counts['TRUTH_CHANGED']==0,
       'dynamicMaterializedStateVerified':False,'runtimeActivated':False,'mountAuthorized':False,'nativePlayed':False,'visualApproval':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('review','canonical','habitats','progression','target','out'):p.add_argument(k,type=Path)
    p.add_argument('--relocated',action='store_true');a=p.parse_args();proof=audit(a.review,a.canonical,a.habitats,a.progression,a.target,relocated=a.relocated)
    with a.out.open('x') as fp:json.dump(proof,fp,indent=2,sort_keys=True);fp.write('\n')
    print(json.dumps({k:v for k,v in proof.items() if k not in ('unresolvedRelativePredicates','differences','dryWaterStateWitnesses')},sort_keys=True))
