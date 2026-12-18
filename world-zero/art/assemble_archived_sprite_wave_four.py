"""Build the fourth private sprite plate and source handoff."""
from argparse import ArgumentParser
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from assemble_archived_sprite_wave import args,pin
from assemble_archived_sprite_wave_two import FIRST,digest,verify_img
from assemble_archived_sprite_wave_three import SECOND,previous,retained_art
from inventory_material_sprites import safe_add

THIRD='522179bd77d6c6014594881e32cee7d50fae4080e1c6063b0a5c0d2f9f0bc6e0'
SOURCES={
    'frost':('157138218ecc915d481491d179fe5715091ca51ba9c790e6f3fcb10b33f0b177',
             (312,313,331,332,341,342,343,711,712),'forest',
             '4b1620c42f0b13833b8ce627fa7e3154de8a9a8dbc390bcaf8b8cfe8667ab75d'),
    'road':('343b530fa815570c063f3c4dcc84197629085531dc0acff961dc42166df3b4e8',
            (4110,4111,4112,4160,4161,4162,4210,4211,4212),'metal','Road-Workshop'),
    'storm':('7194cd107c04034f10a73a9ffa03eb6fa79a727334010cfa3c16b683db9ecd72',
             (511,512,513,541,542,543,631,632,633),'metal','Storm-Drops'),
    'spectral':('814a75c67c3528bf68a7d0a2ae642451e7b02844a257ce0a4a6d63e07e4f03c6',
                (441,442,461,462,463,641,642,643,651),'forest',
                'b8de966ececfb937e668004a4ffb3638d6e5f477468e64a748df8b4638ed3600'),
    'field-care':('56be596994423f3d22efd723764cc15b12076489f8d1b7f1b2aaecfdd0b2c5e4',
                  (4005,4200,4201,4202,4220,4221,4222),'field-care',
                  '219e99a95899dac97734406e5c4bb48efc9156463be8cc62dbb5913d47199701'),
}
EXTERNAL={'frost','field-care','spectral'}


def fields(z,code):
    doc=json.loads(z.read('Proof.json'))
    if doc['mountable'] or doc['runtime_changed']:
        raise ValueError('protected registry is not a review')
    row=doc['items'][str(code)]
    if row['cmd']!=430000+code:
        raise ValueError('historical owner mismatch')
    images={}
    for n in (16,32):
        path=f'Native{n}/{code}.png'
        data=z.read(path)
        if digest(data)!=row['sprites'][path]:raise ValueError('sprite file digest mismatch')
        verify_img(data,size=n)
        images[n]=data
    return row['cmd'],row['review_label'],images


def assemble(first,second,third,batches,sheets,out):
    if set(batches)!=SOURCES.keys() or set(sheets)!=EXTERNAL:
        raise ValueError('unexpected batch or source sheet')
    used, count, maximum=previous(first,second)
    with ZipFile(BytesIO(pin(third,THIRD))) as z:
        p=json.loads(z.read('Indice.json'))
    lineage={item['historical_cmd'] for item in p['items']}
    if len(lineage)!=38 or p['cumulative_reviewed_states']!=count+38 or used&lineage:
        raise ValueError('unrecognized prior ownership or coverage')
    used.update(lineage)
    count+=38
    entries=[]; payload={}
    for group,(source,codes,kind,style) in SOURCES.items():
        with ZipFile(BytesIO(pin(batches[group],source))) as z:
            for code in codes:
                cmd,label,imgs=fields(z,code) if kind=='field-care' else retained_art(z,kind,style,code)
                if cmd in used: raise ValueError('duplicate sprite ownership')
                used.add(cmd)
                entry=dict(historical_cmd=cmd,label=label,native_sizes=[16,32],files={})
                for n,raw in imgs.items():
                    name=f'Sprites/{cmd}/{n}px.png'
                    entry['files'][name]=digest(raw)
                    payload[name]=raw
                entries.append(entry)
            if group in EXTERNAL:
                sheet=pin(sheets[group],style)
                verify_img(sheet)
                payload[f'Laminas/{group}.png']=sheet
            else:
                for m in ('Dark','Light'):
                    sheet=z.read(f'{style}-Before-After-{m}.png')
                    verify_img(sheet)
                    payload[f'Laminas/{group}-{m.lower()}.png']=sheet
    n=len(entries)
    end=n+count
    report=dict(scope='archived visual review only',fourth_wave_states=n,cumulative_reviewed_states=end,
                total_archived_states=maximum,remaining_archived_states=maximum-end,runtime_mounted=False,
                previous_sha256=[FIRST,SECOND,THIRD],items=sorted(entries,key=lambda e:e['historical_cmd']))
    payload['Indice.json']=json.dumps(report,indent=2,ensure_ascii=False).encode()+b'\n'
    payload['LEEME-es.txt']=(
        f'ORIGINS / Cuarta tanda de redibujo histórico\n\n{n} redibujos nuevos. Acumulado: {end} de {maximum}. '
        f'Quedan {maximum-end} estados.\nLas láminas comparan los originales a escala real. Los PNG de 16 y 32 '
        f'son dibujos independientes. El ZIP no se instala ni altera el mundo o el inventario.\n').encode()
    with ZipFile(out,'x') as z:
        for k,raw in sorted(payload.items()):safe_add(z,k,raw)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('first','second','third','output'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--archive',action='append',required=True)
    p.add_argument('--sheet',action='append',required=True)
    a=p.parse_args()
    assemble(a.first,a.second,a.third,args(a.archive),args(a.sheet),a.output)
