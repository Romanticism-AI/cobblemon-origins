"""Assemble reviewed legacy pixels only; never produce a mountable resource pack."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from PIL import Image
from inventory_material_sprites import safe_add

EQUIPMENT_REGISTRY='db7079192ff4e067e0de45c551622d4ba330a8afb84420a305852ca0d18d4e82'
EQUIPMENT={
    'gear_1':'0e25545b7562f8203d8c136c2285c4cbbfadf4f64be7c5fb4065e3cd853f6b82',
    'gear_actions':'5f94bec0b19f91b10e5750992c93e2a014353c89dd80ec71a063bb403d9ee5b8',
    'gear_final':'dee67bfe3af718a5344653b0d9549647fa7f85a7ca6e4787e0c0d0745644fde1',
}
MATERIALS={
    'materials_1':('030a7691cd6c77f72b3a406334df7ad9d739daa556141501ec57040c853bb469',
                   (11,21,31,61,4000,4003,4006,4024)),
    'family_drops':('faaa9b084d86bfab1b172c1b05fd4124ca066c3f1a846f6e586775604010072b',
                    (12,13,32,33,62,63,71,121)),
    'gathering':('da73168a5c04ee7cda5d8ce071a76ebd3dd860e4a322b225e2030c9e00c277fe',
                 (4001,4002,4004,4007,4008)),
    'riparian':('e6621d449415a5133a8499fd60bccfa0f71b7d7363330aa99a30bdac0c218210',
                (4009,4010,4011,4023)),
}
# The materials_1 and family_drops atlas variants store the 32px master separately.
PREFIX={'materials_1':'origins_archived_material_review','family_drops':'origins_archived_family_drop_review'}


def digest(b):return sha256(b).hexdigest()


def pin(path,expected):
    raw=path.read_bytes()
    if digest(raw)!=expected:
        raise ValueError(f"Unrecognized archive or register: {path.name}")
    return raw


def image(raw,n):
    with Image.open(BytesIO(raw)) as im:
        if im.format!='PNG' or im.size!=(n,n) or im.mode!='RGBA' or im.getchannel('A').getextrema()!=(0,255):
            raise ValueError('Expected real native-scale transparent sprite')


def args(values):
    out={}
    for v in values:
        key,raw=v.split('=',1)
        if key in out:
            raise ValueError('Repeated named input')
        out[key]=Path(raw)
    return out


def assemble(registry,archives,sheets,dest):
    groups={**EQUIPMENT,**MATERIALS}
    if set(archives)!=groups.keys() or set(sheets)!=groups.keys():
        raise ValueError('The seven expected exact archives and plates are required')
    counts=json.loads(pin(registry,EQUIPMENT_REGISTRY))
    if (counts['semantic_states'],counts['historical_owning_ids'],counts['distinct_drawn_forms'])!=(16,12,15):
        raise ValueError('Unexpected equipment coverage')
    gear={}
    for key,sha in EQUIPMENT.items():
        with ZipFile(BytesIO(pin(archives[key],sha))) as z:
            for n in z.namelist():
                if n.startswith('loose-textures/') and n.endswith('.png'):
                    if n in gear:raise ValueError('Repeated equipment form')
                    gear[n]=z.read(n)
    items={}
    pngs={}
    for row in counts['items']:
        cmd=row['identity']['cmd'];state=row['state'];path=row['candidate_file'];raw=gear[path]
        image(raw,32)
        if digest(raw)!=row['candidate_png_sha256'] or (cmd,state) in items:
            raise ValueError('Equipment entry is mismatched or duplicated')
        items[(cmd,state)]={'kind':'equipment','label':row['identity']['name'],'sprite':path}
        pngs['Equipo/'+Path(path).name]=raw
    if len(pngs)!=15 or len(items)!=16:
        raise ValueError('Expected distinct equipment PNGs and exactly one shared state')
    for key,(sha,state_ids) in MATERIALS.items():
        with ZipFile(BytesIO(pin(archives[key],sha))) as z:
            lookup=json.loads(z.read('Identity.json' if key in PREFIX else 'Proof.json'))
            for code in state_ids:
                state=code+430000,'material'
                if state in items:raise ValueError('Repeated archived material')
                if key in PREFIX:
                    tags=lookup['items'][str(code)]
                    names={16:tags['native16'],32:tags['editable32']}
                    label=tags['name']
                else:
                    tags=lookup.get('states',lookup.get('items'))[str(code)]
                    stem='Sprites' if key=='gathering' else 'Editable'
                    names={size:f'{stem}{size}/{code}.png' for size in (16,32)}
                    label=tags.get('review_label_en',tags.get('name'))
                for size,n in names.items():
                    raw=z.read(n);image(raw,size)
                    pngs[f'Materiales/{code+430000}/{size}px.png']=raw
                items[state]={'kind':'material','label':label,'native_sizes':[16,32]}
    if len(items)!=41:
        raise ValueError('Incomplete first archive wave')
    with ZipFile(dest,'x') as out:
        for key,plate in sorted(sheets.items()):
            raw=plate.read_bytes()
            with Image.open(BytesIO(raw)) as img:
                if img.format!='PNG' or img.width>2200 or img.height>2000:
                    raise ValueError('Unexpected art review plate')
            safe_add(out,f'Laminas/{key}.png',raw)
        for path,raw in sorted(pngs.items()):
            safe_add(out,path,raw)
        manifest={'scope':'archived visual review only','states':41,'equipment_states':16,
            'equipment_unique_pngs':15,'material_slots':25,'total_archived_states':299,
            'pending_archived_states':258,'runtime_mounted':False,
            'items':[{'historical_cmd':k[0],'variant':k[1],**v} for k,v in sorted(items.items())]}
        safe_add(out,'Indice.json',json.dumps(manifest,indent=2,ensure_ascii=False).encode()+b'\n')
        safe_add(out,'LEEME-es.txt',(
            'ORIGINS / Primera tanda del archivo historico\n\n'
            '41 estados revisados: los 16 de equipo antiguo (15 dibujos; Breakwater comparte sprite) '
            'y 25 materiales y drops. Quedan 258 de los 299 estados archivados.\n'
            'No incluye el ZIP separado de 31 estados actuales. No es un pack, no cambia los modelos '
            'ni vuelve a introducir objetos o recompensas. Las laminas usan referencias antiguas y '
            'muestran las nuevas figuras a la escala original.\n').encode())


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--equipment-register',type=Path,required=True)
    p.add_argument('--archive',action='append',required=True)
    p.add_argument('--sheet',action='append',required=True)
    a=p.parse_args()
    assemble(a.equipment_register,args(a.archive),args(a.sheet),a.output)
