"""Exact read-only 5x5x4 physical Anvil scene samples; no writes, world or authority."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import sys,json
from argparse import ArgumentParser
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'platform'),str(ROOT/'continental')]
from offline_anvil import NBT,decode_words,VERSION
from galespine_lee_spall import records,payload
ARCHIVE='9d39fbb442129ec0829861d006e0329a11ac340e0e317cf54637848ee925569a'
ANCHORS={'stormfern':((943,71,570),(944,71,570),'minecraft:fern','minecraft:dirt','minecraft:tuff'),
         'lockbank':((1397,66,318),(1398,67,318),'minecraft:clay','minecraft:andesite','minecraft:andesite'),
         'sootcap':((-1015,87,631),(-1014,87,631),'minecraft:brown_mushroom','minecraft:podzol','minecraft:basalt')}
def need(ok,msg):
 if not ok:raise ValueError(msg)
def sample(archive):
 need(sha256(archive.read_bytes()).hexdigest()==ARCHIVE,'exact physical archive')
 out={}
 with ZipFile(archive) as z:
  for key,(h,f,host,bed,floor) in ANCHORS.items():
   all={};regions={};packets={}
   for cx in range((h[0]-2)//16,(h[0]+2)//16+1):
    for cz in range((h[2]-2)//16,(h[2]+2)//16+1):
     region=f'region/r.{cx//32}.{cz//32}.mca'
     if region not in regions:
      raw=z.read(region);regions[region]=(sha256(raw).hexdigest(),records(raw))
     p=regions[region][1].get(cx%32+32*(cz%32));need(p is not None,'exact scene chunk absent')
     n=payload(p);packets[str((cx,cz))]=sha256(n).hexdigest();stream=NBT(n);c=stream.root()
     need(not stream.s.read(1) and (c['DataVersion'],c['xPos'],c['zPos'],c['yPos'],c['Status'])==(VERSION,cx,cz,-4,'minecraft:full'),'identity/version')
     for sec in c['sections']:
      sy=sec['Y'];v=sec['block_states'];pal=[i['Name'] for i in v['palette']]
      vals=(0,)*4096 if len(pal)==1 else decode_words(v['data'],max(4,(len(pal)-1).bit_length()),4096)
      for i,e in enumerate(vals):
       need(0<=e<len(pal),'palette index')
       pos=(cx*16+(i&15),16*sy+(i>>8),cz*16+((i>>4)&15))
       if abs(pos[0]-h[0])<=2 and abs(pos[2]-h[2])<=2 and -2<=pos[1]-h[1]<=1:all[pos]=pal[e]
   at=lambda p:all.get(p,'minecraft:air')
   need(at(h)==host and at((h[0],h[1]-1,h[2]))==bed and at((f[0],f[1]-1,f[2]))==floor and at(f)=='minecraft:air','exact host/support/stance')
   need(at((h[0],h[1]+1,h[2]))=='minecraft:air','head above host')
   cells=[[x-h[0],y-h[1],t-h[2],v] for (x,y,t),v in sorted(all.items()) if v!='minecraft:air']
   out[key]={'host':h,'stand':f,'hostBlock':host,'bedBlock':bed,'standSupport':floor,'regionSHA256':{k:v[0] for k,v in regions.items()},'chunkNBTsha256':packets,'relativeCells':cells}
 return {'schema':'origins/native-resource-context-snapshot/1','sourceArchiveSHA256':ARCHIVE,'scope':'5x5x4 read-only local native voxel witnesses, no terrain changed','items':out}
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('out',type=Path);a=p.parse_args();a.out.write_text(json.dumps(sample(a.archive),indent=2)+'\n')
