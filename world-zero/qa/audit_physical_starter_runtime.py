"""Compare all 29 existing physical resource guard states after exact starter composition."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json,sys
from audit_expanded_runtime_block_contracts import digest,reader,need,CANDIDATES,WORLD
sys.path.insert(0,str(WORLD/'economy'))
import audit_current_regional_cook_geometry as cook
BASE='9156a68b7133113ccc68bb548d53e836d6101477a2b811a6d490c987aca3c10b'
TARGET=CANDIDATES['physical-starter-combined']
WARM=CANDIDATES['moltres-warm-lee-v1']
WARM2=CANDIDATES['moltres-warm-lee-v2']
WARM3=CANDIDATES['moltres-warm-lee-v3']
BAGON2=CANDIDATES['moltres-bagon-rise-v2']
BAGON3=CANDIDATES['moltres-bagon-rise-v3']
ACREAGE=CANDIDATES['starter-acreage-v1']
MERGED_ACREAGE=CANDIDATES['acreage-gathering-combined']
RIMEBIRD2=CANDIDATES['stillwing-rimebird-v2']
RIMEBIRD=CANDIDATES['stillwing-rimebird-v1']
GATHER2=CANDIDATES['physical-gather-hosts-v2']
BLACKGLASS=CANDIDATES['physical-blackglass-hosts-v1']
FLAMEBIRD2=CANDIDATES['emberwell-flamebird-v2']
FLAMEBIRD=CANDIDATES['emberwell-flamebird-v1']
STORMBIRD4=CANDIDATES['stormbird-monument-v4']
STORMBIRD3=CANDIDATES['stormbird-monument-v3']
STORMBIRD2=CANDIDATES['stormbird-monument-v2']
STORMBIRD=CANDIDATES['stormbird-monument-v1']
COMMERCIAL=CANDIDATES['commercial-shelf-v1']
TERRACE=CANDIDATES['zapdos-training-terrace-v1']
SEEP2=CANDIDATES['articuno-frozen-seep-v2']
SEEP=CANDIDATES['articuno-frozen-seep-v1']
DETAIL=CANDIDATES['leegrass-detail-v1']
def audit(review,base,target,successor='starters'):
    expected={'starters':(BASE,TARGET),'warm-lee':(TARGET,WARM),'warm-lee-v2':(TARGET,WARM2),'warm-lee-v3':(TARGET,WARM3),'bagon-v2':(WARM3,BAGON2),'bagon-v3':(WARM3,BAGON3),'frozen-seep-v1':(BAGON3,SEEP),'frozen-seep-v2':(BAGON3,SEEP2),'training-terrace-v1':(SEEP2,TERRACE),'commercial-shelf-v1':(TERRACE,COMMERCIAL),'stormbird-v1':(COMMERCIAL,STORMBIRD),'stormbird-v2':(COMMERCIAL,STORMBIRD2),'stormbird-v3':(COMMERCIAL,STORMBIRD3),'stormbird-v4':(STORMBIRD3,STORMBIRD4),'flamebird-v1':(STORMBIRD4,FLAMEBIRD),'flamebird-v2':(STORMBIRD4,FLAMEBIRD2),'rimebird-v1':(FLAMEBIRD2,RIMEBIRD),'rimebird-v2':(FLAMEBIRD2,RIMEBIRD2),'starter-acreage-v1':(RIMEBIRD2,ACREAGE),'acreage-gathering-combined':(ACREAGE,MERGED_ACREAGE),'blackglass-hosts-v1':(COMMERCIAL,BLACKGLASS),'gather-hosts-v2':(BLACKGLASS,GATHER2),'leegrass-detail':(TARGET,DETAIL)}[successor]
    need(digest(base)==expected[0] and digest(target)==expected[1],'exact physical lineage required')
    fixed,relative,_=cook.extract(review.read_bytes(),relocated=True)
    changes=[];counts={'exact':0,'changed':0}
    with ZipFile(base) as a,ZipFile(target) as b:
        before_commercial=successor in ("stormbird-v1","stormbird-v2","stormbird-v3","stormbird-v4","flamebird-v1","flamebird-v2","rimebird-v1","rimebird-v2","blackglass-hosts-v1","gather-hosts-v2","starter-acreage-v1","acreage-gathering-combined")
        after_commercial=before_commercial or successor=="commercial-shelf-v1"
        previous=reader(a,cook_plants=True,commercial_shelf=before_commercial,blackglass_hosts=successor=="gather-hosts-v2")
        after=reader(b,cook_plants=True,commercial_shelf=after_commercial,blackglass_hosts=successor in ("blackglass-hosts-v1","gather-hosts-v2","acreage-gathering-combined"),stormfern_hosts=successor in ("gather-hosts-v2","acreage-gathering-combined"))
        for (source,kind,pos,block),refs in sorted(fixed.items()):
            old,new=previous(pos),after(pos);x,y=cook.truth(kind,block,old),cook.truth(kind,block,new)
            if old==new and x is not None and x==y:counts['exact']+=1
            else:
                counts['changed']+=1
                changes.append({'source':source,'at':pos,'expected':block,'before':old,'after':new,'beforeTruth':x,'afterTruth':y,'refs':refs})
    return {'schema':'origins/physical-starters-runtime-guard-compare/1','physicalSource':expected[0],'geometry':expected[1],'optionalReview':cook.NOOK_REVIEW,
        'fixedOccurrences':sum(map(len,fixed.values())),'fixedUnique':len(fixed),'relativeOccurrences':len(relative),
        'status':counts,'changes':changes,'runtimeMounted':False,'nativeGameplay':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('review','base','target','out'):p.add_argument(n,type=Path)
    p.add_argument('--successor',choices=('starters','warm-lee','warm-lee-v2','warm-lee-v3','bagon-v2','bagon-v3','frozen-seep-v1','frozen-seep-v2','training-terrace-v1','commercial-shelf-v1','stormbird-v1','stormbird-v2','stormbird-v3','stormbird-v4','flamebird-v1','flamebird-v2','rimebird-v1','rimebird-v2','blackglass-hosts-v1','gather-hosts-v2','starter-acreage-v1','acreage-gathering-combined','leegrass-detail'),default='starters');a=p.parse_args();d=audit(a.review,a.base,a.target,a.successor)
    with a.out.open('x') as f:json.dump(d,f,indent=2);f.write('\n')
    need(d['status']=={'exact':1482,'changed':0} and d['fixedOccurrences']==1983,'starter geometry changed physical resource guards')
