"""Read-only map of the exact nine-room architecture + authored land review."""
from argparse import ArgumentParser
from base64 import b64encode
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import realm_access_atlas as atlas
PIN='30a30fd05f54269ffa97a20359f6ec8fefc380124fc1ea907f519615adbcec74'
GUIDE='7ac2b701a5111693428fd435de11b9694e0cac394034aee57453386da5c8b79a'
COUNTS={'articuno':1244257,'zapdos':1171071,'moltres':1190800,'neutral':17946}
POINTS=(
 {'realm':'articuno','name':'Rimeglass Kettle','feet':[-1640,77,-2138],'category':'landmark','detail':'Cauce glacial seco y morrena · 260 pasos del sendero local · revisión'},
 {'realm':'zapdos','name':'Windfold Stilltarn','feet':[2452,101,-1004],'category':'landmark','detail':'Cuenca de revisión seca · el agua y la pesca aún no están activadas'},
 {'realm':'zapdos','name':'Runnel Shelf','feet':[2563,98,-953],'category':'resource_candidate','detail':'Herbalist · Stormfern Fiber; reserva compartida, OFF'},
 {'realm':'zapdos','name':'Split Rib Seam','feet':[2538,103,-968],'category':'resource_candidate','detail':'Herbalist · Stormfern Fiber; reserva compartida, OFF'},
 {'realm':'zapdos','name':'Stonebraid Seep','feet':[2502,110,-961],'category':'resource_candidate','detail':'Herbalist · Stormfern Fiber; reserva compartida, OFF'},
 {'realm':'moltres','name':'Cinderwake Scar','feet':[-533,133,2207],'category':'landmark','detail':'Cauce de ceniza y crestas basálticas · 259 pasos secos · revisión'},
)
def build(old,new,client,routes,mask,guide,out):
    assert sha256(guide.read_bytes()).hexdigest()==GUIDE,'Wrong resource guide'
    with TemporaryDirectory(prefix='origins-final-atlas-') as tmp:
        raw=Path(tmp)/'base.html'
        # The inherited generator verifies exact archive SHA, every region member,
        # actual standing markers, and the frozen per-realm native census.
        original=atlas.AUTHORED,atlas.AUTHORED_COUNTS,atlas.AUTHORED_ACCESS
        try:
            atlas.AUTHORED=PIN;atlas.AUTHORED_COUNTS=COUNTS;atlas.AUTHORED_ACCESS=original[2]+POINTS
            receipt=atlas.build(old,new,client,routes,mask,raw,authored=True)
        finally:
            atlas.AUTHORED,atlas.AUTHORED_COUNTS,atlas.AUTHORED_ACCESS=original
        html=raw.read_text()
        assert html.count('</aside>')==1
        inline='data:image/png;base64,'+b64encode(guide.read_bytes()).decode('ascii')
        panel='<details style="margin-top:1rem"><summary>Guía visual de recursos (referencia estática)</summary><img alt="Tres profesiones: iconos disponible y en recuperación" style="width:100%;height:auto;margin-top:.5rem" src="'+inline+'"><p class="note">Los iconos ilustran estados; no muestran disponibilidad real.</p></details>'
        html=html.replace('</aside>',panel+'</aside>').replace('Cartografía de bloques reales. No representa una alfa jugable.','Geometría nativa y nueve identidades de mazmorra en revisión. No es una alfa jugable.')
        with out.open('x',encoding='utf8') as f:f.write(html)
        return {**receipt,'nineDungeonReviews':9,'staticGuide':True,'liveResourceStatus':False,'sourceGeometry':PIN}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('old','new','client','routes','mask','guide','out'):p.add_argument(k,type=Path)
    a=p.parse_args();print(json.dumps(build(*vars(a).values()),indent=2))
