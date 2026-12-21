"""Actual composed native wet/starter/mid/late geometry, optional review only.
Separate 66-bed candidate: no stage33 scope transfer. Top-down texture averages are not a live client or art approval."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json
import late_commercial_atlas as previous
from realm_footprint import bounded_read,owners
atlas=previous.atlas;textures=previous.textures;parent=previous.parent;WORLD=previous.WORLD
PIN='68cd2e4596de86fe3f2771a898f971aa4be11f64450424f68a9cbb364b4b636a'
def decode(packet,cx,cz):
    rx,rz=cx//32,cz//32
    return atlas.parse_chunk(atlas.payload(packet),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'},cook_plants=True,commercial_shelf=(rx,rz) in {(-4,-4),(-2,1),(-3,1)},stormfern_hosts=(rx,rz)==(1,1),meltwater_sources=(cx,cz)==(-81,-28))
def surface(raw,rx,rz):
    top={}
    for i,packet in atlas.records(raw).items():
        ix,iz=i%32,i//32
        for (x,y,z),m in decode(packet,32*rx+ix,32*rz+iz).items():
            if m in atlas.PASSABLE or m=='minecraft:brown_mushroom':continue
            p=(16*ix+x,16*iz+z)
            if p not in top or y>top[p][0]:top[p]=(y,m)
    return top
def supported(raw,rx,rz,feet):
    x,y,z=feet;cx,cz=x//16,z//16;pkt=atlas.records(raw).get(cx%32+32*(cz%32))
    if pkt is None:return False
    vox=decode(pkt,cx,cz);at=lambda h:vox.get((x%16,h,z%16),'minecraft:air');passable=atlas.PASSABLE|{'minecraft:brown_mushroom'}
    return at(y-1) not in passable|{'minecraft:water'} and at(y) in passable and at(y+1) in passable
def census(reference,new,mask):
    atlas.verify(reference,previous.PIN);atlas.verify(new,PIN);atlas.verify(mask,atlas.MASK)
    ownership,_=owners(bounded_read(mask));counts=Counter(previous.COUNTS)
    def count(top,rx,rz):
        result=Counter()
        for x,z in top:
            ck=(x//16+rx*32,z//16+rz*32);realm=next((k for k,bits in ownership.get(ck,{}).items() if bits[z%16]&(1<<(x%16))),'neutral');result[realm]+=1
        return result
    with ZipFile(reference) as a,ZipFile(new) as b:
        manifest=json.loads(b.read('geometry-receipt.json'))['regions'];m0=json.loads(a.read('geometry-receipt.json'))['regions']
        for n,row in manifest.items():
            if row['sha256']==m0[n]['sha256']:continue
            rx,rz=map(int,atlas.REGION.fullmatch(n).groups());p0=previous.surface(a.read(n),rx,rz);p1=surface(b.read(n),rx,rz)
            counts.subtract(count(p0,rx,rz));counts.update(count(p1,rx,rz))
    return dict(counts)
def build(old,reference,new,client,routes,mask,out):
    counts=census(reference,new,mask)
    cave={'realm':'moltres','name':'Slatejaw Gully','feet':json.loads((WORLD/'qa/evidence/Slatejaw-Gully-V2-Offline.json').read_text())['exteriorSightStance'],'category':'hunt_candidate','detail':'Gible Lv8 · acceso a madriguera propuesto · OFF'}
    extra=[]
    for name,realm,proof,detail in previous.HUNTS:
        g=json.loads((WORLD/'qa/evidence'/proof).read_text())['geometry'];extra.append({'realm':realm,'name':name,'feet':g['observer'],'category':'hunt_candidate','detail':detail})
    with ZipFile(new) as z:c=json.loads(z.read('geometry-receipt.json'))['composition']
    groups=[]
    for section in (c['sanctuaryPriorComposition']['threeRealmStarterHuntAcreage'],c['threeRealmMidHuntLandforms']['realms']):
        groups.extend((r['name'],realm,r['beds']) for realm,r in section.items())
    groups.extend((name,r['realm'].lower(),r['beds']) for name,r in c['threeRealmLateHuntTerraces']['groups'].items())
    groups.extend((name,r['realm'].lower(),r['beds']) for name,r in c['twoRealmMidHuntCapacity']['groups'].items())
    groups.extend((r['name'],realm,r['beds']) for realm,r in c['cinderlineFulgarHuntFans']['realms'].items())
    markers=[]
    for name,realm,beds in groups:
        for d in beds:
            markers.append({'realm':realm,'name':f"{name} · {d['species']}",'feet':d['observer'],'category':'hunt_candidate','detail':f"{d['species']} Lv{d['level']} · dos retiradas, punto de observación y terreno real · candidata OFF"})
    assert len(markers)==52
    water={'realm':'articuno','name':'Lower Meltwater Pocket','feet':[-1289,105,-441],'category':'resource_candidate','detail':'Fishing · cinco celdas de agua nativa; orilla seca, sin pesca ni recompensas activadas'}
    saved=atlas.AUTHORED,atlas.AUTHORED_COUNTS,atlas.AUTHORED_ACCESS,atlas.surface,atlas.supported,textures.TOP_NAMES,textures.TINT
    try:
        atlas.AUTHORED=PIN;atlas.AUTHORED_COUNTS=counts
        atlas.AUTHORED_ACCESS=saved[2]+parent.final.POINTS+parent.final.HUNTS+(cave,)+parent.final.NEW+parent.HABITATS+parent.STARTERS+parent.RESOURCES+tuple(extra)+(previous.FORGE,)+tuple(markers)+(water,)
        atlas.surface=surface;atlas.supported=supported;textures.TOP_NAMES={**saved[5],'podzol':'podzol_top','smithing_table':'smithing_table_top','water':'water_still'};textures.TINT={**saved[6],'water':(.25,.58,.90)}
        result=atlas.build(old,new,client,routes,mask,out,authored=True)
    finally:atlas.AUTHORED,atlas.AUTHORED_COUNTS,atlas.AUTHORED_ACCESS,atlas.surface,atlas.supported,textures.TOP_NAMES,textures.TINT=saved
    return {**result,'geometry':PIN,'realmCounts':counts,'newHuntMarkers':52,'sourceWater':5,'visualApproval':False,'nativeClient':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('old','reference','new','client','routes','mask','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
