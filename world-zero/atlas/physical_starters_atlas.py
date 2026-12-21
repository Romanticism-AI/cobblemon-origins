"""Actual top-down 55-region physical starter map; resource sites are OFF markers."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import sys,json
WORLD=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(WORLD/'economy'))
import realm_access_atlas as atlas
import combined_native_atlas as textures
import final_expanded_review_atlas as final
from three_realm_habitat_atlas import HABITATS
from regional_cook_expansion import ORIGINALS,RELOCATED_SITES
PIN='02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7'
COUNTS={'articuno':1275848,'zapdos':1182363,'moltres':1229024,'neutral':17946}
STARTERS=(
 {'realm':'zapdos','name':'Leegrass Moss Seam','feet':[749,72,403],'category':'hunt_candidate','detail':'Pidgey Lv2 · pradera recuperada, dos retiradas y área de refugio · OFF'},
 {'realm':'moltres','name':'Split Weir Silt Verge','feet':[-843,93,685],'category':'hunt_candidate','detail':'Rattata Lv1 · aluvión de ceniza y ruina de compuerta · OFF'},
)
RESOURCES=tuple({'realm':{2:'zapdos',3:'moltres'}[s.realm],'name':s.label,'feet':list(s.stand),'category':'resource_candidate',
                 'detail':'Cook · recurso físico verificado; extracción y disponibilidad no activadas'} for s in (*ORIGINALS.values(),*RELOCATED_SITES))
def surface(raw,rx,rz):
    top={}
    for i,packet in atlas.records(raw).items():
        ix,iz=i%32,i//32;cx,cz=32*rx+ix,32*rz+iz
        for (x,y,z),m in atlas.parse_chunk(atlas.payload(packet),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'},cook_plants=True).items():
            if m in atlas.PASSABLE or m=='minecraft:brown_mushroom':continue
            p=(16*ix+x,16*iz+z)
            if p not in top or y>top[p][0]:top[p]=(y,m)
    return top
def supported(raw,rx,rz,feet):
    x,y,z=feet;cx,cz=x//16,z//16
    pkt=atlas.records(raw).get((cx%32)+32*(cz%32))
    if pkt is None:return False
    vox=atlas.parse_chunk(atlas.payload(pkt),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'},cook_plants=True)
    at=lambda h:vox.get((x%16,h,z%16),'minecraft:air')
    passable=atlas.PASSABLE|{'minecraft:brown_mushroom'}
    return at(y-1) not in passable and at(y) in passable and at(y+1) in passable
def build(old,new,client,routes,mask,out):
    if sha256(new.read_bytes()).hexdigest()!=PIN:raise ValueError('unreviewed exact physical starter map')
    evidence=json.loads((WORLD/'qa/evidence/Slatejaw-Gully-V2-Offline.json').read_text())
    cave={'realm':'moltres','name':'Slatejaw Gully','feet':evidence['exteriorSightStance'],'category':'hunt_candidate',
          'detail':'Gible Lv8 · acceso a madriguera propuesto · OFF'}
    saved=atlas.AUTHORED,atlas.AUTHORED_COUNTS,atlas.AUTHORED_ACCESS,atlas.surface,atlas.supported,textures.TOP_NAMES
    try:
        atlas.AUTHORED=PIN;atlas.AUTHORED_COUNTS=COUNTS
        atlas.AUTHORED_ACCESS=saved[2]+final.POINTS+final.HUNTS+(cave,)+final.NEW+HABITATS+STARTERS+RESOURCES
        atlas.surface=surface;atlas.supported=supported;textures.TOP_NAMES={**saved[5],'podzol':'podzol_top'}
        result=atlas.build(old,new,client,routes,mask,out,authored=True)
    finally:atlas.AUTHORED,atlas.AUTHORED_COUNTS,atlas.AUTHORED_ACCESS,atlas.surface,atlas.supported,textures.TOP_NAMES=saved
    return {**result,'geometry':PIN,'realmCounts':COUNTS,'physicalResourceMarkers':len(RESOURCES),'visualApproval':False,'nativeClient':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('old','new','client','routes','mask','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
