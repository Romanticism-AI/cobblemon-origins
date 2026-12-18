"""Third non-mountable sprite handoff, cross-checked against waves one and two."""
from argparse import ArgumentParser
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from PIL import Image
from assemble_archived_sprite_wave import args, pin
from assemble_archived_sprite_wave_two import FIRST, digest, verify_img
from inventory_material_sprites import safe_add

SECOND='f1a5b7c70ab9304a288064f838987a029361939cf4c4f7b38295e054f6e1b4fd'
SOURCES={
    'forest':('7580dcce8fd471e271ec352a29460bbc941dd684513e8c9196a039f9cb74c229',
              (151,153,211,212,213,221,222,231,232,691),
              '374f42db5b253df3499a7fc03ad5b7518cb513bf39aab15057da609b74fd2104'),
    'metal':('7745f13b7933f366cccba719f6845f7c63d268d19e30f55c8fac0c888124990b',
             (4100,4101,4102,4140,4141,4142,4170,4171,4172),'Workshop-Metals'),
    'coast':('e433a7c057538dc15a2ff676329420cd8650bca0faa563e9d8917433f973d7d7',
             (261,262,381,382,383,301,521,821,822),
             '3f370bbd296aefd7a051bacd2a58ee105f1f89304137def9e39a0888e0505216'),
    'garden':('54a6d56c0500a85185e2927272f1aab2e84781b35d9f562e9daf273ab7174db3',
              (881,882,891,892,4150,4151,4152,4230,4231,4232),'Garden-Archive'),
}
EXTERNAL={'forest','coast'}


def retained_art(z, group, scope, code):
    if group in EXTERNAL:
        witness=json.loads(z.read('Identity.json'))
        if witness['changes_active_pack'] or witness['current_issuance_attested']:
            raise ValueError('unexpected active registry')
        item=witness['items'][str(code)]
        cmd=item['cmd']
        label=item['english_review_label']
        art={n:z.read(item[k]) for n,k in ((16,'native16'),(32,'editable32'))}
    else:
        witness=json.loads(z.read(scope+'-Witness.json'))
        if witness['scope']!='archival only, no active items':
            raise ValueError('unexpected active registry')
        item=next(r for r in witness['items'] if r['history']['code']==code)
        cmd=item['history']['cmd']
        label=item['history']['name']
        art={}
        for n,kind in ((16,'native16'),(32,'editable32')):
            p=f'{kind}/{code}.png'
            art[n]=z.read(p)
            if item['art'][p]!={'sha256':digest(art[n]),'size':[n,n]}:
                raise ValueError('sprite bytes or native dimensions mismatch')
    if cmd!=430000+code or not label:
        raise ValueError('historical owner mismatches')
    for n,blob in art.items():
        verify_img(blob,size=n)
    with Image.open(BytesIO(art[16])) as a, Image.open(BytesIO(art[32])) as b:
        if a.tobytes()==b.resize((16,16),Image.Resampling.NEAREST).tobytes():
            raise ValueError('16px artwork equals a resize of 32px artwork')
    return cmd,label,art


def previous(path1,path2):
    refs=[]
    for p,s in ((path1,FIRST),(path2,SECOND)):
        with ZipFile(BytesIO(pin(p,s))) as z:
            refs.append(json.loads(z.read('Indice.json')))
    a,b=refs
    if a['states']!=41 or b['second_wave_states']!=34 or b['first_archive_sha256']!=FIRST:
        raise ValueError('first two review batches changed')
    seen={int(r['historical_cmd']) for r in a['items']}
    other={int(r['historical_cmd']) for r in b['items']}
    if len(seen)!=37 or len(other)!=34 or seen&other:
        raise ValueError('unexpected previous coverage or ownership overlap')
    return seen|other, a['states']+b['second_wave_states'], a['total_archived_states']


def assemble(first,second,batches,sheets,out):
    if set(batches)!=SOURCES.keys() or set(sheets)!=EXTERNAL:
        raise ValueError('unexpected batch or sheet')
    seen,prior,total=previous(first,second)
    contents={}
    items=[]
    for group,(pinzip,codes,scope) in SOURCES.items():
        with ZipFile(BytesIO(pin(batches[group],pinzip))) as z:
            for code in codes:
                cmd,label,art=retained_art(z,group,scope,code)
                if cmd in seen: raise ValueError('duplicate historical ownership')
                seen.add(cmd)
                entry={'historical_cmd':cmd,'label':label,'native_sizes':[16,32],'files':{}}
                for n,raw in art.items():
                    name=f'Sprites/{cmd}/{n}px.png'
                    entry['files'][name]=digest(raw)
                    contents[name]=raw
                items.append(entry)
            for mark,blob in (('old-new',pin(sheets[group],scope)),) if group in EXTERNAL else (
                    (mode.lower(),z.read(f'{scope}-Before-After-{mode}.png')) for mode in ('Dark','Light')):
                verify_img(blob)
                contents[f'Laminas/{group}-{mark}.png']=blob
    n=len(items)
    contents['Indice.json']=json.dumps(dict(scope='archived visual review only',
        third_wave_states=n, cumulative_reviewed_states=prior+n, total_archived_states=total,
        remaining_archived_states=total-prior-n, first_archive_sha256=FIRST, second_archive_sha256=SECOND,
        runtime_mounted=False, items=sorted(items,key=lambda d:d['historical_cmd'])),
        ensure_ascii=False,indent=2).encode()+b'\n'
    contents['LEEME-es.txt']=(
        f'ORIGINS / Tercera tanda del archivo histórico\n\n{n} redibujos nuevos a 16 y 32 píxeles, '
        f'dibujados por separado. Acumulado: {prior+n} de {total} estados, quedan {total-prior-n}.\n'
        f'Las láminas comparan los originales con los candidatos a escala de inventario. '
        f'Este ZIP no es un paquete del juego y no modifica objetos, modelos ni recompensas.\n'
        ).encode()
    with ZipFile(out,'x') as z:
        for p,raw in sorted(contents.items()):
            safe_add(z,p,raw)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('first','second','output'):
        p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--archive',action='append',required=True)
    p.add_argument('--sheet',action='append',required=True)
    a=p.parse_args()
    assemble(a.first,a.second,args(a.archive),args(a.sheet),a.output)
