"""Compare fixed absolute canonical datapack block predicates across exact dry terrain revisions.

This audits all real nested datapack functions, not just selected waypoint labels.
It does not run commands, simulate selectors, infer relative coordinates, or grant
runtime/visual/player approval. A missing native chunk is not treated as air.
"""
from argparse import ArgumentParser
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json,re,sys
from zipfile import ZipFile
WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/'platform'),str(WORLD/'continental')]
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk

BASE='7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95'
RUNTIME='d1be49b99360a0a124b176f58436a1b18efe9abccacf3e48d7531e1a8313fa6d'
CANDIDATES={
 'four-accesses':'bed78e7a9ccd2d4cafb18865d7a23aebcf5e8800fffd898477a6069b4099da8a',
 'authored-habitats':'dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818',
 'nine-rooms':'30a30fd05f54269ffa97a20359f6ec8fefc380124fc1ea907f519615adbcec74',
 'progression':'14d84b99ecead92404c1292e614bf1c5a824da6d666ff849c783a5c315cce021',
 'broad-landforms':'b35815b39eed2a41007274a382e69c3d24564593a16a5cc728e91356d5d573cc',
 'iceglass-exterior':'bdadaf55ef4df4ccda0394f892fd7f2b82d9dbc2249dd99318164fbd741c1a6c',
 'reedlock-final-v2':'24c9561a652ecb610b38a2ce44e987c012339c8c3be87c5d65126dc2c80b41f9',
 'split-weir-final-v1':'3bec37e734727da75a6be5aea47f66cc77addb75dda697f0aa848e5076d3dbb4',
 'leegrass-detail-v1':'b6cf3a43cfde35c5cdc5aa5519b376979ecd1a847ee4c3f74fba346649b3c8c2',
 'moltres-bagon-rise-v1':'0a7b9545b19aeb2a9b8b229f1ff394feb47ecd6d73468ceee6a35d283613925b',
 'starter-acreage-v1':'056d809995c00fcaee8ac32b305ee009255639e3af69a48b84d49e502faa57af',
 'wet-seventy-two-combined':'6dfe3fce93b0a29e39cdff04049b9223f3463d0dbb255a720923a0099f0609ba',
 'wet-sorting-arch-combined':'299b147cc79ccc688ad8a3191629c80b9e25c311483c7774561cff343fccd402',
 'wet-hunt-fans-combined':'68cd2e4596de86fe3f2771a898f971aa4be11f64450424f68a9cbb364b4b636a',
 'wet-capacity-combined':'050782df22c3d157785c9c7565f1fea55e44c08cdedfcc57039760c89f26cb0a',
 'wet-late-combined':'cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e',
 'acreage-gathering-combined':'c2cf4ef840e5237a5b2b1c259c78d7635363b51a285a9329c5924042c03203dc',
 'stillwing-rimebird-v2':'4f14249ad37f16290b6871271f674c1b8540bbedb966e59f3a50ce34d43c18b8',
 'stillwing-rimebird-v1':'f738f041b9a1717a8de7c65cdd143f87cd15452275ad137bc61bd9fbfae7be26',
 'physical-gather-hosts-v2':'9d39fbb442129ec0829861d006e0329a11ac340e0e317cf54637848ee925569a',
 'physical-blackglass-hosts-v1':'1c77236516106a3e133dcaeb1b2d43532e69c120d937e58e17c4d63cbabb10c4',
 'emberwell-flamebird-v2':'b4b96dfab951287ed2c6e4c68cd1a9d0e243102967c6bafe33b51ac81813e35b',
 'emberwell-flamebird-v1':'28bec64ffd08d4b980a626ebe3acd330ce553df37a81093ab1bd77b75404f6e0',
 'stormbird-monument-v4':'57983821226b464980baa80af97886327d7f9cf308b37cc00ebd014dc989351e',
 'stormbird-monument-v3':'bf3098f07afcc9bbb907220af7b1f77bb073725096a6c1583677c28da2b02b4c',
 'stormbird-monument-v2':'c7c68739ad4b70f6a79351fd90c34db25945f5cdcfe34ede4e1cd555325afde9',
 'stormbird-monument-v1':'2d46b4490162bc4ec8d78fc9c58d42f4fc3673a9764edf89d9c9351282881c6a',
 'commercial-shelf-v1':'31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9',
 'zapdos-training-terrace-v1':'264547f886991524bc74709b55372c2c9decde4daca1deaf92c3b19b5c10ff9d',
 'articuno-frozen-seep-v2':'9b3f74f904ce5b8b214d896c21bc734259c7708675cc3c64fc84d76878723abc',
 'articuno-frozen-seep-v1':'058253e5168b4b7a7d6fd69d39777494ad773be8dd9471698a777502fa92345f',
 'moltres-bagon-rise-v3':'02ae1411fbd560395d763241790973cac28e28560cdf3b2e9bd986392c18b979',
 'moltres-bagon-rise-v2':'17a6ec7b544a05ae14a106e03b724c14c3d99e1db45e5f8b587c767ad0225034',
 'moltres-warm-lee-v3':'9764d7ed7df2bd201c7c012c21eed23cf6515a9ffcb76f291f035f1922533bcc',
 'moltres-warm-lee-v2':'daf33a91738857631edaa32d35deddd1e9e0f4341f89837d379bd6859e85a6bd',
 'moltres-warm-lee-v1':'b541f001107a92b2c213507a4a22dd336b44dac0840207550b91f368a54750ae',
 'physical-starter-combined':'02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7',
 'leegrass-namespaced-v3-physical':'a15f9af3e6057a825393a6b7847829b346c21881a5ae8fd90dfa29741b640301',
 'leegrass-namespaced-v3':'255d9f797b99ac151f10de2326340f41421f990aa870b37198b20741afc16a20',
 'leegrass-v3-physical':'096659d42d498de388796b37e9898265e881354776904b40e86140d940bfa652',
 'leegrass-final-meadow-v1':'81d474414f9c1ede4e3db455f885215d7e8e085e30017b58e2e709916d350bcf',
 'ashford-v3-cinder-nook-physical':'9156a68b7133113ccc68bb548d53e836d6101477a2b811a6d490c987aca3c10b',
 'stillwing-perch-v1':'97e30cb05e2407b2fa658300e1dac951315cef37d29e9110fa9e3c0866899bbc',
 'stormlee-landmark-v5':'c53ef707f93c69e7185ab0488cc176d77491b340c5d82151f0e8b4d143a62543',
 'stormlee-landmark-v4':'e2c6360b7a343a2c1726d08b8fb45eaedab25645ac23c9c40de17c006e905ced',
 'stormlee-landmark-v3':'bfa167728ebe06670fb273e4af769dabb8c8fd3f33c7cbab49ea51177225b9f5',
 'stormlee-landmark-v2':'3861fcda6c47d6698d7c4a59afc8fcd690ba8920c57140a304e156be46137900',
 'stormlee-landmark-v1':'5333dde21d9f5851ff0f6f168b197da72e8ca0de93a3cb3cc506edc269e04a01',
 'ashford-cave-final-v3':'f410ab4f2ab4b726e3e6a689b60481e3784541ac33e6ff3b9f28fdd5dbad6d8a',
 'ashford-cave-final-v2':'d4a19fd8b18b9e2a146d4e1a06c0fa4afa5bd5e41f829e462702ec8da69e5d38',
 'ashford-cave-final-v1':'860dad885aa3fc86202c126d61e4428b0e809362099a6ca259ee3e3daa539a06',
 'moraine-final-v2':'e993a7348ad6efa087432d34cc76c6fa9ea31a81c3a65ffb6c7af13aaf74e2b0',
 'moraine-final-v1':'305c88aee1d089821fec205c89539f1fe43234c69a00d9da06052fdce588cf69',
}
COOK_REVISIONS=frozenset(('ashford-v3-cinder-nook-physical','leegrass-v3-physical','leegrass-namespaced-v3-physical','physical-starter-combined','moltres-warm-lee-v1','leegrass-detail-v1','moltres-warm-lee-v2','moltres-warm-lee-v3','moltres-bagon-rise-v1','moltres-bagon-rise-v2','moltres-bagon-rise-v3','articuno-frozen-seep-v1','articuno-frozen-seep-v2','zapdos-training-terrace-v1','commercial-shelf-v1','stormbird-monument-v1','stormbird-monument-v2','stormbird-monument-v3','stormbird-monument-v4','emberwell-flamebird-v1','emberwell-flamebird-v2','stillwing-rimebird-v1','stillwing-rimebird-v2','physical-blackglass-hosts-v1','physical-gather-hosts-v2','starter-acreage-v1','acreage-gathering-combined','wet-late-combined','wet-capacity-combined','wet-hunt-fans-combined','wet-sorting-arch-combined','wet-seventy-two-combined'))
COMMERCIAL_REVISIONS=frozenset(('commercial-shelf-v1','stormbird-monument-v1','stormbird-monument-v2','stormbird-monument-v3','stormbird-monument-v4','emberwell-flamebird-v1','emberwell-flamebird-v2','stillwing-rimebird-v1','stillwing-rimebird-v2','physical-blackglass-hosts-v1','physical-gather-hosts-v2','starter-acreage-v1','acreage-gathering-combined','wet-late-combined','wet-capacity-combined','wet-hunt-fans-combined','wet-sorting-arch-combined','wet-seventy-two-combined'))
PRED=re.compile(r'\b(if|unless) block\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)')
LITERAL=re.compile(r'minecraft:[a-z0-9_]+\Z')
INTEGER=re.compile(r'-?\d+\Z')
TAG='#origins_iceglass_optics:passable'
TAGFILE='data/origins_iceglass_optics/tags/block/passable.json'
PASSABLE=frozenset(('minecraft:air','minecraft:cave_air','minecraft:void_air'))

def digest(p):return sha256(p.read_bytes()).hexdigest()
def need(ok,why):
    if not ok:raise ValueError(why)

def extract(runtime):
    fixed=defaultdict(list); relative=[]; tag=None; packs=0
    with ZipFile(runtime) as outer:
        for name in outer.namelist():
            if not(name.startswith('datapacks/') and name.endswith('.zip')):continue
            packs+=1
            with ZipFile(BytesIO(outer.read(name))) as z:
                if TAGFILE in z.namelist():
                    need(tag is None,'duplicate exact passable tag')
                    val=json.loads(z.read(TAGFILE));need(set(val)=={'values'} and frozenset(val['values'])==PASSABLE,'unknown passable tag')
                    tag=PASSABLE
                for fn in z.namelist():
                    if not fn.endswith('.mcfunction'):continue
                    for i,line in enumerate(z.read(fn).decode().splitlines(),1):
                        if not line.startswith(('execute ','return run execute ')):continue
                        for m in PRED.finditer(line):
                            kind,x,y,t,block=m.groups()
                            ref=f"{name.removeprefix('datapacks/')}:{fn}:{i}"
                            if not all(INTEGER.fullmatch(v) for v in (x,y,t)):
                                relative.append({'coordinate':[x,y,t],'block':block,'source':ref})
                                continue
                            need(LITERAL.fullmatch(block) is not None or block==TAG,'unsupported absolute predicate '+block)
                            fixed[(kind,(int(x),int(y),int(t)),block)].append(ref)
    need(packs==18 and tag==PASSABLE,'expected exact current eighteen packs and passable tag')
    return fixed,relative

def reader(z,*,cook_plants=False,commercial_shelf=False,blackglass_hosts=False,stormfern_hosts=False,meltwater=False):
    names=set(z.namelist())
    @lru_cache(maxsize=4)
    def region(name):
        return records(z.read(name)) if name in names else None
    @lru_cache(maxsize=48)
    def chunk(cx,cz):
        r=region(f'region/r.{cx//32}.{cz//32}.mca')
        if r is None:return None
        packet=r.get(cx%32+32*(cz%32))
        return parse_chunk(payload(packet),cx,cz,extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True,cook_plants=cook_plants,commercial_shelf=(commercial_shelf and (cx//32,cz//32)==(-4,-4)) or (blackglass_hosts and (cx//32,cz//32) in {(-2,1),(-3,1)}),stormfern_hosts=stormfern_hosts and (cx//32,cz//32)==(1,1),meltwater_sources=meltwater and (cx,cz)==(-81,-28)) if packet is not None else None
    def get(point):
        x,y,t=point;c=chunk(x//16,t//16)
        return None if c is None else c.get((x%16,y,t%16),'minecraft:air')
    return get

def truth(kind,block,actual):
    if actual is None:return None
    matched=actual in PASSABLE if block==TAG else actual==block
    return matched if kind=='if' else not matched

def audit(runtime,base,candidate,revision):
    need(digest(runtime)==RUNTIME and digest(base)==BASE,'exact canonical producer inputs required')
    need(revision in CANDIDATES and digest(candidate)==CANDIDATES[revision],'exact reviewed candidate required')
    predicates,relative=extract(runtime)
    result=[];changed=[]
    with ZipFile(base) as old,ZipFile(candidate) as new:
        before,after=reader(old),reader(new,cook_plants=revision in COOK_REVISIONS,commercial_shelf=revision in COMMERCIAL_REVISIONS,blackglass_hosts=revision in ("physical-blackglass-hosts-v1","physical-gather-hosts-v2","acreage-gathering-combined","wet-late-combined","wet-capacity-combined","wet-hunt-fans-combined","wet-sorting-arch-combined","wet-seventy-two-combined"),stormfern_hosts=revision in ("physical-gather-hosts-v2","acreage-gathering-combined","wet-late-combined","wet-capacity-combined","wet-hunt-fans-combined","wet-sorting-arch-combined","wet-seventy-two-combined"),meltwater=revision in ("wet-late-combined","wet-capacity-combined","wet-hunt-fans-combined","wet-sorting-arch-combined","wet-seventy-two-combined"))
        for (kind,p,block),refs in sorted(predicates.items()):
            a,b=before(p),after(p);x,y=truth(kind,block,a),truth(kind,block,b)
            row={'condition':kind,'at':p,'expected':block,'baseline':a,'candidate':b,
                 'baselineCondition':x,'candidateCondition':y,'occurrences':len(refs),'sources':refs}
            if x is None or y is None:row['status']='UNLOADED_OR_UNAUTHORED'
            elif x!=y:row['status']='TRUTH_CHANGED'
            elif a!=b:row['status']='EQUIVALENT_PREDICATE_MATERIAL_CHANGED'
            else:row['status']='EXACT'
            result.append(row)
            if row['status']!='EXACT':changed.append(row)
    counts={s:sum(r['status']==s for r in result) for s in ('EXACT','EQUIVALENT_PREDICATE_MATERIAL_CHANGED','TRUTH_CHANGED','UNLOADED_OR_UNAUTHORED')}
    return {'schema':'origins/expanded-runtime-fixed-block-audit/1','baseline':BASE,'runtime':RUNTIME,
            'candidate':CANDIDATES[revision],'revision':revision,'fixedUnique':len(result),
            'fixedOccurrences':sum(r['occurrences'] for r in result),'statuses':counts,'differences':changed,
            'relativeOccurrences':len(relative),'unresolvedRelativePredicates':relative,
            'allFixedTruthPreserved':counts['TRUTH_CHANGED']==counts['UNLOADED_OR_UNAUTHORED']==0,
            'runtimeMountAuthorized':False,'nativeClientObserved':False,'actualCommandExecution':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('runtime','base','candidate','out'):p.add_argument(n,type=Path)
    p.add_argument('--revision',choices=CANDIDATES,required=True);a=p.parse_args()
    report=audit(a.runtime,a.base,a.candidate,a.revision)
    with a.out.open('x') as f:json.dump(report,f,sort_keys=True,indent=2);f.write('\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('differences','unresolvedRelativePredicates')},indent=2))
