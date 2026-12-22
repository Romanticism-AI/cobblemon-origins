"""Actual broad low-level corridors on exact V5, no old voxel rewrite.
Separate candidate, no Stage33 transfer or runtime.
"""
from argparse import ArgumentParser
from collections import defaultdict,deque
from pathlib import Path
from zipfile import ZipFile
from gzip import decompress
import json,sys
HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(HERE.parent/p) for p in ('','qa','platform','wildlife/renewable_population','moltres','zapdos','articuno')]+[str(HERE)]
import mid_corridor_landform_infill as mid
from mid_corridor_landform_infill import MASK,h,need,D4,D8,region,opts,read_tops,records,payload,parse_chunk,chunk_nbt,encode,rebuild,zip_item,raw_states
from sparse_world import parse_masks
BASE='41850ef902fabff4d4a7724025c59e44319995e19a267d72e594305cb2cee55a'
SITES={'articuno': {'name': 'Frostpine Traverse',
              'bounds': (-1720, -1240, -880, -480),
              'reverse': False,
              'profile': ((-850, -1650, -1610, 112),
                          (-810, -1695, -1460, 106),
                          (-775, -1670, -1355, 106),
                          (-730, -1660, -1320, 101),
                          (-690, -1635, -1300, 97),
                          (-650, -1620, -1290, 89),
                          (-610, -1600, -1277, 79),
                          (-575, -1580, -1272, 82),
                          (-540, -1490, -1270, 82),
                          (-500, -1370, -1280, 86)),
              'eye': (-1525, 80, -603),
              'oldAnchor': (-1176, 116, -502),
              'direction': (0, -1),
              'places': (('Firwind Meadow', -1490, -685), ('Snowmelt Crossing', -1390, -710), ('Frostpine Upland', -1575, -770)),
              'trees': ((-1530, -683),
                        (-1492, -730),
                        (-1470, -712),
                        (-1450, -666),
                        (-1410, -700),
                        (-1410, -755),
                        (-1532, -777),
                        (-1560, -808),
                        (-1596, -740),
                        (-1477, -795),
                        (-1375, -665),
                        (-1435, -625)),
              'gate': ((-1535, 82, -604),
                       (-1534, 82, -604),
                       (-1533, 81, -604),
                       (-1532, 81, -604),
                       (-1531, 81, -604),
                       (-1530, 81, -604),
                       (-1529, 81, -603),
                       (-1528, 80, -603),
                       (-1527, 80, -603),
                       (-1526, 80, -603),
                       (-1525, 80, -603),
                       (-1524, 80, -602),
                       (-1523, 80, -602),
                       (-1522, 80, -602),
                       (-1521, 80, -601),
                       (-1520, 80, -601),
                       (-1519, 80, -601),
                       (-1518, 80, -600),
                       (-1517, 80, -599),
                       (-1516, 80, -599),
                       (-1515, 80, -599))},
 'zapdos': {'name': 'Reedwater Low March',
            'bounds': (1060, 1580, 310, 670),
            'reverse': False,
            'profile': ((330, 1210, 1260, 68),
                        (360, 1180, 1420, 65),
                        (400, 1160, 1505, 65),
                        (450, 1140, 1530, 63),
                        (500, 1120, 1500, 62),
                        (550, 1090, 1460, 62),
                        (600, 1080, 1350, 64),
                        (650, 1070, 1180, 67)),
            'eye': (1156, 62, 535),
            'oldAnchor': (672, 79, 290),
            'direction': (1, 0),
            'places': (('Rainreed Verge', 1240, 560), ('Sedgewater Hollow', 1345, 470), ('Low March Grove', 1440, 420)),
            'trees': ((1244, 560),
                      (1280, 550),
                      (1285, 510),
                      (1315, 470),
                      (1360, 495),
                      (1395, 445),
                      (1440, 440),
                      (1420, 415),
                      (1325, 400),
                      (1257, 435),
                      (1375, 560),
                      (1310, 595),
                      (1180, 585),
                      (1475, 490)),
            'gate': ((1170, 64, 505),
                     (1171, 64, 505),
                     (1169, 64, 506),
                     (1168, 64, 507),
                     (1168, 64, 508),
                     (1167, 64, 509),
                     (1167, 64, 510),
                     (1167, 64, 511),
                     (1167, 64, 512),
                     (1167, 63, 513),
                     (1166, 63, 514),
                     (1166, 63, 515),
                     (1166, 63, 516),
                     (1166, 63, 517),
                     (1165, 63, 518),
                     (1165, 62, 519),
                     (1165, 62, 520),
                     (1164, 62, 521),
                     (1164, 62, 522),
                     (1163, 62, 523),
                     (1163, 62, 524),
                     (1163, 62, 525),
                     (1162, 62, 526),
                     (1162, 62, 527),
                     (1161, 62, 528),
                     (1160, 62, 529),
                     (1160, 62, 530),
                     (1159, 62, 531),
                     (1158, 62, 532),
                     (1157, 62, 533),
                     (1157, 62, 534),
                     (1156, 62, 535),
                     (1155, 63, 536),
                     (1155, 63, 537),
                     (1154, 63, 538),
                     (1154, 63, 539),
                     (1154, 63, 540),
                     (1153, 64, 541),
                     (1153, 64, 542),
                     (1153, 64, 543),
                     (1153, 64, 544),
                     (1153, 64, 545),
                     (1153, 64, 546),
                     (1153, 64, 547),
                     (1152, 64, 548),
                     (1152, 64, 549),
                     (1151, 64, 550),
                     (1151, 64, 551),
                     (1151, 64, 552),
                     (1150, 65, 553),
                     (1149, 65, 554),
                     (1149, 65, 555),
                     (1148, 65, 556),
                     (1147, 65, 557),
                     (1147, 65, 558),
                     (1146, 65, 559),
                     (1145, 64, 560),
                     (1143, 65, 561),
                     (1144, 64, 561),
                     (1142, 65, 562),
                     (1140, 65, 563),
                     (1141, 64, 563))},
 'moltres': {'name': 'Ashford Cinder Escarpment',
             'bounds': (-1930, -1350, 860, 1225),
             'reverse': False,
             'profile': ((880, -1640, -1580, 91),
                         (920, -1670, -1460, 85),
                         (960, -1780, -1425, 80),
                         (1000, -1830, -1390, 76),
                         (1050, -1900, -1395, 74),
                         (1090, -1870, -1420, 83),
                         (1130, -1800, -1460, 90),
                         (1170, -1750, -1500, 96),
                         (1200, -1700, -1600, 97)),
             'eye': (-1736, 72, 1032),
             'oldAnchor': (-896, 104, 673),
             'direction': (0, 1),
             'places': (('Lower Emberwash', -1710, 1090), ('Red Ash Bench', -1550, 1100), ('Cinder Shoulder', -1630, 1160)),
             'trees': (),
             'gate': ((-1757, 77, 1028),
                      (-1756, 78, 1028),
                      (-1755, 77, 1028),
                      (-1754, 76, 1028),
                      (-1753, 77, 1028),
                      (-1752, 77, 1028),
                      (-1751, 76, 1029),
                      (-1750, 76, 1029),
                      (-1749, 76, 1029),
                      (-1748, 75, 1030),
                      (-1747, 74, 1030),
                      (-1746, 74, 1030),
                      (-1745, 73, 1031),
                      (-1744, 73, 1031),
                      (-1743, 73, 1031),
                      (-1742, 72, 1031),
                      (-1741, 72, 1031),
                      (-1740, 72, 1032),
                      (-1739, 72, 1032),
                      (-1738, 72, 1032),
                      (-1737, 72, 1032),
                      (-1736, 72, 1032),
                      (-1735, 73, 1032),
                      (-1734, 73, 1032),
                      (-1733, 74, 1032),
                      (-1732, 74, 1032),
                      (-1731, 74, 1032),
                      (-1730, 75, 1031),
                      (-1729, 75, 1031),
                      (-1728, 75, 1031),
                      (-1727, 76, 1031),
                      (-1726, 76, 1030),
                      (-1725, 76, 1030),
                      (-1724, 75, 1029),
                      (-1723, 75, 1029),
                      (-1722, 75, 1028),
                      (-1721, 75, 1028),
                      (-1720, 75, 1027),
                      (-1719, 75, 1027),
                      (-1718, 75, 1027),
                      (-1717, 75, 1026),
                      (-1716, 75, 1026),
                      (-1715, 74, 1026))}}
def grade(realm,cfg,H,floors,rim,features,old):
    # V5 open-gate lesson: prevent high diagonal cutbank teeth at
    # broad accessible frontage, then feather the natural entrance.
    pinned=set(cfg['gate']);cuts={};X,Y,Z=cfg['eye'];dx0,dz0=cfg['direction']
    for p in rim:
        x,z=p;near=[(x+dx,z+dz) for dx,dz in D8 if (x+dx,z+dz) in old];cardinal=[q for q in near if abs(q[0]-x)+abs(q[1]-z)==1]
        def valid(q):return any(abs(q[0]-v[0])+abs(q[1]-v[2])<=2 and abs(old[q]+1-v[1])<=1 for v in pinned)
        if not near or not any(valid(q) for q in near) or not all(valid(q) for q in cardinal):continue
        low=[H[q] for dx,dz in D8 if (q:=(x+dx,z+dz)) in H and q not in rim]
        if low:
            cap=max(max(old[q] for q in near),min(low))
            if H[p]>cap+3:cuts[p]=cap
    teeth=set(cuts)
    for p,y in H.items():
        x,z=p;d=(x-X)*dx0+(z-Z)*dz0;l=abs((x-X)*dz0-(z-Z)*dx0)
        if p in rim or not 1<=d<=42 or l>18:continue
        cap=Y-1+max(0,d-3)//4+max(0,l-6)//2+max(0,d-27)
        if y>cap:cuts[p]=cap
    seeds=set(cuts);q=deque(sorted(cuts));queued=set(q)
    while q:
        p=q.popleft();queued.discard(p);y=cuts[p];x,z=p
        for dx,dz in D4:
            n=x+dx,z+dz
            if n not in H or n in rim and n not in teeth:continue
            if cuts.get(n,H[n])>y+1:
                cuts[n]=y+1
                if n not in queued:q.append(n);queued.add(n)
    # No custom tree/flora may float after regrade. Preserve selected
    # rooted features by refusing any column overlap at authored site.
    columns={p[::2] for p,m in features.items() if m in {'spruce_log','spruce_leaves'}};need(not(columns&cuts.keys()),'early grade overlaps a rooted tree; re-site design')
    herbs=[(p,m) for p,m in features.items() if p[::2] in cuts and m in {'fern','short_grass'}]
    for p,m in herbs:
        del features[p];x,y,z=p;features[x,cuts[x,z]+1,z]=m
    for p,y in cuts.items():H[p]=y
    for x,z in cuts:
        p=x,z;adj=[H[q] for dx,dz in D8 if (q:=(x+dx,z+dz)) in H];adj += [old[q] for dx,dz in D8 if (q:=(x+dx,z+dz)) in old];floors[p]=min([H[p]-14]+[y-8 for y in adj]+[floors[p]])
    # Adjacent new columns need D8-root extension beneath the lowered cut.
    for x,z in set((x+dx,z+dz) for x,z in cuts for dx,dz in D8)&H.keys():
        p=x,z;adj=[H[q] for dx,dz in D8 if (q:=(x+dx,z+dz)) in H];floors[p]=min([floors[p]]+[y-8 for y in adj])
    # The first Moltres native predecessor trial exposed two exact
    # unintended endpoint crossings whose old pair distances were not
    # Manhattan. Close only the two NEW columns, preserving actual
    # earlier route geometry and the remaining 40-accessible frontage.
    sealed=[]
    if realm=='moltres':
        for p in ((-1714,1026),(-1757,1029)):
            x,z=p;need(p in H,'missing exact late-tested seam endpoint')
            adj=[H[q] for dx,dz in D8 if (q:=(x+dx,z+dz)) in H];adj += [old[q] for dx,dz in D8 if (q:=(x+dx,z+dz)) in old]
            previous=H[p];H[p]=max(adj)+4;rim.add(p);sealed.append((x,previous,z,H[p]))
    return {'gradedNewColumns':len(cuts),'clearedDiagonalSeamTeeth':len(teeth),'sealedNonManhattanEndpointNewColumns':sealed,'noOldOccupancyEdit':True}

def build(parent,mask,out):
    need((h(parent.read_bytes()),h(mask.read_bytes()))==(BASE,MASK),'wrong V5 or signed reserve source')
    masks=parse_masks(json.loads(decompress(mask.read_bytes())));prior_sites=mid.SITES;mid.SITES=SITES
    try:
        with ZipFile(parent) as old:
            meta=json.loads(old.read('geometry-receipt.json'));reg=meta['regions'];additions=defaultdict(dict);features_all=defaultdict(dict);reports={};occupied_cols=set()
            for realm,cfg in SITES.items():
                occupied,top=read_tops(old,cfg['bounds']);H,floors,rim,features,report=mid.design(realm,cfg,occupied,top,masks[realm]);report.update(grade(realm,cfg,H,floors,rim,features,top));need(not(set(H)&occupied_cols),'early realms overlap');occupied_cols.update(H)
                # Update selected actual destination feet if regrade changes selected column.
                report['broadDestinations']={n:(x,H[x,z]+1,z) for n,(x,y,z) in report['broadDestinations'].items()}
                for (x,z),height in H.items():
                    cx,cz=x//16,z//16;n=region(cx,cz);need(n in reg or n=='region/r.-3.2.mca','new terrain exceeds explicitly intended single reserve region');additions[n].setdefault(cx%32+32*(cz%32),[]).append((realm,x,z,height,floors[x,z],(x,z) in rim))
                for (x,y,z),m in features.items():
                    cx,cz=x//16,z//16;n=region(cx,cz);features_all[n].setdefault(cx%32+32*(cz%32),{})[(x%16,y,z%16)]='minecraft:'+m
                reports[realm]=report;print(realm,report['authoredColumns'],report['gradedNewColumns'],report['clearedDiagonalSeamTeeth'],flush=True,file=sys.stderr)
            changed={};proofs={};total=0
            for n,by in sorted(additions.items()):
                raw=old.read(n) if n in reg else bytes(8192)
                if n not in reg:reg[n]={'chunks':0,'dry_blocks':0,'sha256':h(raw)}
                need(h(raw)==reg[n]['sha256'],'old region integrity');oldpack=records(raw);pack=dict(oldpack);rx,rz=map(int,n[9:-4].split('.'));added=witness=0;features=features_all[n]
                for i,cols in sorted(by.items()):
                    cx,cz=rx*32+i%32,rz*32+i//32;options=opts(cx,cz);before=parse_chunk(payload(oldpack[i]),cx,cz,**options) if i in oldpack else {};new={}
                    for realm,x,z,top,bottom,crest in cols:
                        for y in range(bottom,top+1):new[x%16,y,z%16]='minecraft:'+mid.material(realm,x,z,y,top,crest)
                    for p,m in features.get(i,{}).items():need(p not in new,'feature overlaps authored soil');new[p]=m
                    need(not(before.keys()&new.keys()),'early native cell overlap');chosen=dict(options);chosen.pop('extra_dry');data=chunk_nbt(cx,cz,before|new,**chosen);packed=encode(data);need(parse_chunk(data,cx,cz,**options)==before|new,'native readback differs')
                    if i in oldpack:
                        a,b=raw_states(oldpack[i]),raw_states(packed);need(all(b.get(p)==m for p,m in a.items()),'old native block property changed');witness+=len(a)
                    pack[i]=packed;added+=len(new)
                native=rebuild(raw,pack);need(records(native)==pack,'region packet table mismatch');need(all(pack[i]==v for i,v in oldpack.items() if i not in by),'unrelated V5 packet changed')
                row=reg[n];net=len(pack)-len(oldpack);row.update(sha256=h(native),chunks=row['chunks']+net,dry_blocks=row['dry_blocks']+added);meta['terrain_chunks']+=net;meta['dry_blocks']+=added;changed[n]=native;total+=added;proofs[n]={'changedPackets':sorted(by),'newPackets':net,'newDryBlocks':added,'oldRawNativeStatesExact':witness,'sourceRegionSha256':h(raw)}
            review={'schema':'origins/early-corridor-landform-infill/1','base':BASE,'signedReserveMask':MASK,'realms':reports,'regions':proofs,'newTerrainColumns':len(occupied_cols),'newDryBlocks':total,'oldOccupiedCellsChanged':0,'newNativeRegions':sorted(set(reg)-set(old.namelist())),'newRuntimeSites':0,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False};meta['composition']['earlyCorridorLandformInfill']=review
            with ZipFile(out,'x') as dest:
                for n,row in sorted(reg.items()):
                    v=changed.get(n)
                    if v is None:v=old.read(n)
                    need(h(v)==row['sha256'],'region integrity differs');zip_item(dest,n,v)
                zip_item(dest,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dest,'README.txt',b'OFF broad early-level natural terrain; no runtime.\n')
            return {'archive':h(out.read_bytes()),'nativeChunks':meta['terrain_chunks'],'dryBlocks':meta['dry_blocks'],**review}
    finally:mid.SITES=prior_sites
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','mask','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
