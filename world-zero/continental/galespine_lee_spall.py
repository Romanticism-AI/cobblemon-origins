"""Exact private additive Galespine lee talus; normal world build is unchanged."""
import argparse
from collections import defaultdict,deque,Counter
from hashlib import sha256
from math import dist,floor
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
import sys
import zlib

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'platform'))
from offline_anvil import parse_chunk,chunk_nbt,SECTOR
from galespine_pasture import SOUTH,NORTH,CREST,LEE
from moraine_seam import cross

JOB='a3e62bc30972c646cf1f9b69c052aced8abae4981835a674b09106b0c48dfa1a'
PROOF='577ee5d631349a0e68ac1029dbdbc90fd0b9fc003458fab298eef17e4e917d82'
HOSTED='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
REGION=(4,-2)
REGION_NAME='region/r.4.-2.mca'
TARGET_CHUNK=(145,-40)
SCOUT=(2332,156,-633)
ROAD=(2313,145,-629)
SEARCH=[(2341,154,-631),(2344,154,-628),(2345,154,-626)]
OLD_RIB=[(2327,163,-638),(2328,162,-639),(2330,161,-640)]
MOSS='moss_block'
# Explicit authored section: windward buttress, one carbonate break and a
# feathered lee toe. No plants on the route and no cloned/random objects.
# Each row: old absolute roof height and new blocks upward from it.
PIECES={
 (2327,-637):(157,('smooth_basalt','basalt','basalt')),
 (2328,-637):(157,('basalt','smooth_basalt')),
 (2328,-638):(157,('smooth_basalt','basalt','calcite')),
 (2329,-639):(157,('smooth_basalt','calcite','smooth_basalt')),
 (2329,-638):(157,('basalt','calcite')),
 (2329,-637):(157,('basalt','calcite')),
 (2330,-639):(157,('basalt','basalt')),
 (2330,-638):(157,('basalt','andesite')),
 (2330,-637):(157,('andesite','calcite')),
 (2330,-636):(156,('tuff',MOSS)),
 (2331,-639):(157,('smooth_basalt','basalt')),
 (2331,-638):(157,('basalt','calcite')),
 (2331,-637):(157,('andesite',)),
 (2331,-636):(156,(MOSS,)),
 (2332,-639):(157,('basalt',)),
 (2332,-638):(157,('andesite','tuff')),
 (2332,-637):(156,('tuff',MOSS)),
 (2332,-636):(156,('tuff',)),
 (2333,-638):(157,('tuff',)),
 (2333,-637):(156,('tuff',)),
 (2333,-636):(156,(MOSS,)),
 (2333,-635):(156,('andesite',)),
 (2334,-637):(156,('andesite',)),
 (2334,-636):(156,('tuff',)),
 (2335,-636):(156,('tuff',)),
}
NEIGHBORS=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))

def digest(b):
    return sha256(b).hexdigest()

def pin(path,sha):
    b=path.read_bytes()
    if digest(b)!=sha:raise ValueError('Unreviewed Galespine input '+path.name)
    return b

def records(raw):
    if len(raw)<2*SECTOR or len(raw)%SECTOR:
        raise ValueError('Bad native region length')
    out={};used={0,1}
    for i in range(1024):
        pointer=int.from_bytes(raw[i*4:i*4+3],'big')
        count=raw[i*4+3]
        if not pointer and not count:continue
        sectors=set(range(pointer,pointer+count))
        if pointer<2 or not count or sectors&used or (pointer+count)*SECTOR>len(raw):
            raise ValueError('Bad native region sector allocation')
        used.update(sectors)
        start=pointer*SECTOR
        size=int.from_bytes(raw[start:start+4],'big')
        if not 2<=size<=count*SECTOR-4 or raw[start+4]!=2:
            raise ValueError('Only exact canonical zlib chunks accepted')
        packet=raw[start:start+count*SECTOR]
        if any(packet[4+size:]):raise ValueError('Nonzero chunk padding')
        out[i]=packet
    if len(used)*SECTOR!=len(raw):
        raise ValueError('Unaudited region sectors')
    return out

def chunk_key(cx,cz):
    return cx%32+32*(cz%32)

def payload(packet):
    size=int.from_bytes(packet[:4],'big')
    decoder=zlib.decompressobj()
    result=decoder.decompress(packet[5:4+size],512_000)
    if not decoder.eof or decoder.unused_data or decoder.unconsumed_tail:raise ValueError('Unaudited chunk stream')
    return result

def write_region(old,all_packets,key,data):
    # Relocate sectors if needed, but preserve all untouched chunk packets
    # and the original timestamp table byte-for-byte.
    compressed=zlib.compress(data,9)
    blob=(len(compressed)+1).to_bytes(4,'big')+b'\x02'+compressed
    packets=dict(all_packets)
    packets[key]=blob+bytes((-len(blob))%SECTOR)
    header=bytearray(SECTOR); sector=2; stream=[]
    for i,packet in sorted(packets.items()):
        n=len(packet)//SECTOR
        header[i*4:i*4+4]=sector.to_bytes(3,'big')+bytes([n])
        stream.append(packet);sector+=n
    return bytes(header)+old[SECTOR:2*SECTOR]+b''.join(stream)

def walk(b,start,target):
    floors=defaultdict(set)
    for x,y,z in b:
        if (x,y+1,z) not in b and (x,y+2,z) not in b and b[x,y,z]!=MOSS:
            floors[x,z].add(y+1)
    if target[1] not in floors[target[0],target[2]] or start[1] not in floors[start[0],start[2]]:
        raise ValueError('Scout or road no longer standable')
    q=deque([start]); parents={start:None}
    while q:
        x,y,z=p=q.popleft()
        if p==target:break
        for a,c in [(x+1,z),(x-1,z),(x,z+1),(x,z-1)]:
            for h in floors[a,c]:
                k=(a,h,c)
                if k in parents or abs(h-y)>1:continue
                if h>y and (x,y+2,z) in b or h<y and (a,h+2,c) in b:continue
                parents[k]=p;q.append(k)
    if target not in parents:raise ValueError('Scout not reachable and reversible')
    p=target; result=[]
    while p is not None:
        result.append(p);p=parents[p]
    return result[::-1]

def first_hit(b,eye,target):
    n=max(1,int(dist(eye,target)*40))
    for i in range(1,n+1):
        cell=tuple(floor(v+(w-v)*i/n) for v,w in zip(eye,target))
        if cell in b:return cell
    return None

def plan(job,proof,archive):
    j=json.loads(pin(job,JOB)); p=json.loads(pin(proof,PROOF));pin(archive,HOSTED)
    if j['job_id']!='galespine_field' or p['realm']!='zapdos' or any(c['realm']!='zapdos' for c in j['chunks']):
        raise ValueError('Unreviewed habitat owner')
    route={(x,y,z) for q in (SOUTH,NORTH,CREST,LEE) for (x,z),y in cross(q).items()}
    habitat={tuple(q) for q in p['candidate_habitat_ground']}
    raw={(16*c['cx']+x,y,16*c['cz']+z):m for c in j['chunks'] for x,z,lo,hi,m in c['columns'] for y in range(lo,hi+1)}
    with ZipFile(archive) as source:
        native=source.read('ORIGINS-Private-Rehearsal/'+REGION_NAME)
    packets=records(native); cx,cz=TARGET_CHUNK; index=chunk_key(cx,cz)
    native_bytes=payload(packets[index])
    base=parse_chunk(native_bytes,cx,cz)
    if chunk_nbt(cx,cz,base)!=native_bytes:
        raise ValueError('Exact target native chunk contains metadata beyond the canonical writer')
    owned={(x-16*cx,y,z-16*cz):'minecraft:'+m for (x,y,z),m in raw.items() if (x//16,z//16)==TARGET_CHUNK}
    if owned!=base:
        raise ValueError('Another native owner occupies or changes the target chunk')
    addition={}
    margin={(x,z) for x,_,z in route|habitat}
    for (x,z),(floor_y,stack) in PIECES.items():
        if (x//16,z//16)!=TARGET_CHUNK or any((x+u,z+v) in margin for u in range(-2,3) for v in range(-2,3)):
            raise ValueError('Spall crosses a protected route, habitat margin, or owner')
        if raw.get((x,floor_y,z))!='andesite' or raw.get((x,floor_y+1,z)) is not None:
            raise ValueError('Spall has lost its original support')
        for i,mat in enumerate(stack,1):
            cell=(x,floor_y+i,z)
            if cell in raw:raise ValueError('Spall overwrite')
            addition[cell]=mat
    live={**raw,**addition}
    if any(live.get(q)!='basalt' for q in OLD_RIB):
        raise ValueError('Lost parent basalt rib silhouette')
    def touching(q):
        return [(q[0]+u,q[1]+v,q[2]+w) for u,v,w in NEIGHBORS]
    contacts=[q for q in addition if any(t in raw and raw[t]=='smooth_basalt' for t in touching(q))]
    if len(contacts)<2:
        raise ValueError('Debris must root into the actual original rib, not float as a prefab')
    if any(not all(raw.get((x,y+h,z))==live.get((x,y+h,z)) for h in (-1,0,1,2)) for x,y,z in route|habitat):
        raise ValueError('Changed dry route or habitat witness')
    scout_before,scout_after=(walk(g,ROAD,SCOUT) for g in (raw,live))
    reverse=walk(live,SCOUT,ROAD)
    if len(scout_before)!=len(scout_after) or len(reverse)!=len(scout_after) or len(scout_after)<20:
        raise ValueError('Natural scout contour/return changed or not meaningful')
    eye=(SCOUT[0]+.5,SCOUT[1]+1.62,SCOUT[2]+.5)
    surfaces=[]
    for x,y,z in SEARCH:
        if (x,y+1,z) not in habitat or first_hit(live,eye,(x+.5,y+.25,z+.5))!=(x,y,z):
            raise ValueError('Original signed hunt view was obstructed')
        surfaces.append({'block':[x,y,z],'material':live[x,y,z]})
    visible_add={}
    for q,m in addition.items():
        if first_hit(live,eye,tuple(v+.5 for v in q))==q:
            visible_add.setdefault(m,q)
    if not {'calcite','basalt',MOSS}<=visible_add.keys():
        raise ValueError(('Slope lacks before/after contrast from the real lee position',visible_add))
    rendered={**base,**{(x%16,y,z%16):'minecraft:'+m for (x,y,z),m in addition.items()}}
    patched=write_region(native,packets,index,chunk_nbt(cx,cz,rendered))
    review=records(patched)
    if review.keys()!=packets.keys() or any(v!=review[i] for i,v in packets.items() if i!=index) or native[SECTOR:2*SECTOR]!=patched[SECTOR:2*SECTOR]:
        raise ValueError('Changed unrelated native chunk packet')
    new=parse_chunk(payload(review[index]),cx,cz,extra_dry={MOSS})
    if new!=rendered or any(new.get(k)!=v for k,v in base.items()) or len(new)-len(base)!=len(addition):
        raise ValueError('Native differential is not strictly additive')
    return patched,{'schema':'origins/private-galespine-lee-spall/1',
        'hosted_rehearsal_sha256':HOSTED,'exact_job_sha256':JOB,'exact_proof_sha256':PROOF,
        'source_region_sha256':digest(native),'candidate_region_sha256':digest(patched),'changed_native_chunk':TARGET_CHUNK,
        'literal_untouched_chunk_packets':len(packets)-1,'added_materials':dict(sorted(Counter(addition.values()).items())),
        'added_count':len(addition),'air_to_solid_only':True,'removed_or_replaced_original_blocks':0,
        'added_blocks':[(*q,m) for q,m in sorted(addition.items())],
        'old_rib':OLD_RIB,'scout_original_stance':SCOUT,'scouting_roads_preserved':len(route),
        'protected_habitat_count':len(habitat),'original_north_lane':ROAD,'scout_recognition_geometry_only':True,
        'scout_route_exact':scout_after,'scout_route_dry_steps_each_way':len(scout_after)-1,
        'visible_candidate_ground':surfaces,'visible_spall_from_scout':visible_add,
        'spawn_claim_or_reward':False,'runtime_client_verified':False,'default_world_modified':False}

def export(job,proof,archive,output):
    region,receipt=plan(job,proof,archive)
    with ZipFile(output,'x',compression=ZIP_DEFLATED,compresslevel=9) as out:
        for name,data in [(REGION_NAME,region),('Galespine-Lee-Spall-Evidence.json',(json.dumps(receipt,indent=2)+'\n').encode())]:
            zi=ZipInfo(name,(2024,1,1,0,0,0));zi.compress_type=ZIP_DEFLATED
            out.writestr(zi,data)
    return receipt

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('job','proof','archive','output'):p.add_argument(k,type=Path)
    a=p.parse_args()
    print(json.dumps(export(a.job,a.proof,a.archive,a.output),indent=2))
