"""One exact OFF Reedlock wet/dry quart palette, separate from uniform biome candidate."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform')]
from realm_biome_palette_prototype import tag,decode,without_biomes
from macro_native_landmass_build import h,need,records,payload,encode,rebuild,zip_item,raw_states
from offline_anvil import field,compound,tag_list,string,tag_array,padded_words
BASE='b6367b9f13d78794a75a51db434ed217fc5e047668ee7b603481a49c42dc2f70'
R='region/r.2.0.mca';IDX=16+29*32
def build(base,out):
    need(h(base.read_bytes())==BASE,'wrong exact uniform biome-only candidate')
    with ZipFile(base)as old,ZipFile(out,'x')as dst:
        m=json.loads(old.read('geometry-receipt.json'));rows=m['regions']
        for n in sorted(rows):
            orig=old.read(n);need(h(orig)==rows[n]['sha256'],'exact old region hash mismatch')
            if n!=R:zip_item(dst,n,orig);continue
            op=records(orig);p=dict(op);r=raw_states(op[IDX]);source={(x,z)for (x,y,z),v in r.items()if v['Name']=='minecraft:water'}
            q=Counter((x//4,z//4)for x,z in source)
            need(len(source)==68 and len(q)==6 and sum(v['Name']=='minecraft:water' for v in r.values())==109,'old exact native source water coverage differs')
            # Explicit x-fastest, z then y quart order. Every quart column
            # intersecting actual water is swamp; the remaining dry columns
            # return to old plains. No claim about neighbors/biome blends.
            palette=['minecraft:swamp','minecraft:plains']
            ids=[0 if (x,z) in q else 1 for y in range(4)for z in range(4)for x in range(4)]
            need(Counter(ids)=={0:24,1:40},'exact wet/dry quart partition differs')
            mixed=field(10,'biomes',compound([field(9,'palette',tag_list(8,[string(v)for v in palette])),field(12,'data',tag_array(padded_words(ids,1)))]))
            raw=payload(op[IDX]);nsec=len(decode(raw)['sections'])
            need(nsec==2 and raw.count(tag('swamp'))==2,'wrong exact uniform swamp biome tags')
            updated=raw.replace(tag('swamp'),mixed)
            need(updated.replace(mixed,tag('swamp'))==raw and without_biomes(updated)==without_biomes(raw),'nonbiome raw NBT changed')
            p[IDX]=encode(updated);need(raw_states(p[IDX])==r,'native source/geometry states changed')
            native=rebuild(orig,p);need(records(native)==p and native[4096:8192]==orig[4096:8192] and all(p[i]==v for i,v in op.items()if i!=IDX),'unrelated packet changed')
            rows[n]['sha256']=h(native);zip_item(dst,n,native)
        record={'schema':'origins/reedlock-native-mixed-quart-biome-prototype/1','base':BASE,'chunk':[80,29],'region':R,'packetIndex':IDX,'existingSections':2,'nativePalette':palette,'exactWetBlockColumns':len(source),'exactSourceWaterCells':109,
                'actualWetQuartColumns':[[x,z,q[x,z]]for x,z in sorted(q)],'nativeQuartIndicesXThenZThenY':[ids]*2,'actualSwampQuartCells':48,'actualPlainsQuartCells':80,
                'allNonBiomeNbtExact':True,'actualExactRawBlocks':len(r),'nativeHeightmapsAndEntitiesExact':True,'allOtherPacketsByteExact':True,'runtimeActivated':False,'weatherApproved':False,'nativeSpawnApproved':False,'visualApproval':False,'scope':'One biome-only mixed native palette. No wider realm ownership or smoothing approval; actual neighbouring biomes, server effects and client blending require separate review.'}
        m['composition']['reedlockMixedQuartBiomePrototype']=record;zip_item(dst,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF one exact wet/dry native biome quart transition; no spawn/weather approval.\n')
    return {'archive':h(out.read_bytes()),**record}
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('base',type=Path);p.add_argument('out',type=Path);print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
