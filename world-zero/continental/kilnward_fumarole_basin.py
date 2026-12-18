"""Separate, terrain-only Kilnward Fumarole Basin for the exact reviewed-six save."""
import argparse,json
from collections import Counter
from math import exp,hypot
from pathlib import Path
from zipfile import ZipFile

from rimefold_basin import HOST,MASK,WORLD,req,digest,pinned,line,write_packets,zip_item
from galespine_lee_spall import records,payload,walk
from offline_anvil import SECTOR,parse_chunk
from gzip import decompress
from sparse_world import parse_masks

REGION='region/r.-3.4.mca'
SOURCE='f7a7277d1d9e0bafce251e6d6ee863c0c1540bb717f388b04410b005cf74c0a0'
N=(-1132,131,2230)
S=(-1129,135,2330)
A=(-1118,129,2234)
B=(-1112,133,2326)
BANDS=((2219,-1116,-1083),(2234,-1120,-1067),(2252,-1115,-1045),
       (2275,-1118,-1025),(2300,-1116,-1027),(2318,-1116,-1047),(2339,-1116,-1080))
LINKS=((N,(-1120,130,2230),A),(S,(-1116,134,2330),B))
LOW=(A,(-1107,125,2247),(-1097,120,2261),(-1082,119,2278),(-1087,123,2299),
     (-1094,127,2315),B)
RIM=(A,(-1097,132,2236),(-1071,136,2250),(-1050,140,2267),(-1041,139,2282),
     (-1052,138,2297),(-1073,137,2311),(-1090,134,2322),B)
# Hand-placed fractured plugs on the inner edge of a single basalt flow; no active fluids or smoke.
PLUGS=((-1095,2255,5),(-1084,2263,8),(-1073,2270,11),(-1071,2277,8),
       (-1068,2285,6),(-1078,2292,4))
VENTS=((-1088,2259),(-1081,2269),(-1075,2282),(-1077,2290))

def read(raw):
    packets=records(raw);cells={}
    for k,pk in packets.items():
        cx,cz=-96+k%32,128+k//32
        for (x,y,z),m in parse_chunk(payload(pk),cx,cz).items():
            cells[cx*16+x,y,cz*16+z]=m.removeprefix('minecraft:')
    return packets,cells

def build(host,mask,out):
    pinned(host.read_bytes(),HOST)
    limits=parse_masks(json.loads(decompress(pinned(mask.read_bytes(),MASK))))['moltres']
    with ZipFile(host) as z:raw=pinned(z.read(WORLD+'/'+REGION),SOURCE)
    packets,old=read(raw);occupied={(x,z) for x,y,z in old}
    paths=[line(v) for v in (*LINKS,LOW,RIM)]
    req(set(paths[2][5:-5]).isdisjoint(paths[3][5:-5]),'hot floor and rim must remain separate')
    route={}
    for path in paths:
        for x,y,z in path:
            req(route.setdefault((x,z),y)==y,f'grade conflict at {(x,z)}')
    route.pop((N[0],N[2]));route.pop((S[0],S[2]))
    core={(x,z) for (z0,l0,r0),(z1,l1,r1) in zip(BANDS,BANDS[1:]) for z in range(z0,z1+1)
          for x in range(round(l0+(l1-l0)*(z-z0)/(z1-z0)),round(r0+(r1-r0)*(z-z0)/(z1-z0))+1)}
    req(not (core|route.keys())&occupied,'occupied prior column in basin or links')
    area=core|{(x+a,z+b) for x,z in route if (x,z) not in core
               for a,b in ((0,0),(0,1),(0,-1),(1,0),(-1,0)) if (x+a,z+b) not in occupied}
    req(all((x//512,z//512)==(-3,4) for x,z in area),"region overflow")
    req(7000<len(area)<12500 and all(limits.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)) for x,z in area),
        'out-of-budget or territorial overflow')
    blend={}
    for (x,z),y in route.items():
        for a in range(-7,8):
            for b in range(-7,8):
                q=x+a,z+b;d=hypot(a,b)
                if d<7 and q in area:blend[q]=min((d,y),blend.get(q,(99,0)))
    delta={};tops={}
    lower={(x,z) for x,y,z in paths[2]}
    for x,z in sorted(area):
        # Sunken sloping cinder run with a bowed ancient lava levee to east.
        channel=-1100+.19*(z-2250)+7*exp(-((z-2280)/17)**2)
        trough=exp(-((x-channel)/17)**2-((z-2276)/38)**2)
        levee=exp(-((x+1054)/17)**2-((z-2281)/43)**2)
        w=exp(-((x+1115)/10)**2-((z-2287)/29)**2)
        height=132-14*trough+12*levee+5*w
        d,y=blend.get((x,z),(99,0));t=max(0,1-d/7)
        top=route.get((x,z),round(height*(1-t)+y*t))-1
        tops[x,z]=top
        face=('tuff' if (x,z) in lower else 'blackstone') if (x,z) in route else (
             'terracotta' if trough>.48 and abs(x-channel)>7 else 'tuff' if trough>.50 else
             'smooth_basalt' if levee>.25 else 'blackstone' if w>.26 else 'basalt')
        for h in range(top-(5 if (x,z) in route else 4),top):delta[x,h,z]='basalt' if h<top-1 else 'blackstone'
        delta[x,top,z]=face
    for x,z,height in PLUGS:
        for a,b,grade in [(0,0,height),(1,0,height-2),(0,1,height-1),(-1,0,height-3),(0,-1,2),(1,1,3)]:
            u,v=x+a,z+b
            req((u,v) in core and blend.get((u,v),(99,0))[0]>2,'plug intrudes on dry tread')
            for i in range(1,grade+1):delta[u,tops[u,v]+i,v]='smooth_basalt' if i==grade else 'basalt'
    for x,z in VENTS:
        for a,b,grade in [(0,0,2),(1,0,1),(0,1,1),(-1,0,1),(0,-1,1)]:
            u,v=x+a,z+b
            req((u,v) in core and blend.get((u,v),(99,0))[0]>2,'fumarole lip intrudes on trail')
            for i in range(1,grade+1):delta[u,tops[u,v]+i,v]='yellow_terracotta' if i==grade else 'blackstone'
    after=old|delta
    for p in paths:
        for x,y,z in p:
            req((x,y-1,z) in after and not any((x,y+i,z) in after for i in range(2)),'incorrect dry support')
        for (x,y,z),(a,h,c) in zip(p,p[1:]):
            req(abs(x-a)+abs(z-c)==1 and abs(y-h)<=1 and
                all((u,min(y,h)+2,v) not in after for u,v in ((x,z),(a,c))),f'unsafe grade {(x,y,z),(a,h,c)}')
    local=lambda m:{p:b for p,b in m.items() if -1170<=p[0]<=-1015 and 2200<=p[2]<=2350}
    prev,new=local(old),local(after)
    for a,b in [((-1144,122,2215),N),((-1142,128,2330),S)]:
        req(walk(prev,a,b)==walk(new,a,b),'signed Kilnward access changed')
    encoded,touched=write_packets(raw,packets,delta)
    new_packets,check=read(encoded)
    same=sum(new_packets[k]==v for k,v in packets.items())
    req(check==after and encoded[SECTOR:2*SECTOR]==raw[SECTOR:2*SECTOR] and len(new_packets)-same==touched,
        'native regional differential invalid')
    report={'schema':'origins/private-kilnward-fumarole-basin/1','host':HOST,'mask':MASK,'sourceRegion':SOURCE,
            'candidateRegion':digest(encoded),'region':REGION,'addedColumns':len(area),'addedBlocks':len(delta),
            'removedOrReplaced':0,'unchangedPackets':same,'writtenChunks':touched,'pathLengths':[len(v)-1 for v in paths],
            'paths':paths,'ties':[N,S],'branchJunctions':[A,B],'materials':dict(Counter(delta.values())),
            'serverStarted':False,'runtimeChanged':False}
    out.mkdir()
    with ZipFile(out/'Kilnward-Fumarole-Private.zip','x') as z:
        zip_item(z,REGION,encoded);zip_item(z,'Kilnward-Fumarole-Proof.json',(json.dumps(report,indent=2)+'\n').encode())
    with ZipFile(out/'Kilnward-Fumarole-Anvil-Audit-Input.zip','x') as z:
        receipt={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(new_packets),
                 'dry_blocks':len(check),'regions':{REGION:{'chunks':len(new_packets),'dry_blocks':len(check),'sha256':digest(encoded)}}}
        zip_item(z,REGION,encoded);zip_item(z,'geometry-receipt.json',json.dumps(receipt).encode())
        zip_item(z,'README.txt',b'Private Kilnward terrain only. No game server or install.\n')
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('host','mask','output'):p.add_argument(k,type=Path)
    a=p.parse_args()
    print(json.dumps({k:v for k,v in build(a.host,a.mask,a.output).items() if k!='paths'},indent=2))
