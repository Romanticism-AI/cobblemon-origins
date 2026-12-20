"""Exact three-broad-landforms comparison atlas; all new sites remain OFF."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from base64 import b64encode
import json
import realm_access_atlas as atlas
from final_dungeon_review_atlas import POINTS,GUIDE
PIN='b35815b39eed2a41007274a382e69c3d24564593a16a5cc728e91356d5d573cc'
COUNTS={'articuno':1272046,'zapdos':1178390,'moltres':1224215,'neutral':17946}
HUNTS=(
 {'realm':'articuno','name':'Tinefall Lee','feet':[-2110,103,-1393],'category':'hunt_candidate','detail':'Sneasel Lv5 · 622 pasos desde Moraine / 1.311 desde Iceglass · OFF'},
 {'realm':'zapdos','name':'Galespine Grazing Lee','feet':[2260,145,-588],'category':'hunt_candidate','detail':'Mareep Lv7 · 39 pasos desde Galespine Pasture · OFF'},
 {'realm':'zapdos','name':'Fulgar Clay Lee','feet':[2333,114,-205],'category':'hunt_candidate','detail':'Croagunk Lv7 · 768 pasos desde Fulgar · OFF'},
 {'realm':'moltres','name':'Cindervein Scree','feet':[-1106,137,2334],'category':'hunt_candidate','detail':'Larvitar Lv7 · 457 pasos desde Blackglass · OFF'},
 {'realm':'moltres','name':'Cinderthread Wash','feet':[-1648,84,880],'category':'hunt_candidate','detail':'Ekans Lv3 · 1.095 pasos desde Scoria / 946 desde Cinderline · OFF'},
 {'realm':'zapdos','name':'Brackenwake Hollow','feet':[2334,95,811],'category':'hunt_candidate','detail':'Shinx Lv5, alternativa no aprobada; 1.013 pasos desde Fulgar · OFF'},
 {'realm':'articuno','name':'Needlewind Crag','feet':[-1458,136,-1985],'category':'hunt_candidate','detail':'Rufflet Lv7 · 137 pasos desde Iceglass · OFF'},
 {'realm':'articuno','name':'Rimeveil Grotto','feet':[-959,146,-2450],'category':'hunt_candidate','detail':'Misdreavus Lv9 · 526 pasos desde Whiteout · OFF'},
 {'realm':'articuno','name':'Early Glacial Shoulder (review)','feet':[-1682,99,-562],'category':'landmark','detail':'Alternativa 222 pasos, ruta original 174 intacta · revisión visual retenida'},
 {'realm':'zapdos','name':'East Shoulder (review)','feet':[1216,66,394],'category':'landmark','detail':'Alternativa seca 79 pasos, ruta original 67 intacta · revisión visual retenida'},
 {'realm':'moltres','name':'Haul Flank (review)','feet':[-1850,88,1857],'category':'landmark','detail':'1.151 pasos secos desde Cinderline · revisión visual retenida'},
)
def build(old,new,client,routes,mask,guide,out):
    assert sha256(guide.read_bytes()).hexdigest()==GUIDE,'Wrong guide'
    evidence=Path(__file__).resolve().parents[1]/'qa/evidence/Slatejaw-Gully-V2-Offline.json'
    g=json.loads(evidence.read_text())
    cave={'realm':'moltres','name':'Slatejaw Gully','feet':g['exteriorSightStance'],'category':'hunt_candidate','detail':'Gible Lv8 · acceso a madriguera propuesto · OFF'}
    with TemporaryDirectory(prefix='origins-progression-atlas-') as tmp:
        html=Path(tmp)/'map.html'
        original=atlas.AUTHORED,atlas.AUTHORED_COUNTS,atlas.AUTHORED_ACCESS
        try:
            atlas.AUTHORED=PIN;atlas.AUTHORED_COUNTS=COUNTS;atlas.AUTHORED_ACCESS=original[2]+POINTS+HUNTS+(cave,)
            receipt=atlas.build(old,new,client,routes,mask,html,authored=True)
        finally:
            atlas.AUTHORED,atlas.AUTHORED_COUNTS,atlas.AUTHORED_ACCESS=original
        contents=html.read_text()
        assert contents.count('</aside>')==1
        guide_uri='data:image/png;base64,'+b64encode(guide.read_bytes()).decode()
        panel='<details style="margin-top:1rem"><summary>Guía estática de nodos</summary><img alt="Estados de recursos dibujados" style="width:100%;height:auto" src="'+guide_uri+'"><p class="note">Ilustración; no muestra disponibilidad real.</p></details>'
        contents=contents.replace('</aside>',panel+'</aside>').replace('Cartografía de bloques reales. No representa una alfa jugable.','Geometría nativa, nueve propuestas de hunt, nueve mazmorras y tres grandes corredores en revisión. No es una alfa jugable.')
        with out.open('x',encoding='utf8') as f:f.write(contents)
    return {**receipt,'sourceGeometry':PIN,'realmCounts':COUNTS,'newHuntMarkers':9,'landformReviewMarkers':3,'nativeClient':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('old','new','client','routes','mask','guide','out'):p.add_argument(k,type=Path)
    a=p.parse_args();print(json.dumps(build(**vars(a)),indent=2))
