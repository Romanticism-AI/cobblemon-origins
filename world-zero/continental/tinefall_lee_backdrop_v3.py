"""Tinefall Lee V3: material-only exposure and snow-drift pass; no installation."""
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

V1='4ddfe63d7f16e0bf3cca7bc167deb1ed640ec249777d3753fb7b7078898f9ab5'
V2='f614dfe4b6130f9cce06e9b7172dfc77f3a3118b44d59371c3cf0db1260f8278'
REGION='region/r.-5.-3.mca'
def digest(data):return sha256(data).hexdigest()
def require(cond,msg):
    if not cond:raise ValueError(msg)

def sculpt_v3(before,world):
 old={(x,z) for x,y,z in before};h={}
 for x,y,z in world:
  if (x,z) not in old:h[x,z]=max(y,h.get((x,z),-1000))
 require(len(h)==8705,'Unexpected scope; expected original V2 geometry footprint')
 expansions=set(h);new={}
 card=((1,0),(-1,0),(0,1),(0,-1))
 # Each body has a center, oblique axis, roughness and extent. The
 # exposed east face is split by actual gullies, not a horizontal band.
 talus=((-2140,-1408,17,13, .49),(-2161,-1428,22,12,-.55),(-2165,-1379,18,8,.22),(-2128,-1406,13,8,.8))
 dark=((-2142,-1414,10,7,.28,111),(-2144,-1399,14,10,-.42,117),(-2139,-1380,12,9,.49,120),(-2160,-1424,20,10,-.37,118),(-2184,-1413,16,12,.35,126))
 light=((-2143,-1406,11,5,-.55,114),(-2143,-1391,10,4,.25,120),(-2165,-1407,16,6,-.20,127))
 def oval(x,z,C):
  X,Z,r,s,b=C[:5];u=x-X;v=z-Z
  return (u/r)**2+((v-b*u)/s)**2
 for (x,z),top in h.items():
  good=[h[t] for i,j in card if (t:=(x+i,z+j)) in h]
  slope=sum(abs(top-q) for q in good)/max(1,len(good))
  wet=z+1412-(x+2147)*.24+2.9*math.sin((x+2171)*.19)
  wt=min(oval(x,z,C) for C in talus)
  # Deeply lobed leeward snow tongues interrupted by steep rock.
  drift=min(oval(x,z,C) for C in ((-2168,-1396,25,8,.44),(-2182,-1423,23,10,-.5),(-2154,-1381,17,8,-.48)))
  line=128+3.7*math.sin((z+1400)*.15)+2.4*math.sin((z+1413)*.31)-7*max(0.,1.0-drift)
  for y in range(top,top-5,-1):
   if y<top and not any((x+i,y,z+j) not in world for i,j in card):continue
   P=x,y,z
   if P not in world or P in before:continue
   # Fuse natural physical surface grain to visible cross sections;
   # larger patches survive when viewed from 30 to 100 blocks.
   f=math.sin(x*.171+z*.108+y*.285)+.46*math.cos(x*.315-z*.122+y*.222)
   darkscore=min(oval(x,z,C)+((y-C[5])/(6.0+4.0*(C[2]>15)))**2 for C in dark)
   lightscore=min(oval(x,z,C)+((y-C[5])/4.8)**2 for C in light)
   if y==top and y>=line+max(0.,slope-1.25)*4.8 and (slope<2.15 or drift<.63):m='snow_block'
   elif y==top and top<117 and slope<.80 and abs(wet)<4.8 and 0.15<wt<.92 and f<-.33:m='moss_block'
   elif darkscore<.58+f*.11:m='deepslate' if y<top or slope>1.45 else 'cobbled_deepslate'
   elif darkscore<1.03+f*.12:m='tuff' if abs(wet)<4.5 else 'stone'
   elif lightscore<.32+f*.09 and slope>=1.:m='calcite'
   elif lightscore<.85+f*.13:m='diorite'
   elif (wt<.75+f*.20 and top<129 and slope<1.8) or (abs(wet)<2.6 and top<128):m='tuff'
   elif slope>=1.30 and f>.43:m='stone'
   else:m='andesite'
   m='minecraft:'+m
   if m!=world[P]:new[P]=m
 return new

def build(baseline,parent,out=None,codec=None):
    require(digest(baseline.read_bytes())==V1 and digest(parent.read_bytes())==V2,'Wrong exact V1 or V2')
    opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    with ZipFile(baseline) as original,ZipFile(parent) as z:
        q=load((original,z),(-2220,-1490,-2030,-1304))[1]
        old,w=q[original],q[z]
        colors=sculpt_v3(old,w)
        require(len(colors)==2154 and len({p[::2] for p in colors})==1973,'V3 expected swatch delta drift')
        require(not(colors.keys()&old.keys()) and all(p in w and w[p] not in PASSABLE and v not in PASSABLE for p,v in colors.items()),'V1 voxel or dry clearance altered')
        raw=z.read(REGION);base=records(raw);revised=dict(base);groups={}
        for (x,y,z0),kind in colors.items():
            require((x//512,z0//512)==(-5,-3),'Nonlocal native packet')
            groups.setdefault((x//16)%32+32*((z0//16)%32),{})[(x%16,y,z0%16)]=kind
        package_dry=0
        for i,edit in sorted(groups.items()):
            cx,cz=-5*32+i%32,-3*32+i//32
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
        proof={'parent':V2,'baseline':V1,'recolorCount':len(colors),'columns':1973,'materials':dict(Counter(colors.values())),
               'changedPackets':len(groups),'addedPackets':0,'voxelsAdded':0,'voxelsRemoved':0,
               'exactAllOccupancyAndPassabilityPreserved':True,'visualApproval':False,'runtimeEnabled':False}
        hdr['composition']['tinefallLeeBackdropV3']=proof
        if out:
            with ZipFile(out,'x') as dst:
                for n in sorted(hdr['regions']):
                    data=tile if n==REGION else z.read(n)
                    require(digest(data)==hdr['regions'][n]['sha256'],'Unrelated native region drift')
                    zip_item(dst,n,data)
                zip_item(dst,'geometry-receipt.json',json.dumps(hdr,sort_keys=True).encode()+b'\n')
                zip_item(dst,'README.txt',b'Tinefall V3 exact material-only review. No activation.')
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
    for k in ('baseline','parent'):p.add_argument(k,type=Path)
    p.add_argument('--out',type=Path)
    p.add_argument('--codec',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
