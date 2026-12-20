"""Merge exact room art packet deltas into the current authored dry review, OFF.

A complete previous room proof stays as an independent input. No region
replacement may discard later world additions; merge only edited chunks
whose common-ancestor bytes are identical in the current landscape.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'continental'),str(ROOT/'platform')]
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk
from zapdos_ecological_surface import rebuild_region
from rimefold_basin import zip_item
BASE='dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818'
ANCESTOR='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
ROOMS={
 'moraine':('c48dd19e5a3d596ce9b22bd80216deecc98ea71dbd06ac8e1eae10a3d3373e1c','region/r.-4.-3.mca'),
 'reedglass':('4ea4ca106576be0dbf9ae9738959298e1e6c6f58fc30209f583068065860e065','region/r.2.1.mca'),
 'cinderline':('1e235cd20df7becc0c610cc24b4904e449ce7e5f784317b37177b12efce440a6','region/r.-4.2.mca'),
 'iceglass':('46d60a359c0840353d57c26e8b5d86042eb59ae247931b3a470a80351f3b8200','region/r.-3.-4.mca'),
 'fulgar':('0ffc4c848e8e93cc5adfb6820b502192f356e8aa47c2462b4a6e775236024558','region/r.4.0.mca'),
 'blackglass':('99814268518e53f424ba5233036fdc0445c89c25c75d3f29d9df2ee3f1bbf54b','region/r.-3.3.mca'),
 'thunderhead':('992b9dd4293240e02878f2da1148b1650fb3086d6eeab02832577ace41ad1002','region/r.3.-2.mca'),
 'ashen':('eb7c7ef9946f74050d54ecdc0c4c91843fda706a595daa71dddf0ed29c9e52c9','region/r.0.4.mca'),
 'whiteout':('b787ca91ab11a6fddb438ea71f7307d6879ca7fa832988df5cd0a0fdd6e1a6c0','region/r.-2.-5.mca'),
}
def sha(r):return sha256(r).hexdigest()
def need(ok,why):
    if not ok:raise ValueError(why)
def verify(p,pin):need(sha(p.read_bytes())==pin,'Unexpected exact review '+p.name)

def merge(name,ancestor,base,local,expected):
    rx,rz=map(int,name.removesuffix('.mca').split('.')[1:])
    prev,current,variant=map(records,(ancestor,base,local))
    need(prev.keys()==variant.keys() and prev.keys()<=current.keys(),'Unexpected chunk deletion/addition in room study')
    changed={i for i,p in variant.items() if p!=prev[i]}
    need(changed and all(prev[i]==current[i] for i in changed),'Room/base packet conflict')
    need(ancestor[4096:8192]==local[4096:8192],'Variant timestamp changes forbidden')
    delta=0;replaced=0;stats={}
    for i in changed:
        cx,cz=rx*32+i%32,rz*32+i//32
        def vox(packet):return parse_chunk(payload(packet),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})
        before,after=vox(prev[i]),vox(variant[i])
        need(before.keys()<=after.keys(),'Room removed old voxel')
        changed_material=sum(after[p]!=v for p,v in before.items())
        replaced+=changed_material;delta+=len(after)-len(before)
        stats[str(i)]={'additions':len(after)-len(before),'refacedExisting':changed_material}
    need((delta,replaced)==expected,'Exact room voxel/refacing delta differs')
    result=rebuild_region(base,{**current,**{i:variant[i] for i in changed}})
    final=records(result)
    need(final.keys()==current.keys() and all(final[i]==current[i] for i in current if i not in changed),'Non-room packet was altered')
    return result,{'changedPackets':len(changed),'preservedBasePackets':len(current)-len(changed),'addedDryVoxels':delta,'refacedExistingVoxels':replaced,
                   'newRegion':sha(result),'roomPackets':stats}

DELTA={'moraine':(10,51),'reedglass':(18,0),'cinderline':(31,70),'iceglass':(30,0),
       'fulgar':(29,0),'blackglass':(45,0),'thunderhead':(698,0),'ashen':(123,0),'whiteout':(90,0)}

ESCARPMENT='c9ef42b30b84725d6564d49d986de35dfb1f163b730fc8f91204e0a107a40eaf'
ESCARPMENT_REGION='region/r.-3.-5.mca'
ESCARPMENT_BASE_REGION='f689b6e63bebf9e77d8e73bcf5ed79af3227ddf3e169b5bcf298c17ba08160cc'

def compose(base,ancestor,rooms,escarpment,out):
    verify(base,BASE);verify(ancestor,ANCESTOR);verify(escarpment,ESCARPMENT)
    need(set(rooms)==set(ROOMS),'Exact room study set required')
    with ZipFile(base) as b,ZipFile(ancestor) as old:
        meta=json.loads(b.read('geometry-receipt.json'));regions=meta['regions'];changed={};stats={}
        for key,(pin,name) in ROOMS.items():
            verify(rooms[key],pin)
            with ZipFile(rooms[key]) as z:
                need([n for n in z.namelist() if n.startswith('region/')]==[name],'Wrong local region')
                data=z.read(name)
            need(name not in changed,'Overlapping selected room regions')
            new,ob=merge(name,old.read(name),b.read(name),data,DELTA[key])
            regions[name]['sha256']=sha(new)
            regions[name]['dry_blocks']+=ob['addedDryVoxels']
            changed[name]=new;stats[key]={'archive':pin,'region':name,**ob}
        name=ESCARPMENT_REGION
        need(name not in changed and sha(b.read(name))==ESCARPMENT_BASE_REGION,'Escarpment ancestor conflict')
        with ZipFile(escarpment) as z:
            new=z.read(name);m=json.loads(z.read('geometry-receipt.json'))['regions'][name]
        need(sha(new)==m['sha256'] and m['chunks']==regions[name]['chunks'] and m['dry_blocks']-regions[name]['dry_blocks']==87043,'Wrong escarpment output')
        need(records(b.read(name)).keys()==records(new).keys(),'Escarpment chunk inventory changed')
        changed[name]=new;regions[name]=m
        eco={'archive':ESCARPMENT,'region':name,'addedDryVoxels':87043,'existingClimateCoverPreserved':True}
        meta['dry_blocks']=sum(v['dry_blocks'] for v in regions.values())
        meta['composition']={'parent':BASE,'roomReviews':stats,'whiteoutEscarpment':eco,'visualApproval':False,'runtimeVerified':False,'bossActivation':False}
        with ZipFile(out,'x') as z:
            for n in sorted(regions):zip_item(z,n,changed[n] if n in changed else b.read(n))
            zip_item(z,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'OFF dry authored dungeon identity review, not a playable save or install.\n')
    return {'archive':sha(out.read_bytes()),'regions':len(regions),'unchangedRegions':len(regions)-len(changed),'rooms':stats,'whiteoutEscarpment':eco,
            'dryBlocks':meta['dry_blocks'],'chunks':meta['terrain_chunks'],'nativeClient':False,'visualApproval':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','ancestor','out',*ROOMS,'escarpment'):p.add_argument(k,type=Path)
    a=p.parse_args()
    print(json.dumps(compose(a.base,a.ancestor,{k:getattr(a,k) for k in ROOMS},a.escarpment,a.out),indent=2,sort_keys=True))
