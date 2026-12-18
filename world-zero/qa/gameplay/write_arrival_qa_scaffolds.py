"""Build only a tiny dry QA overlay, never stage a world or boot Minecraft."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json
import re
from arrival_natural_fall_survey import main
from arrival_home_return_columns import pin, WORLD, MARK, PINS, parse_chunk, payload, records, chunk_key
from galespine_lee_spall import write_region
from offline_anvil import chunk_nbt, padded_words, decode_words, field, string, compound, tag_array, HEIGHTS
from save_evidence import NBT

SCHEMA='origins.world-zero.offline-anvil-receipt.v1'
LADDER=re.compile(r'minecraft:ladder\[facing=(east|south|west|north),waterlogged=false\]')
REGION=re.compile(r'region/r\.-?\d+\.-?\d+\.mca')
EXPECTED_CHANGES=171
def digest(b):
    return sha256(b).hexdigest()
def check(ok,msg):
    if not ok: raise ValueError(msg)
def once(b,old,new):
    check(b.count(old)==1,'unexpected NBT patch cardinality')
    return b.replace(old,new,1)
def height(cells,nonair):
    h=[0]*256
    for (x,y,z),m in cells.items():
        if nonair or not LADDER.fullmatch(m):
            k=x+16*z; h[k]=max(h[k],y+65)
    return h

def build_chunk(old,cx,cz,add):
    prior=parse_chunk(old,cx,cz)
    check(chunk_nbt(cx,cz,prior)==old,'source chunk must exactly roundtrip canonical NBT before QA edits')
    check(prior.keys().isdisjoint(add),'candidate attempted to overwrite old voxel')
    check(all(v=='minecraft:stone_bricks' or LADDER.fullmatch(v) for v in add.values()),'not an allowed QA support state')
    cells=prior|add
    raw=chunk_nbt(cx,cz,cells)
    root=NBT(raw).root()
    # Replace only the encoder's private placeholder palette strings. Other stock
    # palettes and Properties stay untouched. WORLD_SURFACE includes ladders;
    # dry ladders do not block motion or contain fluid for the other heights.
    for sec in root['sections']:
        for v in sec['block_states']['palette']:
            m=v['Name']
            if match:=LADDER.fullmatch(m):
                old_entry=field(8,'Name',string(m))+b'\0'
                new_entry=field(8,'Name',string('minecraft:ladder'))+field(10,'Properties',compound([
                    field(8,'facing',string(match[1])),field(8,'waterlogged',string('false'))]))+b'\0'
                # This same palette compound may recur in more than one section.
                check(old_entry in raw or new_entry in raw,'missing exact ladder palette placeholder')
                raw=raw.replace(old_entry,new_entry)
    for n in HEIGHTS:
        expected=height(cells,n=='WORLD_SURFACE')
        oldfield=field(12,n,tag_array(padded_words(height(cells,True),9)))
        raw=once(raw,oldfield,field(12,n,tag_array(padded_words(expected,9))))
    before=NBT(old).root(); after=NBT(raw).root()
    check({k:v for k,v in before.items() if k not in ('sections','Heightmaps')}==
          {k:v for k,v in after.items() if k not in ('sections','Heightmaps')},'unrelated stock chunk metadata changed')
    observed={}
    seen=set()
    for sec in after['sections']:
        sy=sec['Y']
        check(sy not in seen and sec['biomes']=={'palette':['minecraft:plains']},'stock section metadata changed')
        seen.add(sy)
        states=sec['block_states']; palette=[]
        for row in states['palette']:
            m=row['Name']
            if m=='minecraft:ladder':
                prop=row.get('Properties',{})
                m=f"minecraft:ladder[facing={prop.get('facing')},waterlogged={prop.get('waterlogged')}]"
                check(set(prop)=={'facing','waterlogged'} and LADDER.fullmatch(m),'wrong actual ladder state')
            else: check('Properties' not in row,'unexpected unrelated blockstate property')
            palette.append(m)
        ids=decode_words(states['data'],max(4,(len(palette)-1).bit_length()),4096) if len(palette)>1 else [0]*4096
        for i,k in enumerate(ids):
            if palette[k]!='minecraft:air':observed[i&15,sy*16+(i>>8),(i>>4)&15]=palette[k]
    check(observed==cells,'QA chunk readback diff is not exact original plus manifest')
    for n,raw_h in after['Heightmaps'].items():
        check(decode_words(raw_h,9,256)==height(cells,n=='WORLD_SURFACE'),'wrong exact ladder heightmap')
    return raw,len(add)

def region_count(old,rx,rz):
    a=records(old)
    dry=0
    for k,p in a.items():
        chunk=NBT(payload(p)).root()
        check((chunk['xPos'],chunk['zPos'],chunk['DataVersion'])==(rx*32+k%32,rz*32+k//32,3955),
              'changed-region original identity mismatch')
        for section in chunk['sections']:
            states=section['block_states']
            palette=[r['Name'] for r in states['palette']]
            if len(palette)==1:
                dry+=4096 if palette[0]!='minecraft:air' else 0
            else:
                dry+=sum(palette[i]!='minecraft:air' for i in decode_words(states['data'],max(4,(len(palette)-1).bit_length()),4096))
    return len(a),dry

def build(source,out):
    survey=main(source)
    marker=json.loads(pin(source/'Waterworks-Twelve-Fields.json',MARK))
    check(len(marker['regions'])==42 and all(REGION.fullmatch(n) for n in marker['regions']),'unreviewed historical scope')
    expected=defaultdict(lambda:defaultdict(dict))
    for realm,(home,_) in PINS.items():
        w=survey['worlds'][realm]
        check(not w['candidates'] and len(w['scaffold'])==1,'needs the reviewed exact fallback only')
        plan=w['scaffold'][0]['candidateOnly']
        check(len(plan['additions'])==57 and plan['minLandingHorizontalOffsetSquared']==169,'scaffold options changed')
        for x,y,z,m in plan['additions']:
            check((x-home[0])**2+(z-home[2])**2>=100,'signed home/support lie inside exclusion')
            cx,cz=x//16,z//16
            expected[cx//32,cz//32][cx,cz][x%16,y,z%16]=m
    check(len(expected)==3,'not exactly three tiny separated support regions')
    copied={}; verified={}; region_data={}
    for (rx,rz),bychunk in expected.items():
        n=f'region/r.{rx}.{rz}.mca'
        src=pin(source/WORLD/n,marker['regions'][n])
        changed=src; additions=0
        for (cx,cz),rows in bychunk.items():
            key=chunk_key(cx,cz)
            edited,nn=build_chunk(payload(records(src)[key]),cx,cz,rows)
            additions+=nn
            changed=write_region(changed,records(changed),key,edited)
        a,b=records(src),records(changed)
        check(src[4096:8192]==changed[4096:8192] and a.keys()==b.keys() and
              {k for k in a if a[k]!=b[k]}=={chunk_key(*key) for key in bychunk},'unrelated chunk or timestamp changed')
        count,already=region_count(src,rx,rz)
        region_data[n]={'sha256':digest(changed),'chunks':count,'dry_blocks':already+additions}
        verified[n]={'before':digest(src),'after':digest(changed),'newStates':additions,'changedChunks':len(bychunk)}
        copied[n]=changed
    for n,h in marker['regions'].items():
        if n not in copied: pin(source/WORLD/n,h)
    check(sum(r['newStates'] for r in verified.values())==EXPECTED_CHANGES,'unexpected total changed voxel count')
    receipt=dict(schema=SCHEMA,regions=region_data,terrain_chunks=sum(r['chunks'] for r in region_data.values()),
                 dry_blocks=sum(r['dry_blocks'] for r in region_data.values()),qaOnly=True,neverDeploy=True,
                 noWorldMetadataOrPacks=True,unchangedHistoricalRegionCount=39,sourceGeometry=survey['geometry'],
                 exactChanges=verified)
    with ZipFile(out,'x') as z:
        for n,b in sorted({**copied,'geometry-receipt.json':(json.dumps(receipt,sort_keys=True)+'\n').encode(),
                         'README.txt':b'QA ONLY. Three tiny temporary supports against exact Twelve. Not a world. Do not deploy.\n'}.items()):
            z.writestr(ZipInfo(n),b,compress_type=ZIP_DEFLATED,compresslevel=9)
    return receipt|{'qaOverlaySha256':digest(out.read_bytes())}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();print(json.dumps(build(a.source,a.out),indent=2))
