"""Late Zapdos Rainwake Scarp: private additive ridge and dry rain-shadow swale."""
import argparse,json
from collections import Counter,deque
from gzip import decompress
from math import exp,hypot
from pathlib import Path
from zipfile import ZipFile
from rimefold_basin import MASK,digest,line,pinned,req,write_packets,zip_item
from galespine_lee_spall import records,payload,walk,first_hit
from offline_anvil import parse_chunk,SECTOR
from sparse_world import parse_masks

HOST='dcc93f931673ec3a8b7ffc962b7d5f084faa3ffcd5d0b6fdd1073594037496f7'
SOURCE='d70e7bf66621eed1e12b3a590981d69a451d2b9f4fecec4bc01060fb7786acfc'
MACRO='7c3f2befb3569fddc53597c3b1e26d74371830e2431db9aadeb3981d986ae3b4'
REGION='region/r.4.-1.mca'
KEPT={
 'region/r.1.0.mca':'6f06b0b85a416151e74441c602765621a6782168db459ad493959773c0efc9a9',
 'region/r.1.1.mca':'88926378a3c7efa7448bd5259a9c7be16bdf2f35ffe3535388d0c71f3673cab6',
 'region/r.4.-2.mca':
 '7b8c0e5a19a17929f087ffee0e38fb4bf10ac44a06a2ddd0fcb4367d0b3963f9'}
N=(2430,120,-310); S=(2447,118,-215)
OLD_N=(2446,124,-310);OLD_S=(2468,122,-215)
A=(2405,120,-307);B=(2419,119,-219)
LINKS=((N,A),(S,(2440,118,-215),(2430,119,-217),B))
LOW=(A,(2396,118,-291),(2389,115,-278),(2396,116,-265),(2393,116,-251),
       (2398,118,-230),(2410,118,-224),B)
RIM=(A,(2384,125,-310),(2363,134,-304),(2346,140,-290),(2336,142,-271),
     (2335,141,-254),(2350,138,-237),(2376,132,-221),(2397,124,-212),B)
BANDS=((-322,2364,2411),(-316,2353,2429),(-312,2348,2433),(-306,2341,2436),(-302,2336,2426),(-290,2327,2419),
       (-273,2321,2419),(-259,2325,2422),(-244,2328,2423),(-229,2341,2430),
       (-221,2347,2447),(-215,2358,2448),(-209,2375,2449),(-204,2391,2412))
# Short irregular aprons on the low east side: broaden the old-contact
# prose in plan without falsely joining the old trail in the center.
LEE_APRONS=((-296,2423),(-287,2436),(-276,2436),(-265,2443),
            (-255,2444),(-245,2441),(-234,2435),(-227,2431))
ADJ=((1,0),(-1,0),(0,1),(0,-1))
GAUGE=(2340,-264)
HIGH_FEET=(2336,142,-271)
GAUGE_MARK=(2340,145,-264)
LOW_FEET=(2396,116,-265)
LOW_MARK=(2394,115,-265)

def read(raw):
    packets=records(raw)
    blocks={}
    for i,p in packets.items():
        cx,cz=128+i%32,-32+i//32
        for (x,y,z),m in parse_chunk(payload(p),cx,cz,extra_dry={'moss_block'}).items():
            blocks[cx*16+x,y,cz*16+z]=m.removeprefix('minecraft:')
    return packets,blocks

def dome(x,z):
    # Dry low contour gathers drained soil on the east side of the ridge.
    crown=2347-13*exp(-((z+263)/28)**2)+8*exp(-((z+302)/18)**2)
    basin=2393+9*exp(-((z+235)/23)**2)-4*exp(-((z+282)/19)**2)
    cap=22*exp(-((x-crown)/27)**2-((z+267)/42)**2)
    shade=10*exp(-((x-basin)/18)**2-((z+266)/34)**2)
    wash=3*exp(-((x-basin-10)/26)**2-((z+284)/18)**2)
    body=123+cap-shade+wash+(z+260)*.016
    if shade>5.9 and x>=basin-12:kind='moss_block'
    elif shade>3.4:kind='tuff'
    elif cap>18 or abs(x-crown)<6 and cap>10:kind='basalt'
    elif cap>9 and x<crown-5:kind='blackstone'
    elif cap>5:kind='andesite'
    else:kind='tuff'
    return body,kind

def build(host,mask,macro,dest):
    pinned(host.read_bytes(),HOST)
    masks=parse_masks(json.loads(decompress(pinned(mask.read_bytes(),MASK))))['zapdos']
    route=json.loads(pinned(macro.read_bytes(),MACRO))['route']
    req(all(list(p) in route for p in (OLD_N,OLD_S)),'old macro registration mismatch')
    with ZipFile(host) as z:
        raw=pinned(z.read(REGION),SOURCE)
        older={n:digest(z.read(n)) for n in KEPT}
    req(all(older[k]==v for k,v in KEPT.items() if v is not None),'wrong preserved neighbor')
    packets,old=read(raw)
    oldtop={}
    for x,y,z in old:oldtop[x,z]=max(y,oldtop.get((x,z),-64))
    routes=[line(p) for p in (*LINKS,LOW,RIM)]
    tread={}
    for r in routes:
        for x,y,z in r:req(tread.setdefault((x,z),y)==y,'intersecting grades')
    for p in (N,S):tread.pop(p[::2])
    low,high=[{q[::2] for q in r[5:-5]} for r in routes[2:]]
    req(not low&high,'shared trail middle')
    area={(x,z) for (a,l,r),(b,k,f) in zip(BANDS,BANDS[1:]) for z in range(a,b+1)
          for x in range(round(l+(k-l)*(z-a)/(b-a)),round(r+(f-r)*(z-a)/(b-a))+1)}
    gutter={}
    for (a,e0),(z1,e1) in zip(LEE_APRONS,LEE_APRONS[1:]):
        for z in range(a,z1+1):
            old_edge=min((x for x,j in oldtop if j==z),default=2560)
            edge=max(x for x,j in area if j==z)
            far=min(old_edge-5,round(e0+(e1-e0)*(z-a)/(z1-a)))
            for x in range(edge+1,far+1):gutter[x,z]=x-edge
    area|=gutter.keys()
    near=lambda q:min(hypot(q[0]-t[0],q[1]-t[2]) for t in (N,S))<15
    contacts=lambda q:any((q[0]+a,q[1]+b) in oldtop for a,b in ADJ)
    req(not (tread.keys()&oldtop.keys()),'new trail overlaps old column')
    field={p for p in area|tread.keys() if p not in oldtop and (not contacts(p) or near(p))}
    req(tread.keys()<=field and 7000<=len(field)<=12000,f'bad available footprint {len(field)}')
    req(all((x//512,z//512)==(4,-1) and masks.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16))
            for x,z in field),'territory overflow')
    grade={}
    for (x,z),h in tread.items():
        for a in range(-9,10):
            for b in range(-9,10):
                p=x+a,z+b;d=hypot(a,b)
                if p in field and d<=9:grade[p]=min(grade.get(p,(99,0)),(d,h))
    top={};blocks={}
    for x,z in sorted(field):
        surface,mat=dome(x,z)
        d,h=grade.get((x,z),(99,0));w=max(0,1-d/9)
        height=round(surface*(1-w)+h*w)-1
        if (x,z) in gutter:
            cut=gutter[x,z]
            height-=min(9,round(cut*.38))
            mat='moss_block' if (x,z) in gutter and 4<cut<9 and -282<=z<=-248 else 'tuff'
        if near((x,z)) and (x,z) not in tread:
            sample=sorted((hypot(a,b),oldtop[x+a,z+b]) for a in range(-4,5) for b in range(-4,5)
                          if (x+a,z+b) in oldtop and hypot(a,b)<=4)[:4]
            if sample:
                native=sum(j/(k+.3) for k,j in sample)/sum(1/(k+.3) for k,j in sample)
                w=(5-sample[0][0])/5
                height=round(height*(1-w)+native*w)
        if (x,z) in tread:
            mat='andesite' if (x,z) in high else 'polished_tuff'
            height=tread[x,z]-1
        top[x,z]=height
        for y in range(height-6,height):
            blocks[x,y,z]='basalt' if y<height-2 else 'tuff'
        blocks[x,height,z]=mat
    # The weather notch is a five-block exposed copper-and-calcite gauge
    # on a split windbreak. Aligned three transverse solid piers have very
    # different silhouettes and no roofed room or gate. The north cheek
    # sits in the basalt ridge and the south flange points into the trough.
    work={}
    def set_(x,y,z,m):
        req((x,z) in field and (x,z) not in tread,'gauge collides with signed trail')
        work[x,y,z]=m
    for x,z,h in ((2339,-264,144),(2340,-264,145),(2341,-264,145),
                   (2342,-263,143),(2342,-262,142),(2339,-263,142),
                   (2338,-262,142),(2338,-261,141),(2340,-261,142),(2343,-265,145),(2344,-266,144)):
        t=top[x,z]
        for y in range(t+1,h+1):set_(x,y,z,'blackstone' if y==h else 'basalt')
    for x,y,z,m in ((2340,145,-264,'copper_block'),(2340,144,-264,'copper_block'),
         (2340,146,-264,'polished_andesite'),(2341,144,-264,'calcite'),
         (2339,144,-263,'polished_andesite'),(2339,143,-263,'basalt'),
         (2341,146,-264,'basalt'),(2339,144,-262,'blackstone'),
         (2339,143,-262,'basalt'),
         (2341,147,-264,'blackstone'),(2342,147,-264,'polished_andesite'),
         (2343,147,-264,'blackstone'),(2343,146,-264,'blackstone'),
         (2343,146,-265,'blackstone')):
        set_(x,y,z,m)
    # A marked dry seep shoulder has real moss not proxy water or reeds.
    x,y,z=LOW_MARK
    req((x,z) not in tread and top[x,z]<=y<=top[x,z]+2,'no signed sheltered moss rock')
    for h in range(top[x,z],y+1):set_(x,h,z,'moss_block' if h==y else 'tuff')
    # Each little fragment must physically touch existing new land or another
    # grounded member. Copper is architectural, not a harvestable node.
    dirs=((*[(i,0,j) for i,j in ADJ],(0,-1,0),(0,1,0)))
    neighbors=lambda p:((p[0]+x,p[1]+y,p[2]+z) for x,y,z in dirs)
    grounded={p for p in work if any(k in blocks and k not in work for k in neighbors(p))}
    queue=deque(grounded)
    while queue:
        for n in neighbors(queue.popleft()):
            if n in work and n not in grounded:grounded.add(n);queue.append(n)
    req(len(grounded)==len(work),'floating weatherwork')
    blocks.update(work)
    b=old|blocks
    req(not {p[::2] for p in blocks}&oldtop.keys(),'old occupied column changed')
    near_cols={p for p in field if contacts(p)}
    req(sum(hypot(q[0]-N[0],q[1]-N[2])<15 for q in near_cols)>=8 and
        sum(hypot(q[0]-S[0],q[1]-S[2])<15 for q in near_cols)>=8,f'ties appear detachable {sorted(near_cols)}')
    for r in routes:
        for seq in (r,r[::-1]):
            req(all((x,y-1,z) in b and all((x,y+i,z) not in b for i in range(3)) for x,y,z in seq),'unsafe signed supports')
            req(all(abs(x-a)+abs(z-c)==1 and abs(y-v)<=1 and (x,min(y,v)+2,z) not in b
                and (a,min(y,v)+2,c) not in b for (x,y,z),(a,v,c) in zip(seq,seq[1:])),'unsafe signed step')
    known=[len(walk(old,a,c))-1 for a,c in ((N,OLD_N),(S,OLD_S),(OLD_N,OLD_S))]
    req(known[:2]==[16,21],'canonical shelf ties changed')
    req(len(walk(b,OLD_N,OLD_S))-1==known[2],'new ridge bypasses original progression')
    req(len(walk(b,N,S))==len(walk(b,S,N)),'no reciprocal new ties')
    report_views={}
    for key,foot,t,c,trail in (('rim gauge',HIGH_FEET,GAUGE_MARK,'copper_block',routes[3]),
                         ('sheltered swale',LOW_FEET,LOW_MARK,'moss_block',routes[2])):
        req(foot in trail,f'incorrect eye posture {key}')
        eye=tuple(a+d for a,d in zip(foot,(.5,1.62,.5)))
        hit=first_hit(b,eye,tuple(q+.5 for q in t))
        req(b.get(t)==c and hit==t,f'{key} first hit {hit} instead of {t}')
        report_views[key]={'feet':foot,'eye':eye,'target':t,'firstVisibleBlock':hit,'material':c}
    reach={A[::2]};q=deque(reach)
    actual_top={}
    for x,y,z in blocks:actual_top[x,z]=max(y,actual_top.get((x,z),-64))
    while q:
        x,z=q.popleft()
        for a,d in ADJ:
            pos=x+a,z+d
            if pos not in actual_top or pos in reach or abs(actual_top[pos]-actual_top[x,z])>1:continue
            reach.add(pos);q.append(pos)
    req(len(reach)>=.97*len(field) and low|high<=reach,'broken contour')
    unpacked,changed=write_packets(raw,packets,blocks)
    encoded,decoded=read(unpacked)
    same=sum(encoded[k]==v for k,v in packets.items())
    req(decoded==b and len(encoded)-same==changed and raw[SECTOR:2*SECTOR]==unpacked[SECTOR:2*SECTOR],
        'Anvil data or unchanged packet disagreement')
    proof={'schema':'origins/private-rainwake-scarp/1','realm':'Zapdos','name':'Rainwake Scarp','poi':'Rainwake Gauge',
         'sourceArchive':HOST,'sourceRegion':SOURCE,'region':REGION,'candidateRegion':digest(unpacked),
         'signedMacroProof':MACRO,'columnsAdded':len(field),'connectedSurface':len(reach),'eastTalusColumns':len(gutter),
         'groundedWeatherworkVoxels':len(grounded),'newBlocks':len(blocks),'oldColumnsChanged':0,'unchangedNativePackets':same,
         'untouchedNeighborRegions':older,'addedMaterials':dict(Counter(blocks.values())),
         'oldContacts':[N,S],'oldMainRoadStances':[OLD_N,OLD_S],'oldRoadSteps':known,
         'newOldFrontage':sorted(near_cols),'edges':[len(r)-1 for r in routes],'trails':routes,'eyeWitnesses':report_views,
         'fluidsAdded':False,'runtimeEdited':False,'nativeGameVerified':False}
    receipt={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(encoded),'dry_blocks':len(decoded),
         'regions':{REGION:{'chunks':len(encoded),'dry_blocks':len(decoded),'sha256':digest(unpacked)}}}
    dest.mkdir()
    with ZipFile(dest/'Rainwake-Scarp-Private.zip','x') as z:
        zip_item(z,REGION,unpacked);zip_item(z,'Rainwake-Scarp-Proof.json',json.dumps(proof,indent=2).encode()+b'\n')
    with ZipFile(dest/'Rainwake-Scarp-Anvil-Audit.zip','x') as z:
        zip_item(z,REGION,unpacked);zip_item(z,'geometry-receipt.json',json.dumps(receipt).encode())
        zip_item(z,'README.txt',b'Private optional dry terrain. No starter world runtime or equipment integration.')
    print(json.dumps({k:v for k,v in proof.items() if k not in ('trails','newOldFrontage')},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('host','mask','macro','output'):p.add_argument(name,type=Path)
    a=p.parse_args();build(a.host,a.mask,a.macro,a.output)
