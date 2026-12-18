"""Exact fifth archived-item art handoff; wayfinding badges count separately."""
from argparse import ArgumentParser
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from assemble_archived_sprite_wave import args,pin
from assemble_archived_sprite_wave_two import FIRST,digest,verify_img
from assemble_archived_sprite_wave_three import SECOND,previous,retained_art
from assemble_archived_sprite_wave_four import THIRD
from inventory_material_sprites import safe_add

FOURTH='780cfa242732f6245ea745c1cd5fe51a0b9c7fa44220da16f275e437ab9c431e'
WAY='c2824b38da0aabe3b5eec0fb445a824236b0c946d85674dcb17f3851e18b845e'
WAY_SHEET='ff1eda4bdd328799d17a340e77727b8d124af78e0676b2873818bdddf47e403f'
SOURCES={
    'dark-wet':('1b543234656c659350472e2803a41ec7c4dbbf441803c0e7f428535e4a7563b4',
        (22,171,172,361,362,411,412,571,572),'forest',
        '7fcde74993bc9883ec01814b056698d01c5ba7c52b6b9d34a3301007eac907bb'),
    'aviary':('413b49b3c047f94fa58493a6247fc08bd623aa466f2635dcdea2e2d0b417194d',
        (131,132,401,402,403,421,422,701,702,703),'metal','Aviary-Drops'),
    'fairy-steel':('3ce0b7bbb91a26cf3ff79ea6d8b8d0bc0ab67bb6f3fc9601da1e914afffc6f53',
        (101,102,431,432,433,522,523,531,532,533),'metal','Fairy-Steel-Drops'),
    'meadow':('6212c8e30ba0de4a38f0287bf3abb253656b20bd5ede5d32bacd448b923a6610',
        (122,123,561,562,581,582,621,622,623),'forest',
        '6d26dd08fdad06546bad7daa9e5f2d71697175167590f1227993bdfa310c7909'),
}
SHEETS={'dark-wet','meadow'}


def older_reviews(paths):
    used,baseline,inventory=previous(*paths[:2])
    for path,sha,count in zip(paths[2:],(THIRD,FOURTH),(38,43),strict=True):
        with ZipFile(BytesIO(pin(path,sha))) as z:
            manifest=json.loads(z.read('Indice.json'))
        identities={r['historical_cmd'] for r in manifest['items']}
        if len(identities)!=count or used&identities or manifest['cumulative_reviewed_states']!=baseline+count:
            raise ValueError('unexpected earlier archive record')
        used.update(identities);baseline+=count
    return used,baseline,inventory


def wayfinding(parts,source,plate):
    with ZipFile(BytesIO(pin(source,WAY))) as z:
        document=json.loads(z.read('Proof.json'))
        if document['badge_count']!=6 or document['runtime_mounted'] or document['scope']!='wayfinding not inventory':
            raise ValueError('wrong badge semantics')
        for key,item in document['items'].items():
            for n in (16,32):
                path=f'Badges{n}/{key}.png'
                pixel=z.read(path);verify_img(pixel,size=n)
                if digest(pixel)!=item['redraw'][path]: raise ValueError('badge pixel mismatch')
                parts[f'Insignias/{key}/{n}px.png']=pixel
        parts['Insignias/Prueba.json']=z.read('Proof.json')
    raw=pin(plate,WAY_SHEET);verify_img(raw)
    parts['Laminas/insignias-mazmorras.png']=raw


def assemble(priors,batches,sheets,badges,badge_sheet,out):
    if set(batches)!=SOURCES.keys() or set(sheets)!=SHEETS:
        raise ValueError('unexpected sprite sources')
    used,count,maximum=older_reviews(priors)
    contents={};added=[]
    for group,(sha,ids,style,plate) in SOURCES.items():
        with ZipFile(BytesIO(pin(batches[group],sha))) as z:
            for code in ids:
                cmd,label,imgs=retained_art(z,style,plate,code)
                if cmd in used: raise ValueError('duplicate historical artwork')
                used.add(cmd)
                row=dict(historical_cmd=cmd,label=label,native_sizes=[16,32],files={})
                for n,png in imgs.items():
                    name=f'Sprites/{cmd}/{n}px.png'
                    row['files'][name]=digest(png);contents[name]=png
                added.append(row)
            if group in SHEETS:
                raw=pin(sheets[group],plate);verify_img(raw);contents[f'Laminas/{group}.png']=raw
            else:
                for shade in ('Dark','Light'):
                    raw=z.read(f'{plate}-Before-After-{shade}.png');verify_img(raw)
                    contents[f'Laminas/{group}-{shade.lower()}.png']=raw
    wayfinding(contents,badges,badge_sheet)
    n=len(added);current=count+n
    manifest=dict(scope='archived visual review only',fifth_wave_states=n,cumulative_reviewed_states=current,
                  total_archived_states=maximum,remaining_archived_states=maximum-current,
                  additional_wayfinding_states=6,total_wayfinding_scope=23,runtime_mounted=False,
                  previous_sha256=[FIRST,SECOND,THIRD,FOURTH],items=sorted(added,key=lambda x:x['historical_cmd']))
    contents['Indice.json']=json.dumps(manifest,indent=2,ensure_ascii=False).encode()+b'\n'
    contents['LEEME-es.txt']=(f'ORIGINS / Quinta tanda de sprites históricos\n\n'
        f'{n} ítems en esta tanda. Acumulado: {current} de {maximum}; faltan {maximum-current}.\n'
        'Incluye seis insignias de mazmorra en una carpeta separada. No son objetos ni cuentan dentro de los 299.\n'
        'El ZIP no se instala. No cambia modelos, recompensas, spawns ni mecánicas.\n').encode()
    with ZipFile(out,'x') as z:
        for name,raw in sorted(contents.items()):safe_add(z,name,raw)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('first','second','third','fourth','badges','badge-sheet','output'):
        p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--archive',action='append',required=True)
    p.add_argument('--sheet',action='append',required=True)
    a=p.parse_args()
    assemble((a.first,a.second,a.third,a.fourth),args(a.archive),args(a.sheet),a.badges,a.badge_sheet,a.output)
