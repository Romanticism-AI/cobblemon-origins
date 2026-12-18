"""Cover all 23 audited non-inventory labels, preserving their exact old identity."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from PIL import Image
from assemble_archived_sprite_wave import pin
from assemble_archived_sprite_wave_two import verify_img
from inventory_material_sprites import safe_add
from redraw_wayfinding_sigils import PINS as DUNGEON_NAMES
from redraw_common_wayfinding import PINS as COMMON_NAMES

ARCHIVES={
    'dungeon':'c2824b38da0aabe3b5eec0fb445a824236b0c946d85674dcb17f3851e18b845e',
    'common':'106c3a1b4f8c88fc6f62ba57b0b97d3e9ed0e739a23cab272ee3ed38fcd3d04d',
    'realm':'3e171cd9784f5eb31bcd06fa9695574084593268a808a5ed4339d825acf163d1',
}
PLATES={
    'dungeon':'ff1eda4bdd328799d17a340e77727b8d124af78e0676b2873818bdddf47e403f',
    'common':'f72f334e8c9cbf2d7b6fa73f22fc04d7612f7d90c00d31adaeeca03a99d27b7e',
}
def digest(data):return sha256(data).hexdigest()


def assemble(paths,plates,out):
    items={};outputs={}
    for group,sha in ARCHIVES.items():
        with ZipFile(BytesIO(pin(paths[group],sha))) as z:
            if group=='realm':
                p=json.loads(z.read('Realm-Wayfinding-Witness.json'))
                rows=p['entries']
                expected={realm+'_'+kind for realm in ('articuno','moltres','zapdos') for kind in ('route','dungeon','station')}
                if p['active'] or not p['non_item_wayfinding'] or set(rows)!=expected:
                    raise ValueError('wrong exact realm glyph scope')
            else:
                p=json.loads(z.read('Proof.json'))
                rows=p['items']
                original=DUNGEON_NAMES if group=='dungeon' else COMMON_NAMES
                if p['runtime_mounted'] or set(rows)!=original.keys():
                    raise ValueError('wrong exact regional glyph scope')
                source_key='reference_rgba_sha256' if group=='dungeon' else 'prior_rgba_sha256'
                if any(v[source_key]!=original[k] for k,v in rows.items()):
                    raise ValueError('wrong original glyph pixels')
            for key,row in rows.items():
                if key in items:raise ValueError('repeated glyph identity')
                new={}
                for n in (16,32):
                    if group=='realm':
                        k=row['new']['native16' if n==16 else 'editable32']
                        before,expected=k['path'],k['sha256']
                    elif group=='dungeon':
                        before=f'Badges{n}/{key}.png';expected=row['redraw'][before]
                    else:
                        before=f'Wayfinding{n}/{key}.png';expected=row['native'][before]
                    raw=z.read(before)
                    if digest(raw)!=expected:raise ValueError('different authored pixels')
                    verify_img(raw,size=n)
                    new[n]=raw
                    outputs[f'Iconos/{key}/{n}px.png']=raw
                with Image.open(BytesIO(new[16])) as small, Image.open(BytesIO(new[32])) as large:
                    if small.tobytes()==large.resize((16,16),Image.Resampling.NEAREST).tobytes():
                        raise ValueError('native badge is merely a resize')
                items[key]={'group':group,'exact_match_proof':row}
            if group=='realm':
                for mode in ('Dark','Light'):
                    raw=z.read(f'Realm-Wayfinding-Before-After-{mode}.png');verify_img(raw)
                    outputs[f'Laminas/Reinos-{mode}.png']=raw
            else:
                raw=pin(plates[group],PLATES[group]);verify_img(raw)
                outputs[f'Laminas/{group}.png']=raw
    if len(items)!=23:raise ValueError('not the exact wayfinding scope')
    outputs['Indice.json']=json.dumps(dict(scope='23 wayfinding graphics; not inventory or gameplay',
        reviewed=23,runtime_mounted=False,items=items),indent=2).encode()+b'\n'
    outputs['LEEME-es.txt']=('ORIGINS / 23 señales e insignias redibujadas\n\n'
        'Cada icono tiene un dibujo independiente a 16 y a 32 píxeles. '
        'Incluye señales de los tres reinos, iconos comunes, tres marcadores de calidad y seis insignias de mazmorra. '
        'Estas 23 señales no cuentan dentro de los 299 estados de inventario. '
        'No es un paquete instalable: no cambia bloque, recorrido, puesta en juego ni botín.\n').encode()
    with ZipFile(out,'x') as z:
        for key,value in sorted(outputs.items()):safe_add(z,key,value)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for group in ARCHIVES: p.add_argument('--'+group,type=Path,required=True)
    for group in PLATES: p.add_argument('--'+group+'-sheet',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    assemble({k:getattr(a,k) for k in ARCHIVES},{k:getattr(a,k+'_sheet') for k in PLATES},a.out)
