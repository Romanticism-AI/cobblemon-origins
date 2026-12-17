"""Offline sparse resource evidence only. Never emits mcfunctions or enables economy."""
import argparse
from collections import Counter, deque
from dataclasses import dataclass, field
import gzip
from hashlib import sha256
import json
from pathlib import Path

SOURCE='6038ebd463fb730c5ff3e39457b934a53f324d6a'
MASK='7c98557263b003b069171d5923f07ac39300d8725d710da63dd6f4cd78b2ea2c'
CASES={
 'Lockbank-Freight':('zapdos','lockbank_seam','clay',(1397,66,318),(1398,67,318),
    'af2bb2620281b531c30194cd440518282f4104d3194e803c750674d2ab6e59e4',
    'c99c2808c4111bd8fbbbf3171e98c5ba94c73fcbc32704357ed9e8d1589388e5','lockbank_silt_clay','Lockbank Silt Clay'),
 'Redwash-Quarry':('moltres','redwash_seam','calcite',(-1326,108,584),(-1325,109,584),
    'c0e36d7fb0f100521eb0e0478a011631943aff75dc7f48f58e3937d3f7b102ae',
    '64d9a3adef97cc48cd37ec83c345bfac8e7051369135a7c8599078ccfd82f708','redwash_calcite','Redwash Calcite'),
}
LAB=((0,0,319,431),(-1024,768,-705,1015),(1024,768,1163,1023))
OFF={'geometry_public':False,'economy':False,'harvest':False,'craft':False,'activation':False,'sales':False,'xp':False}

def digest(data):return sha256(data).hexdigest()

def materialize(job, masks, realm):
    coords={}
    selected={(c['cx'],c['cz']):tuple(int(x,16) for x in c['rows']) for c in masks['realms'][realm]['chunks']}
    seen=set()
    for chunk in job['chunks']:
        cx,cz=chunk['cx'],chunk['cz']
        if (cx,cz) in seen or chunk['realm']!=realm:raise ValueError('Repeated chunk or wrong realm')
        seen.add((cx,cz))
        if any(cx*16<=x1 and cx*16+15>=x0 and cz*16<=z1 and cz*16+15>=z0 for x0,z0,x1,z1 in LAB):
            raise ValueError('Touches Lab reservation')
        if sum(hi-lo+1 for _,_,lo,hi,_ in chunk['columns'])>4096:raise ValueError('Chunk overflow')
        for i,j,lo,hi,material in chunk['columns']:
            if not (0<=i<16 and 0<=j<16 and -64<=lo<=hi<=319 and selected.get((cx,cz),(0,)*16)[j]&(1<<i)):
                raise ValueError('Voxel outside assigned mask')
            for y in range(lo,hi+1):
                p=(cx*16+i,y,cz*16+j)
                if p in coords:raise ValueError('Overlapping voxels')
                coords[p]=material
    return coords

def dry_walk(vox,entry,target):
    air={'air','cave_air','void_air'}
    below=lambda p:(p[0],p[1]-1,p[2])
    above=lambda p:(p[0],p[1]+1,p[2])
    def standing(p):return vox.get(below(p),'air') not in air|{'water','lava'} and vox.get(p,'air') in air and vox.get(above(p),'air') in air
    if not standing(entry):raise ValueError('No dry route origin')
    seen={entry:0}; q=deque([entry])
    while q:
        p=q.popleft()
        if p==target:return seen[p]
        x,y,z=p
        for u,v in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
            for h in (y,y+1,y-1):
                t=(u,h,v)
                if t in seen or not standing(t):continue
                if h>y and vox.get((x,y+2,z),'air') not in air:continue
                if h<y and vox.get((u,y+1,v),'air') not in air:continue
                seen[t]=seen[p]+1;q.append(t)
    raise ValueError('No dry route to stance')

def bind(case,job_bytes,proof_bytes,mask_bytes):
    if mask_bytes[:2]==b'\x1f\x8b':mask_bytes=gzip.decompress(mask_bytes)
    realm,job_id,stone,block,stand,jsh,psh,key,label=CASES[case]
    if (digest(job_bytes),digest(proof_bytes),digest(mask_bytes))!=(jsh,psh,MASK):
        raise ValueError('Job, seam proof or reservation mask differs from 6038ebd')
    job,proof,masks=map(json.loads,(job_bytes,proof_bytes,mask_bytes))
    if job['schema']!='origins.world-zero.sparse-job.v1' or not job['private_test'] or job['job_id']!=job_id or job['mask_sha256']!=MASK:
        raise ValueError('Job is not an identity-bound private sparse seam')
    candidate=proof['resource_candidate']
    if proof['realm']!=realm or proof['status']!='authored_private_geometry_not_installed' or candidate!={
        'block':list(block),'material':stone,'use_from':list(stand),'status':'verified_material_not_harvestable'}:
        raise ValueError('Invalid target in approved geometry proof')
    vox=materialize(job,masks,realm)
    if vox.get(block)!=stone or vox.get((block[0],block[1]+1,block[2]),'air') not in {'air','cave_air','void_air'}:
        raise ValueError('Resource mismatch or no exposed face')
    if abs(block[0]-stand[0])+abs(block[2]-stand[2])!=1 or stand[1]-block[1]!=1:
        raise ValueError('Invalid near-face stance')
    steps=dry_walk(vox,tuple(proof['entry']),stand)
    if steps!=proof['spur_steps']:raise ValueError('Path cost differs from witnessed seam')
    return dict(id=key,label=label,realm=realm,source_revision=SOURCE,job_id=job_id,stage='off_private_sparse_proof',
        switches=OFF.copy(),coordinate_space='reserved_continental_world_xyz',host=list(block),host_block='minecraft:'+stone,
        stand_feet=list(stand),entry=list(proof['entry']),audited_dry_steps=steps,
        job_sha256=jsh,proof_sha256=psh,decoded_mask_sha256=MASK,
        proposed_resource=dict(profession='Miner',layout='fixed_common',rare='curated_dynamic_not_bound',quality=[1,2,3],
            loot_id=None,reset_ticks=None,outputs_per_cycle=None,no_terrain_break=True))

@dataclass
class ConservationModel:
    """Reference ledger only. No game functions or player impact."""
    stand:tuple
    owner:str|None=None
    last:int=0
    lock:int=0
    hits:int=0
    quality:int=1
    due:int=0
    cycle:int=0
    latest_tick:int=0
    pending:set=field(default_factory=set)
    seen:set=field(default_factory=set)
    paid:set=field(default_factory=set)
    goods:dict=field(default_factory=dict)

    def hit(self,p,tick,event,stand):
        if tuple(stand)!=self.stand:return 'wrong_position'
        if event in self.seen:return 'duplicate'
        if tick<self.latest_tick:return 'stale'
        self.latest_tick=tick
        self.seen.add(event)
        if tick<self.due:return 'exhausted'
        if self.owner is not None and tick>=self.lock:self.owner=None;self.hits=0;self.quality=1
        if self.owner is not None and self.owner!=p:return 'reserved'
        if self.hits and not 6<=tick-self.last:return 'too_soon'
        if self.hits and 8<=tick-self.last<=14:self.quality+=1
        self.owner=p;self.hits+=1;self.last=tick;self.lock=tick+100
        if self.hits!=3:return 'working'
        self.due=tick+600
        self.cycle+=1
        receipt=(self.stand,self.cycle,p,self.quality)
        self.owner=None;self.hits=0;self.quality=1
        self.pending.add(receipt)
        return receipt

    def issue(self,receipt):
        if receipt not in self.pending or receipt in self.paid:return False
        stand,cycle,player,q=receipt
        self.pending.remove(receipt)
        self.paid.add(receipt)
        self.goods.setdefault(player,Counter())[q]+=1
        return True

def downgrade(bag,q):
    if q not in (2,3) or bag[q]<1:return False
    bag[q]-=1;bag[1]+=1
    return True

def consume_three_q1(bag):
    if bag[1]<3:return False
    bag[1]-=3
    return True

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--proof-folder',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    mask=(a.proof_folder/'Continental-Masks.json.gz').read_bytes()
    rows=[bind(n,(a.proof_folder/(n+'-Sparse-Job.json')).read_bytes(),(a.proof_folder/(n+'-Seam-Proof.json')).read_bytes(),mask) for n in CASES]
    doc=dict(schema='origins.sparse-resource-bindings.v1',scope='offline_no_runtime_emitted',bindings=rows)
    a.output.write_text(json.dumps(doc,sort_keys=True,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main()
