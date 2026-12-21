"""Actual 55-region late commercial geometry, no enabled wildlife or professions."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import physical_starters_atlas as parent
atlas=parent.atlas;textures=parent.textures;WORLD=parent.WORLD
PIN='31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9'
COUNTS={'articuno':1276098,'zapdos':1183752,'moltres':1230427,'neutral':17946}
HUNTS=(
 ('Quarry Drifts Warm Lee','moltres','Quarry-Drifts-Final-Warm-Lee-V3-Offline.json','Charmander Lv4 · salida doble y refugio volcánico · OFF'),
 ('Kilnward Bagon Rise','moltres','Kilnward-Final-Bagon-Rise-V3-Offline.json','Bagon Lv9 · dos retiradas y ladera mineral · OFF'),
 ('Whiteout Frozen Seep','articuno','Whiteout-Final-Frozen-Seep-V2-Offline.json','Vanillite Lv8 · cascada congelada, retorno seguro · OFF'),
 ('Fulgar Training Terrace','zapdos','Fulgar-Final-Training-Terrace-Offline.json','Machop Lv5 · patio de entrenamiento, pabellón y dos salidas · OFF'),
)
FORGE={'realm':'articuno','name':'Hangingwater Forge Desk','feet':[-1677,117,-1654],'category':'resource_candidate',
       'detail':'Miner · seis muestras físicas + mesa de cualificación comercial Frostiron; host no activado'}
def surface(raw,rx,rz):
    top={}
    for i,packet in atlas.records(raw).items():
        ix,iz=i%32,i//32;cx,cz=32*rx+ix,32*rz+iz
        for (x,y,z),m in atlas.parse_chunk(atlas.payload(packet),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'},cook_plants=True,commercial_shelf=(rx,rz)==(-4,-4)).items():
            if m in atlas.PASSABLE or m=='minecraft:brown_mushroom':continue
            p=(16*ix+x,16*iz+z)
            if p not in top or y>top[p][0]:top[p]=(y,m)
    return top
def supported(raw,rx,rz,feet):
    x,y,z=feet;cx,cz=x//16,z//16
    pkt=atlas.records(raw).get((cx%32)+32*(cz%32))
    if pkt is None:return False
    vox=atlas.parse_chunk(atlas.payload(pkt),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'},cook_plants=True,commercial_shelf=(rx,rz)==(-4,-4))
    at=lambda h:vox.get((x%16,h,z%16),'minecraft:air')
    passable=atlas.PASSABLE|{'minecraft:brown_mushroom'}
    return at(y-1) not in passable and at(y) in passable and at(y+1) in passable
def build(old,new,client,routes,mask,out):
    if sha256(new.read_bytes()).hexdigest()!=PIN:raise ValueError('unreviewed exact late map')
    cave={'realm':'moltres','name':'Slatejaw Gully','feet':json.loads((WORLD/'qa/evidence/Slatejaw-Gully-V2-Offline.json').read_text())['exteriorSightStance'],'category':'hunt_candidate','detail':'Gible Lv8 · acceso a madriguera propuesto · OFF'}
    extra=[]
    for name,realm,proof,detail in HUNTS:
        g=json.loads((WORLD/'qa/evidence'/proof).read_text())['geometry']
        extra.append({'realm':realm,'name':name,'feet':g['observer'],'category':'hunt_candidate','detail':detail})
    saved=atlas.AUTHORED,atlas.AUTHORED_COUNTS,atlas.AUTHORED_ACCESS,atlas.surface,atlas.supported,textures.TOP_NAMES
    try:
        atlas.AUTHORED=PIN;atlas.AUTHORED_COUNTS=COUNTS
        atlas.AUTHORED_ACCESS=saved[2]+parent.final.POINTS+parent.final.HUNTS+(cave,)+parent.final.NEW+parent.HABITATS+parent.STARTERS+parent.RESOURCES+tuple(extra)+(FORGE,)
        atlas.surface=surface;atlas.supported=supported;textures.TOP_NAMES={**saved[5],'podzol':'podzol_top','smithing_table':'smithing_table_top'}
        result=atlas.build(old,new,client,routes,mask,out,authored=True)
    finally:atlas.AUTHORED,atlas.AUTHORED_COUNTS,atlas.AUTHORED_ACCESS,atlas.surface,atlas.supported,textures.TOP_NAMES=saved
    return {**result,'geometry':PIN,'realmCounts':COUNTS,'physicalResourceMarkers':len(parent.RESOURCES)+1,'newHuntMarkers':len(extra),'visualApproval':False,'nativeClient':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('old','new','client','routes','mask','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
