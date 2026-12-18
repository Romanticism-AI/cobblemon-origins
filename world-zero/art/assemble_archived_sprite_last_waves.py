"""Assemble the last review waves and verify against the exact legacy census."""
from argparse import ArgumentParser
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from assemble_archived_sprite_wave import args,pin
from assemble_archived_sprite_wave_two import verify_img,digest
from assemble_archived_sprite_wave_three import retained_art
from assemble_archived_sprite_wave_five import older_reviews
from inventory_material_sprites import safe_add

FIFTH='9d1661fc7ff8f2614a12b5f4dfbaed906840f075747c3e7e5fc6127d3789d2bb'
CATALOG='9f4efb71eee187c6d3c4e51e256f48434ee4fd1cdc73fac57f07f704cea19d4e'
SIX_SOURCES={
 'hoof':('101002ce500ecaa23c57158cd29679b95354831b4316674d1509c1140a725dfe',
         (181,182,281,282,292,551,552,721,722,723,761,762),'forest',
         '83e4469180d94ae072fc60a8010e398cbdc0e424410c5a289353aad961a10285'),
 'magma':('da0bbdd428da4be84f63db57336f401c9ba10283fd3631384b397f89e23098b2',
          (191,192,193,751,752,753,831,832,833,861,862,863),'metal','Magma-Drops'),
 'grove':('6abe8d0265ec1067b19afd376eb6562a7fa64f6d06a2b2d2f9050e25264a0993',
          (591,592,593,671,672,673,681,682,683,741,742,743),'metal','Grove-Drops'),
 'cave':('c3cc7e0b4f4041f53f58f6c2cfce37b0784f94dff32737630aa7ba33b48a8569',
         (72,371,372,451,452,453,491,492,781,782,783,872),'forest',
         '7ff1cf62555987c1ddce415711c3411114f4f382a2b45c065c9750eb2bd3b54b'),
 'celestial':('940abae0adec1f3e4afd6fb56e59d0b538b51cc39f301845e0a214a7ccf15f7a',
          (51,52,91,92,93,201,471,472,473,481,482),'cell',
          'ba1211d1145a6a6ed7bcf42b950933b848b073dd3df9f30230878a29a87e4db1'),
}
SIX_SHEETS={'hoof','cave','celestial'}


def prior(path,sha,used,count,expected):
    with ZipFile(BytesIO(pin(path,sha))) as z:
        doc=json.loads(z.read('Indice.json'))
    ids={r['historical_cmd'] for r in doc['items']}
    if expected!=len(ids) or used&ids or doc['cumulative_reviewed_states']!=count+expected:
        raise ValueError('prior review lineage mismatch')
    return used|ids,count+expected


def old_export(z,code):
    proof=json.loads(z.read('Proof.json'))
    if proof['mountable'] or proof['gameplay_authority'] or proof['scope']!='archived sprites only':
        raise ValueError('unexpected active art')
    row=proof['items'][str(code)]
    if row['cmd']!=430000+code:raise ValueError('unexpected original ID')
    art={}
    for n in (16,32):
        key=f'Draw{n}/{code}.png';r=z.read(key)
        if row['sprite'][key]!=digest(r):raise ValueError('bad authored art hash')
        verify_img(r,size=n);art[n]=r
    return row['cmd'],row['label'],art


def collect(used,sources,external,inputs,sheets):
    if set(inputs)!=sources.keys() or set(sheets)!=external:
        raise ValueError('unexpected archive or sheet input keys')
    docs=[];assets={}
    for group,(sha,ids,style,plate) in sources.items():
        with ZipFile(BytesIO(pin(inputs[group],sha))) as z:
            for code in ids:
                cmd,label,images=old_export(z,code) if style=='cell' else retained_art(z,style,plate,code)
                if cmd in used:raise ValueError('duplicate reviewed historical identity')
                used.add(cmd)
                row={'historical_cmd':cmd,'label':label,'native_sizes':[16,32],'files':{}}
                for n,raw in sorted(images.items()):
                    filename=f'Sprites/{cmd}/{n}px.png'
                    assets[filename]=raw;row['files'][filename]=digest(raw)
                docs.append(row)
            if group in external:
                raw=pin(sheets[group],plate);verify_img(raw);assets[f'Laminas/{group}.png']=raw
            else:
                for mode in ('Dark','Light'):
                    raw=z.read(f'{plate}-Before-After-{mode}.png')
                    verify_img(raw);assets[f'Laminas/{group}-{mode.lower()}.png']=raw
    return docs,assets


def validate_corpus(catalog,seen,count,complete=False):
    data=json.loads(pin(catalog,CATALOG))
    items={int(v['cmd']) for v in data['items'].values()}
    gear={int(k) for k in data['gear']}
    if len(items)!=283 or len(gear)!=12 or items&gear:
        raise ValueError('bad archive scope')
    if seen - (items|gear) or gear - seen or len(seen&items)+16!=count:
        raise ValueError('fixed archive owner counts changed')
    missing=sorted(items-seen)
    if complete and (missing or count!=299):
        raise ValueError('final archive is missing reviewed inventory variants')
    return missing


def sixth(paths,catalog,archives,sheets,out):
    seen,count,total=older_reviews(paths[:4])
    seen,count=prior(paths[4],FIFTH,seen,count,38)
    rows,files=collect(seen,SIX_SOURCES,SIX_SHEETS,archives,sheets)
    emit(files,rows,count,validate_corpus(catalog,seen,count+len(rows)),total,out,6)


def emit(files,rows,count,remaining,total,out,wave):
    current=count+len(rows)
    report=dict(scope='archived visual review only',wave_number=wave,new_reviewed_states=len(rows),
                total_archived_states=total,cumulative_reviewed_states=current,remaining_archived_states=len(remaining),
                remaining_historical_item_ids=remaining,runtime_mounted=False,
                items=sorted(rows,key=lambda r:r['historical_cmd']))
    files['Indice.json']=json.dumps(report,indent=2,ensure_ascii=False).encode()+b'\n'
    files['LEEME-es.txt']=(f'ORIGINS / Tanda {wave} de sprites históricos\n\n'
        f'{len(rows)} redibujos nuevos, con muestras del antes y después a tamaño real. '
        f'Acumulado: {current} de {total}; faltan {len(remaining)}.\n'
        'No se instala y no altera modelos, registros ni recompensas.\n').encode()
    with ZipFile(out,'x') as z:
        for k,raw in sorted(files.items()):safe_add(z,k,raw)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--prior',action='append',required=True,type=Path)
    for k in ('output','catalog'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--archive',action='append',required=True)
    p.add_argument('--sheet',action='append',required=True)
    a=p.parse_args()
    if len(a.prior)!=5:p.error('need five exact prior review ZIPs')
    sixth(a.prior,a.catalog,args(a.archive),args(a.sheet),a.output)
