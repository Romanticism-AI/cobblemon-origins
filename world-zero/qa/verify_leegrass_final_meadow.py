"""Independent exact candidate native region/additive lineage plus all 42 signed route distances."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','platform','qa','moltres','wildlife')]
from leegrass_final_meadow import PARENT,PHYSICAL_PARENT,REGION,load,records,check,need
from pooled_native_route_graph import PooledNativeRouteGraph
from compare_landscape_routes import CENTRAL
from offline_anvil import NBT,decode_words
from galespine_lee_spall import payload

def raw_states(packet):
    result={}
    for sec in NBT(payload(packet)).root()['sections']:
        p=sec['block_states'];pal=p['palette'];v=(0,)*4096 if len(pal)==1 else decode_words(p['data'],max(4,(len(pal)-1).bit_length()),4096)
        for i,j in enumerate(v):
            entry=pal[j];name=entry['Name'];need(name.startswith('minecraft:'),'unqualified raw state')
            if name!='minecraft:air':result[i&15,sec['Y']*16+(i>>8),(i>>4)&15]=entry
    return result
CANDIDATE='255d9f797b99ac151f10de2326340f41421f990aa870b37198b20741afc16a20'
PHYSICAL_CANDIDATE='a15f9af3e6057a825393a6b7847829b346c21881a5ae8fd90dfa29741b640301'
PROOF='bcb1ada8dee416c7c034ff7547e21036270772438be9a007cbe7bf3035f45d93'
def digest(p):return sha256(p.read_bytes()).hexdigest()
def verify(base,review,proof):
    base_pin,review_pin=digest(base),digest(review)
    need((base_pin,review_pin) in ((PARENT,CANDIDATE),(PHYSICAL_PARENT,PHYSICAL_CANDIDATE)) and digest(proof)==PROOF,'wrong exact inputs')
    with ZipFile(base) as a,ZipFile(review) as b:
        old=json.loads(a.read('geometry-receipt.json'));new=json.loads(b.read('geometry-receipt.json'))
        need(old['regions'].keys()==new['regions'].keys(),'region inventory changed')
        inherited=dict(new['composition']);e=inherited.pop('leegrassFinalMeadow')
        need(inherited==old['composition'],'earlier composition proof overwritten')
        for r in old['regions']:
            if r!=REGION:need(old['regions'][r]==new['regions'][r] and a.read(r)==b.read(r),'unrelated region changed')
        x,y=a.read(REGION),b.read(REGION);before,after=records(x),records(y)
        need(before.keys()<=after.keys() and x[4096:8192]==y[4096:8192],'packet removed/timestamps changed')
        need(sorted(i for i,v in after.items() if before.get(i)!=v)==e['changedPackets'],'changed packet identity')
        retained=0
        for i in e['changedPackets']:
            state=raw_states(after[i])
            prior=raw_states(before[i]) if i in before else {}
            need(all(state.get(pos)==v for pos,v in prior.items()),'old raw material/properties changed')
            retained+=len(prior)
        oldw,neww=load(before),load(after)
        need(all(neww.get(p)==v for p,v in oldw.items()),'old voxel changed')
        add={p:v for p,v in neww.items() if p not in oldw}
        h={p[::2] for p in add}
        need(not h&{p[::2] for p in oldw} and len(h)==e['addedNativeColumns'] and len(add)==e['addedNativeBlocks'],'new footprint not strictly additive')
        local=check(oldw,add,h)
        need(all(e[k]==json.loads(json.dumps(v)) for k,v in local.items()),'exact local route mismatch')
    rows=json.loads(proof.read_bytes())['candidateWaypoints']
    need(len(rows)==21 and len({tuple(w['feet']) for w in rows})==21,'wrong signed waypoint inventory')
    if base_pin==PHYSICAL_PARENT:
        sys.path.insert(0,str(ROOT/'economy'))
        from verify_regional_cook_footprint_routes import CookRouteGraph
        g=CookRouteGraph(review)
    else:g=PooledNativeRouteGraph(review,review_pin)
    central=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        r=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in r if w['category']=='sanctuary')
        d=g.distances(home,{tuple(w['feet']) for w in r})
        for w in r:
            f=tuple(w['feet']);need((central[f],d[f])==(w['steps_from_archive'],w['steps_from_sanctuary']),'changed campaign route '+w['name'])
    return dict(candidate=review_pin,parent=base_pin,preservedSignedDistances=42,unchangedRegions=len(old['regions'])-1,
                addedNativeBlocks=len(add),addedNativeColumns=len(h),oldStancesPreserved=True,retainedExactNamespacedBlockStates=retained,nativePlayer=False,visualApproval=False)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','review','proof'):p.add_argument(n,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),indent=2))
