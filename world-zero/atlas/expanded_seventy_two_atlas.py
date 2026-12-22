"""Native expanded V2 review: two actual broad terrain cohorts, 18 dry routes.
No new spawn/recipe authority, no simulation or in-client visual approval."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json
import wet_seventy_two_atlas as previous
from realm_footprint import bounded_read,owners
from mid_corridor_landform_infill import opts
atlas=previous.atlas;textures=previous.textures;WORLD=previous.WORLD
PIN='723e9b1b9cd8981648bf96be22c3784fb0a1f083b83a43361fa53929ac586a3a'
MID='41850ef902fabff4d4a7724025c59e44319995e19a267d72e594305cb2cee55a'
COUNTS={'articuno':1286659,'zapdos':1194276,'moltres':1240590,'neutral':17946}
def decode(packet,cx,cz):return atlas.parse_chunk(atlas.payload(packet),cx,cz,**opts(cx,cz))
def surface(raw,rx,rz):
    top={}
    for i,p in atlas.records(raw).items():
        ix,iz=i%32,i//32
        for (x,y,z),m in decode(p,32*rx+ix,32*rz+iz).items():
            if m in atlas.PASSABLE|{'minecraft:brown_mushroom'}:continue
            pos=(16*ix+x,16*iz+z)
            if pos not in top or top[pos][0]<y:top[pos]=(y,m)
    return top
def supported(raw,rx,rz,feet):
    x,y,z=feet;cx,cz=x//16,z//16;pkt=atlas.records(raw).get(cx%32+32*(cz%32))
    if pkt is None:return False
    vox=decode(pkt,cx,cz);at=lambda k:vox.get((x%16,k,z%16),'minecraft:air');passable=atlas.PASSABLE|{'minecraft:brown_mushroom'}
    return at(y-1) not in passable|{'minecraft:water'} and at(y) in passable and at(y+1) in passable
def census(reference,new,mask):
    atlas.verify(reference,previous.PIN);atlas.verify(new,PIN);atlas.verify(mask,atlas.MASK)
    own,_=owners(bounded_read(mask));counter=Counter(COUNTS)
    def count(top,rx,rz):
        result=Counter()
        for x,z in top:
            ck=(x//16+rx*32,z//16+rz*32)
            realm=next((k for k,bits in own.get(ck,{}).items() if bits[z%16]&(1<<(x%16))),'neutral');result[realm]+=1
        return result
    with ZipFile(reference) as a,ZipFile(new) as b:
        m0=json.loads(a.read('geometry-receipt.json'))['regions'];m1=json.loads(b.read('geometry-receipt.json'))['regions']
        if set(m1)-set(m0)!={'region/r.-3.2.mca'} or set(m0)-set(m1) or len(m1)!=56:raise ValueError('exact expanded native region set')
        for name,row in m1.items():
            if name in m0 and row['sha256']==m0[name]['sha256']:continue
            rx,rz=map(int,atlas.REGION.fullmatch(name).groups())
            if name in m0:counter.subtract(count(previous.prior.surface(a.read(name),rx,rz),rx,rz))
            counter.update(count(surface(b.read(name),rx,rz),rx,rz))
    return dict(counter)
def destinations():
    result=[]
    for source,pin in (('Dec22-Broad-Corridors-V5-Global-OFF.json',MID),('Dec22-Early-Corridors-V2-Global-OFF.json',PIN)):
        g=json.loads((WORLD/'qa/evidence'/source).read_bytes())
        if g['archive']!=pin or g['signedDistancesUnchanged']!=42 or g['priorHomeSiteDistancesUnchanged']!=144 or g['priorProtectedNativeRawCells']!=19141:raise ValueError('wrong route proof')
        for realm,row in g['realms'].items():
            for name,data in row['newDryWalkDestinations'].items():
                distance=row['homeToNewDestinations'][name];feet=data['feet']
                result.append({'realm':realm,'name':name,'feet':feet,'category':'landmark','steps':distance,'detail':f'{distance:,} dry steps from sanctuary · verified exploration terrain; no new hunt/resource authority.'})
    if len(result)!=18:raise ValueError('wrong new destination roster')
    return result
def build(old,reference,new,client,routes,mask,out):
    counts=census(reference,new,mask);spots,distribution=previous.markers()
    parent=previous.parent;prior=previous.prior
    extras=[p for p in (*atlas.AUTHORED_ACCESS,*parent.final.POINTS,*parent.final.NEW,*parent.RESOURCES,prior.previous.FORGE) if p.get('category','access')!='hunt_candidate']
    extras.append({'realm':'articuno','name':'Lower Meltwater Pocket','feet':[-1289,105,-441],'category':'resource_candidate','detail':'Fishing · original five source-water blocks; fishing OFF.'})
    unique={(p['name'],tuple(p['feet'])):p for p in (*extras,*destinations())}
    saved=atlas.AUTHORED,atlas.AUTHORED_COUNTS,atlas.AUTHORED_ACCESS,atlas.surface,atlas.supported,textures.TOP_NAMES,textures.TINT
    try:
        atlas.AUTHORED=PIN;atlas.AUTHORED_COUNTS=counts;atlas.AUTHORED_ACCESS=tuple(spots)+tuple(unique.values())
        atlas.surface=surface;atlas.supported=supported
        textures.TOP_NAMES={**saved[5],'podzol':'podzol_top','smithing_table':'smithing_table_top','water':'water_still','oak_log':'oak_log_top','birch_log':'birch_log_top','grass_block':'grass_block_top','spruce_log[axis=x]':'spruce_log','spruce_log[axis=z]':'spruce_log'}
        textures.TINT={**saved[6],'water':(.25,.58,.90),'grass_block':(.55,.73,.38),'oak_leaves':(.54,.69,.37),'birch_leaves':(.54,.70,.40)}
        result=atlas.build(old,new,client,routes,mask,out,authored=True,template_path=Path(__file__).with_name('wet_seventy_two_atlas.html'),expected_region_count=56,
            extra_data={'huntDistribution':distribution,'physicalHunts':72,'rootSpecies':43,'geometrySourceWater':228,'runtimeActivated':False,'newWalkDestinations':18,'broadNewTerrainColumns':476567})
    finally:atlas.AUTHORED,atlas.AUTHORED_COUNTS,atlas.AUTHORED_ACCESS,atlas.surface,atlas.supported,textures.TOP_NAMES,textures.TINT=saved
    return {**result,'geometry':PIN,'realmCounts':counts,'physicalHunts':72,'rootSpecies':43,'sourceWater':228,'newWalkDestinations':18,'broadNewTerrainColumns':476567,'nativeClient':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('old','reference','new','client','routes','mask','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
