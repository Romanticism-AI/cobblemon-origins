"""Rimeveil regional native glacial surface trial; no installation."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from collections import Counter
import math,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'qa'),str(ROOT/'platform')]
from windfold_tread_review import load
from zapdos_ecological_surface import encode,rebuild_region,zip_item
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk,chunk_nbt
from compact_realm_access_routes import PASSABLE

ANCESTOR='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
REFERENCE='d91bfa61150d6d390eda8f228207c7bc9e2f52163c6bc4ae28cb57081019e8af'
V2='38ef4ff184fe9165367cae359613b63431d670e1a036bef94deb5459318a0712'
REGION='region/r.-2.-5.mca'
def digest(data):return sha256(data).hexdigest()
def require(cond,msg):
    if not cond:raise ValueError(msg)

def eco(older,reference,current):
 known={p[::2] for p in older}; H={}
 for x,y,z in reference:
  H[x,z]=max(y,H.get((x,z),-255))
 D4=((-1,0),(1,0),(0,-1),(0,1))
 D8=D4+((-1,-1),(-1,1),(1,-1),(1,1))
 # Base slope and water sourcing on the actual native terrain. Very
 # gentle lateral tie slope only resolves multi-cell equal-height snow.
 potential={p:y-(p[1]+2450)*.015-(p[0]+965)*.006 for p,y in H.items()}
 flow={p:1 for p in H}
 for p,v in sorted(potential.items(),key=lambda it:(-it[1],it[0])):
  x,z=p
  bank=[]
  for i,j in D8:
   n=x+i,z+j;fall=v-potential.get(n,1e6)
   if fall>.0001:bank.append((fall/math.hypot(i,j),n))
  if bank:flow[max(bank)[1]]+=flow[p]
 choices={}; witness={}
 for (x,z),y in H.items():
  P=x,y,z
  if (x,z) in known or reference[P]!='minecraft:snow_block' or current.get(P)!=reference[P]:continue
  if not(-1023<=x<=-905 and -2494<=z<=-2415):continue
  # Remove material only where a continuous weathered valley fan reaches.
  # Fade out rather than using the square sample-box edge.
  run=z+2463+.47*(x+986)-3.3*math.sin((x+1010)*.117)
  a=(x+977)/58.; b=(z+2450-.14*(x+977))/46.
  edge=a*a+b*b
  if edge>1.15:continue
  local=[H[x+i,z+j] for i,j in D4 if (x+i,z+j) in H]
  avg=sum(abs(v-y) for v in local)/max(1,len(local))
  prof=(H.get((x+4,z),y)+H.get((x-4,z),y)+H.get((x,z+4),y)+H.get((x,z-4),y))/4
  lee=max((H.get((x+i,z+j),y)-y for i,j in ((-3,-1),(-5,-2),(-7,-3),(-9,-4))),default=0)
  f=max(flow.get((x+i,z+j),0) for i,j in D8+((0,0),))
  # Two long narrow physical melt lines; erosion widened at bottom of
  # true outwash slope, intersecting the terrain's measured accumulated valleys.
  g=((x+1009)-.28*(z+2468)+2.0*math.sin((z+2475)*.155))
  seep=abs(g)<4.0 or abs(run)<5.0
  pale = y-(145+.095*(x+985)+.21*(z+2451))
  snowline=153+2.6*math.sin((x+972)*.105)+1.9*math.cos((z+2454)*.144)
  cover= y>snowline-1.6*lee and (avg<.74 or lee>=3) and not(seep and f>=15)
  cover|=edge>.82 and not(seep and f>=17)
  cover|= abs(run-7.5)<3.2 and lee>=2 and y>143 and avg<.62
  if cover:continue
  if y<=139 and seep and f>=18 and lee>=2 and avg<.57:m='moss_block'
  elif (abs(run)<8.3 or abs(g)<6.4) and (f>=7 or prof>y+.45):m='tuff'
  elif -.74<pale<.37 and avg>=.39 and not seep:m='calcite'
  elif -.74<=pale<2.55 and avg>=.25 and y>=142 and not seep:m='diorite'
  elif (avg>=.56 and f<10) or (abs(run)<8.9 and f>=15) or (y>=147 and pale>2.55 and not seep):m='stone'
  else:m='andesite'
  choices[P]='minecraft:'+m
  witness[P]=(round(avg,3),lee,f,round(edge,3))
 return choices,witness

def build(ancestor,reference,parent,out=None,codec=None):
    require(digest(ancestor.read_bytes())==ANCESTOR and digest(reference.read_bytes())==REFERENCE and digest(parent.read_bytes())==V2,'Wrong original, raw substrate or Rimeveil V2 archive')
    opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    with ZipFile(ancestor) as original,ZipFile(reference) as rawref,ZipFile(parent) as z:
        q=load((original,rawref,z),(-1024,-2520,-873,-2400))[1]
        old,w=q[original],q[z]
        colors,_=eco(old,q[rawref],w)
        require(len(colors)==2087 and len({p[::2] for p in colors})==2087,'Regional top selection drift')
        require(not(colors.keys()&old.keys()) and all(p in w and w[p] not in PASSABLE and v not in PASSABLE for p,v in colors.items()),'V1 voxel or dry clearance altered')
        raw=z.read(REGION);base=records(raw);revised=dict(base);groups={}
        for (x,y,z0),kind in colors.items():
            require((x//512,z0//512)==(-2,-5),'Nonlocal native packet')
            groups.setdefault((x//16)%32+32*((z0//16)%32),{})[(x%16,y,z0%16)]=kind
        package_dry=0
        for i,edit in sorted(groups.items()):
            cx,cz=-2*32+i%32,-5*32+i//32
            blocks=parse_chunk(payload(base[i]),cx,cz,**opts)
            require(edit.keys()<=blocks.keys(),'Color pass affects air')
            expected=blocks|edit
            require(expected.keys()==blocks.keys(),'Solid geometry changed')
            require(all((blocks[p] in PASSABLE)==(k in PASSABLE) for p,k in expected.items()),'Dry graph changed')
            nbt=chunk_nbt(cx,cz,expected,persistent_spruce=True,wetland_plants=True)
            require(parse_chunk(nbt,cx,cz,**opts)==expected,'Native packet readback mismatch')
            revised[i]=encode(nbt);package_dry+=len(expected)
        tile=rebuild_region(raw,revised)
        require(records(tile)==revised,'Assembled native region drift')
        hdr=json.loads(z.read('geometry-receipt.json'))
        require(hdr['regions'][REGION]['sha256']==digest(raw),'V2 receipt region mismatch')
        hdr['regions'][REGION]['sha256']=digest(tile)
        proof={'parent':V2,'preservationAncestor':ANCESTOR,'materialSourceReference':REFERENCE,'recolorCount':len(colors),'columns':2087,'materials':dict(Counter(colors.values())),
               'changedPackets':len(groups),'addedPackets':0,'voxelsAdded':0,'voxelsRemoved':0,
               'exactAllOccupancyAndPassabilityPreserved':True,'visualApproval':False,'runtimeEnabled':False}
        hdr['composition']['rimeveilRegionalMoraineV3']=proof
        if out:
            with ZipFile(out,'x') as dst:
                for n in sorted(hdr['regions']):
                    data=tile if n==REGION else z.read(n)
                    require(digest(data)==hdr['regions'][n]['sha256'],'Unrelated native region drift')
                    zip_item(dst,n,data)
                zip_item(dst,'geometry-receipt.json',json.dumps(hdr,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Rimeveil V3 exact glacial surface review. No activation.')
        if codec:
            with ZipFile(codec,'x') as dst:
                region=rebuild_region(raw,{i:revised[i] for i in groups})
                zip_item(dst,REGION,region)
                row={'sha256':digest(region),'chunks':len(groups),'dry_blocks':package_dry}
                meta={'schema':'origins.world-zero.offline-anvil-receipt.v1','regions':{REGION:row},
                      'terrain_chunks':len(groups),'dry_blocks':package_dry}
                zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Native changed-packets codec proof only. Never mount.')
    return {**proof,'nativeRegionSHA256':digest(tile),'archive':digest(out.read_bytes()) if out else None,'codec':digest(codec.read_bytes()) if codec else None}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('ancestor','reference','parent'):p.add_argument(k,type=Path)
    p.add_argument('--out',type=Path)
    p.add_argument('--codec',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
