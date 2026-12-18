"""Encode only the reviewed Fulgar Backwater source blueprint in a separate inert region."""
from collections import defaultdict
import zlib

from galespine_lee_spall import records,payload,chunk_key
from offline_anvil import (SECTOR,MIN_Y,chunk_nbt,parse_chunk,field,string,compound,tag_array,
                           padded_words,decode_words,NBT)
from rimefold_basin import req

SENTINEL='minecraft:warped_nylium'
WATER='minecraft:water'
FAKE_FIELD=field(8,'Name',string(SENTINEL))+b'\0'
SOURCE_FIELD=field(8,'Name',string(WATER))+field(10,'Properties',compound([field(8,'level',string('0'))]))+b'\0'


def read_wet(raw,cx,cz):
    c=NBT(raw).root()
    req((c['DataVersion'],c['xPos'],c['zPos'],c['Status'])==(3955,cx,cz,'minecraft:full'),
        'unexpected structural chunk')
    req(not any(c[k] for k in ('fluid_ticks','block_ticks','block_entities')),'wet export must not queue any active ticks')
    out={}
    for section in c['sections']:
        states=section['block_states']
        palette=states['palette']
        for e in palette:
            req(e['Name']!=SENTINEL,'private sentinel escaped into real palette')
            if e['Name']==WATER:req(e.get('Properties')=={'level':'0'},'not explicitly encoded as source')
        indices=decode_words(states['data'],max(4,(len(palette)-1).bit_length()),4096) if len(palette)>1 else (0,)*4096
        for i,n in enumerate(indices):
            m=palette[n]['Name']
            if m!='minecraft:air':
                out[i%16,section['Y']*16+(i>>8),(i>>4)%16]=m
    return c,out


def write_wet(dry,wet):
    by_chunk=defaultdict(dict)
    for (x,y,z),m in wet.items():
        req(m=='water' and (x//512,z//512)==(3,1),'unreviewed wet palette/member')
        by_chunk[x//16,z//16][x%16,y,z%16]=SENTINEL
    original=records(dry);copied=dict(original)
    for (cx,cz),adds in sorted(by_chunk.items()):
        k=chunk_key(cx,cz)
        before=parse_chunk(payload(original[k]),cx,cz,extra_dry={'moss_block'},persistent_spruce=True)
        req(not before.keys()&adds.keys() and SENTINEL not in before.values(),'wet placement touches dry terrain')
        raw=chunk_nbt(cx,cz,before|adds,persistent_spruce=True)
        req(FAKE_FIELD in raw,'source is not in encoded palette')
        raw=raw.replace(FAKE_FIELD,SOURCE_FIELD)
        height_all=[0]*256;floor=[0]*256
        for x,y,z in before.keys()|adds.keys():
            i=x+16*z
            height_all[i]=max(height_all[i],y-MIN_Y+1)
            if (x,y,z) in before:floor[i]=max(floor[i],y-MIN_Y+1)
        before_floor=field(12,'OCEAN_FLOOR',tag_array(padded_words(height_all,9)))
        after_floor=field(12,'OCEAN_FLOOR',tag_array(padded_words(floor,9)))
        req(raw.count(before_floor)==1,'exact water-aware ocean floor field was not located')
        raw=raw.replace(before_floor,after_floor)
        c,readback=read_wet(raw,cx,cz)
        req(readback==before|{p:WATER for p in adds},'source encoding changed dry solids')
        req(decode_words(c['Heightmaps']['OCEAN_FLOOR'],9,256)==floor and
            decode_words(c['Heightmaps']['WORLD_SURFACE'],9,256)==height_all,'source invalidated relevant heightmaps')
        comp=zlib.compress(raw,9)
        packet=(len(comp)+1).to_bytes(4,'big')+b'\x02'+comp
        copied[k]=packet+bytes((-len(packet))%SECTOR)
    header=bytearray(SECTOR);i=2
    for k,p in sorted(copied.items()):
        n=len(p)//SECTOR
        req(n<256,'oversize candidate chunk')
        header[4*k:4*k+4]=i.to_bytes(3,'big')+bytes([n])
        i+=n
    out=bytes(header)+dry[SECTOR:2*SECTOR]+b''.join(p for _,p in sorted(copied.items()))
    decoded=records(out)
    req(decoded==copied,'unstable wet region allocation')
    return out,len(by_chunk)
