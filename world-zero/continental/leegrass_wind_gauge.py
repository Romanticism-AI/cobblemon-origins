"""Optional terrain-only Leegrass contrast candidate; neither tested terrain nor habitat is re-pinned."""
import argparse
from collections import Counter, deque
import json
from math import floor
from pathlib import Path
from zipfile import ZipFile

from leegrass_common import HOST, REGION, SOURCE, WORLD, read
from offline_anvil import SECTOR
from rimefold_basin import digest, pinned, req, write_packets, zip_item

BASE='1223536f3ff033cbe6f3b4cd509b615680cd8ab7242bc5a68aa87c132e668a38'
BASE_REGION='6f06b0b85a416151e74441c602765621a6782168db459ad493959773c0efc9a9'
WITNESS=(790,76,413)
VIEWS=((781,79,379),(768,72,404))
RETREAT=tuple(zip(range(755,769),(72,72,72,71,71,71,71,72,72,72,72,72,72,72),[405]*14))
BED=tuple((x,72,z) for x in range(754,757) for z in range(404,407))
AXES=((-1,0,0),(1,0,0),(0,-1,0),(0,1,0),(0,0,-1),(0,0,1))

# The low copper is the sight pointer. The upper copper prongs mark the swing.
# Opposed prongs turn around a timber axle above a compact ground brace, never over the path.
FURNITURE={
  **{(790,y,413):'stripped_spruce_log' for y in (74,75,77,78)},
  WITNESS:'copper_block',
  (790,79,413):'copper_block',(791,79,413):'stripped_spruce_log',
  (792,79,413):'copper_block',(793,79,413):'copper_block',
  (793,80,413):'copper_block',
  (790,79,414):'stripped_spruce_log',(790,79,415):'copper_block',
  (790,80,415):'copper_block',(790,81,415):'copper_block',
  (790,74,414):'blackstone',(790,75,414):'spruce_planks',
  (790,75,415):'spruce_planks',(789,74,414):'smooth_basalt',
  (789,75,414):'stripped_spruce_log',(789,76,414):'stripped_spruce_log',
  (789,77,414):'stripped_spruce_log',(790,77,414):'spruce_planks',
  (785,73,413):'blackstone',(785,74,413):'smooth_basalt',(785,75,413):'stripped_spruce_log',
  (785,76,413):'copper_block',(786,76,413):'spruce_planks',
}
# Authored mineral exposures along the shoulder (not mottled trail paint).
PATCHES=(
 ('moss_block',((777,412),(778,412),(777,413),(776,413),(776,414),(777,414),(778,414),(778,415),(779,415),
                (774,408),(774,409),(775,409),(775,410),(775,411),(776,411),(776,412))),
 ('clay',((782,412),(783,412),(784,412),(783,413),(784,413),(784,414),(785,414),(786,414),
          (791,416),(791,417),(792,417),(792,418),(793,418),(793,419))),
 ('basalt',((779,407),(779,408),(780,407),(780,408),(781,407),(781,408),(782,407),(783,407),
            (791,408),(791,409),(792,408),(792,409),(793,408),(794,408),(794,409))),
)
# Sparser unequal crowns, in the lee rather than regularly repeating as a line of identical firs.
CROWNS=((771,386,6,-1),(775,390,4,-1),(778,394,8,-1),
        (789,420,5,-1),(792,430,8,1),(802,430,5,1),
        (813,407,4,1),(821,409,7,1))

def sight(cells,feet,target=(790.5,76.5,413.5)):
    eye=(feet[0]+.5,feet[1]+1.62,feet[2]+.5)
    d=[b-a for a,b in zip(eye,target)]
    # Enumerate all exact crossing times, examine open intervals (never skip a thin cell).
    ts={0.,1.}
    for a,u in zip(eye,d):
        if not u:continue
        for v in range(floor(min(a,a+u))+1,floor(max(a,a+u))+1):
            t=(v-a)/u
            if 0<t<1:ts.add(t)
    times=sorted(ts)
    for a,b in zip(times,times[1:]):
        p=tuple(floor(q+u*(a+b)/2) for q,u in zip(eye,d))
        if p in cells:return p


def decorate(base,old,paths):
    result=base.copy()
    old_columns={p[::2] for p in old}
    signed={tuple(p) for leg in paths for p in leg}
    protected=old_columns|{p[::2] for p in signed|set(RETREAT)|set(BED)}
    surface={}
    for (x,y,z),m in base.items():
        if (x,z) in protected or not 765<=x<=835 or not 381<=z<=435:continue
        if m in {'tuff','basalt','clay','moss_block','andesite','polished_tuff'}:
            surface[x,z]=max(y,surface.get((x,z),-64))
    for p,m in base.items():
        x,y,z=p
        if p[::2] not in surface:continue
        if m in {'spruce_log','spruce_leaves'}:
            result.pop(p)
        elif m in {'stripped_spruce_log','spruce_planks','polished_andesite','copper_block'} and 778<=x<=790 and 406<=z<=413 and y>surface[x,z]:
            result.pop(p)
    for mat,patch in PATCHES:
        for p in patch:
            if p in surface:
                result[p[0],surface[p],p[1]]=mat
    for x,z,h,lean in CROWNS:
        y=surface[x,z]
        for dy in range(1,h+1):
            req((x,y+dy,z) not in result,'Tree trunk overlaps')
            result[x,y+dy,z]='spruce_log'
        # Skirts lean downwind; top is narrower, and is never a cube.
        for low in range(2 if h<=5 else 3,h+2):
            w=2 if low<=h-2 else 1 if low<=h else 0
            for a in range(-w,w+1):
                for b in range(-w,w+1):
                    px,pz=x+a+lean*(low>=h-1),z+b
                    if (px,pz) in surface and abs(a)+abs(b)<=w+(low%2) and y+low>surface[px,pz]:
                        result.setdefault((px,y+low,pz),'spruce_leaves')
    for p,mat in FURNITURE.items():
        req(p not in result and p[::2] not in protected,f'gauge not clear: {p}')
        result[p]=mat
    def faces(p):return [tuple(a+b for a,b in zip(p,d)) for d in AXES]
    grounded={p for p in FURNITURE if any(n in result and n not in FURNITURE for n in faces(p))}
    queue=deque(grounded)
    while queue:
        for n in faces(queue.popleft()):
            if n in FURNITURE and n not in grounded:grounded.add(n);queue.append(n)
    req(grounded==FURNITURE.keys(),f'floating gauge hardware: {FURNITURE.keys()-grounded}')
    diff={p for p in base.keys()|result.keys() if base.get(p)!=result.get(p)}
    req(not any(p[::2] in protected for p in diff),'Protected habitat/road or old column changed')
    for x,y,z in signed|set(RETREAT)|set(BED):
        req((x,y-1,z) in result and all((x,y+h,z) not in result for h in range(3)),
            f'Broken signed trail or habitat column: {(x,y,z)}')
    resources={p[::2] for p,m in result.items() if m=='copper_block' or m.endswith('_ore')}
    excluded=old_columns|resources|{p[::2] for p in signed}
    distances=lambda point: min(max(abs(point[0]-x),abs(point[2]-z)) for x,z in excluded)
    req(min(map(distances,BED))>=5 and distances((761,71,405))>=4 and
        all(p[::2] not in resources|old_columns for p in RETREAT), 'Pidgey buffers regress')
    req(all(sight(result,feet)==WITNESS for feet in VIEWS),
        f'Camera ray hits: {[sight(result,feet) for feet in VIEWS]}')
    return result,diff


def export(host,previous,dest):
    with ZipFile(host) as z:
        pinned(host.read_bytes(),HOST)
        raw=pinned(z.read(WORLD+'/'+REGION),SOURCE)
    with ZipFile(previous) as z:
        pinned(previous.read_bytes(),BASE)
        prior=pinned(z.read(REGION),BASE_REGION)
        doc=json.loads(z.read('Leegrass-Common-Proof.json'))
    original_packets,old=read(raw)
    common_packets,base=read(prior)
    changed,diff=decorate(base,old,doc['trialRoutes'])
    region,_=write_packets(raw,original_packets,{p:v for p,v in changed.items() if p not in old})
    new_packets,decoded=read(region)
    req(decoded==changed and all(decoded.get(p)==v for p,v in old.items()) and all(new_packets[k]==v for k,v in original_packets.items() if common_packets[k]==v)
        and raw[SECTOR:2*SECTOR]==region[SECTOR:2*SECTOR],'Old packet bytes or exact blocks changed')
    delta_packets={((x//16)%32)+32*((z//16)%32) for x,_,z in diff}
    req(all(new_packets[k]==common_packets[k] for k in original_packets),
        'An old packet already extended by the original Leegrass candidate changed')
    req(set(new_packets)==set(common_packets) and all(common_packets[k]==new_packets[k] for k in common_packets if k not in delta_packets),
        'Unrelated Leegrass native packet changed')
    report={**doc,'schema':'origins/private-leegrass-wind-gauge/1','candidateRegion':digest(region),'baseCandidateRegion':BASE_REGION,
            'baseCandidateZip':BASE,'oldNativePacketsUnchanged':sum(new_packets[k]==v for k,v in original_packets.items()),
            'untouchedCommonPackets':len(common_packets)-len(delta_packets),'instrumentVoxels':len(FURNITURE),
            'addedVoxelsVsCommon':sum(p not in base for p in diff),'removedVoxelsVsCommon':sum(p not in changed for p in diff),
            'changedMaterialVoxelsVsCommon':sum(p in base and p in changed for p in diff),
            'protectedFourTrailsAndHabitatColumns':True,'copperFirstHits':[sight(decoded,p) for p in VIEWS],
            'newBlocks':len(decoded)-len(old),'dryMaterials':dict(Counter(v for p,v in decoded.items() if p not in old)),
            'treesAuthored':len(CROWNS),'frameVoxels':len(FURNITURE),'studioRenderIsNotMinecraft':True}
    report['originalCommonReachableFloor']=report.pop('reachableNewFloor')
    report['originalCommonMossSurface']=report.pop('mossSurface')
    dest.mkdir()
    (dest/'Leegrass-Wind-Gauge-Delta.json').write_text(json.dumps({'baseRegion':BASE_REGION,
        'candidateRegion':digest(region),'changes':[[*p,base.get(p),changed.get(p)] for p in sorted(diff)]},indent=2)+'\n')
    with ZipFile(dest/'Leegrass-Wind-Gauge-Private.zip','x') as z:
        zip_item(z,REGION,region)
        zip_item(z,'Leegrass-Common-Proof.json',json.dumps(report,indent=2).encode()+b'\n')
    with ZipFile(dest/'Leegrass-Wind-Gauge-Anvil-Audit.zip','x') as z:
        zip_item(z,REGION,region)
        zip_item(z,'geometry-receipt.json',json.dumps({'schema':'origins.world-zero.offline-anvil-receipt.v1',
           'terrain_chunks':len(new_packets),'dry_blocks':len(decoded),'regions':{REGION:{'chunks':len(new_packets),
           'dry_blocks':len(decoded),'sha256':digest(region)}}}).encode())
        zip_item(z,'README.txt',b'Optional private terrain only; no world metadata, gameplay or resource behavior.')
    print(json.dumps({k:v for k,v in report.items() if k!='trialRoutes'},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('host','previous','dest'):p.add_argument(arg,type=Path)
    a=p.parse_args()
    export(a.host,a.previous,a.dest)
