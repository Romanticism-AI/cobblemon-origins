"""Verify final 46 redraws and make all 299 archive states inspectable in one ZIP."""
from argparse import ArgumentParser
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from assemble_archived_sprite_wave import args,pin
from assemble_archived_sprite_wave_two import FIRST,digest,verify_img
from assemble_archived_sprite_wave_three import SECOND,retained_art
from assemble_archived_sprite_wave_four import THIRD
from assemble_archived_sprite_wave_five import FOURTH,older_reviews
from assemble_archived_sprite_last_waves import (
 CATALOG,FIFTH,collect,emit,prior,validate_corpus,
)
from inventory_material_sprites import safe_add

SIXTH='0944f7c781db20862558e1ae1db41c19b7183167dd5a7af4dd7359e926915c92'
DRAGON='831584d37b2dd6e344a0c4457e6402d2678a5125a4087f59f7acb5f035c6d061'
RANKED='b55d891e8d678ff888ac7cbff24e9c422c7674ca423972f654156045ac35e1ab'
RANKED_PLATES={
 'Combat-Static':'38123144bd69472631ab87e2c0506a8725699c40764fba96340fb85c6621c426',
 'Ember-Horizon':'aa04446762156129e4eff40ed611c7adb3d569221ced4b45198182241744088b',
 'Polar':'cbf2d6b7e3e294647eda620cb3fae87594856d5747c9b48eea77e98bde211729',
}
LAST={
 'dragon':(DRAGON,(731,732,733,771,772,773,791,792,793,801,802,803,811,812,813,851,852,853),
           'metal','Dragon-Reptile'),
 'materials':('f91f46a60de5105f64ae59b22b502419d167ed32e536b3d8495f2559c261c1a1',
           (152,233,271,652,653,661,662,663,692,713,901,902,903),'cell',
           'cc98f93decf8e4a57bb2454378b3efdaa48aa19591ad554d92b9df0e8c48930d'),
}
RANKED_IDS=(111,112,113,141,142,321,322,323,351,352,601,602,603,611,612)
PREVIOUS=(FIRST,SECOND,THIRD,FOURTH,FIFTH,SIXTH)


def final_wave(paths,catalog,inputs,material_sheet,ranked_sheets,out):
    used,total,scope=older_reviews(paths[:4])
    used,total=prior(paths[4],FIFTH,used,total,38)
    used,total=prior(paths[5],SIXTH,used,total,59)
    if set(inputs)!=LAST.keys()|{'ranked'} or set(ranked_sheets)!=RANKED_PLATES.keys():
        raise ValueError('unexpected final inputs')
    rows,files=collect(used,LAST,{'materials'},{k:inputs[k] for k in LAST},{'materials':material_sheet})
    with ZipFile(BytesIO(pin(inputs['ranked'],RANKED))) as z:
        for code in RANKED_IDS:
            cmd,label,art=retained_art(z,'forest','',code)
            if cmd in used:
                raise ValueError('duplicated final-ranked ID')
            used.add(cmd)
            row={'historical_cmd':cmd,'label':label,'native_sizes':[16,32],'files':{}}
            for n,raw in sorted(art.items()):
                path=f'Sprites/{cmd}/{n}px.png'
                files[path]=raw;row['files'][path]=digest(raw)
            rows.append(row)
    for name,sha in RANKED_PLATES.items():
        raw=pin(ranked_sheets[name],sha);verify_img(raw)
        files[f'Laminas/ranked-{name}.png']=raw
    remaining=validate_corpus(catalog,used,total+len(rows),complete=True)
    emit(files,rows,total,remaining,scope,out,7)


def all_art(paths,catalog,final,out):
    legacy=json.loads(pin(catalog,CATALOG))
    wanted={int(r['cmd']):r for r in legacy['items'].values()}
    merged={};materials=set();gear=set();index=[]
    for i,path in enumerate([*paths,final],1):
        zdata=pin(path,PREVIOUS[i-1]) if i<=6 else path.read_bytes()
        with ZipFile(BytesIO(zdata)) as z:
            doc=json.loads(z.read('Indice.json'))
            if doc['runtime_mounted'] or doc['total_archived_states']!=299:
                raise ValueError('expected only historic original sprite review')
            if i==7 and (doc['cumulative_reviewed_states'],doc['remaining_archived_states'])!=(299,0):
                raise ValueError('final wave does not exhaust census')
            for row in doc['items']:
                cmd=row['historical_cmd']
                if row.get('kind')=='equipment':
                    state=row['variant']
                    old_gear=legacy['gear'][str(cmd)]
                    if (cmd,state) in gear:raise ValueError('repeated equipment state')
                    gear.add((cmd,state))
                    src='Equipo/'+Path(row['sprite']).name
                    data=z.read(src)
                    verify_img(data,size=32)
                    dest=f'Equipo/{cmd}/{state}.png'
                    merged[dest]=data
                    index.append({'cmd':cmd,'kind':'equipment','state':state,
                        'old_name':old_gear['name'],'review_label':row['label'],'edition':i,
                        'images':{dest:digest(data)}})
                    continue
                if cmd not in wanted or cmd in materials:raise ValueError('wrong or repeated historic material ID')
                materials.add(cmd)
                entry=wanted[cmd]
                imgs={}
                for n in (16,32):
                    src=f'Materiales/{cmd}/{n}px.png' if i==1 else f'Sprites/{cmd}/{n}px.png'
                    data=z.read(src)
                    verify_img(data,size=n)
                    if i>1 and row['files'][src]!=digest(data):
                        raise ValueError('unmatched reviewed image bytes')
                    merged[f'Sprites/{cmd}/{n}px.png']=data
                    imgs[f'Sprites/{cmd}/{n}px.png']=digest(data)
                index.append({'cmd':cmd,'old_name':entry['name'],'catalog_kind':entry['kind'],
                    'retained_species':entry.get('species'),'review_label':row['label'],
                    'old_shape':entry['shape'],'edition':i,'images':imgs})
            for name in z.namelist():
                if name.startswith('Laminas/') and name.endswith('.png') and 'insignias' not in name:
                    raw=z.read(name);verify_img(raw);merged[f'Laminas/Tanda-{i}/'+Path(name).name]=raw
    required={(int(c),'idle') for c in legacy['gear']}|{(421803,'block'),
          (421807,'pull0'),(421807,'pull1'),(421807,'pull2')}
    if materials!=wanted.keys() or gear!=required or len(index)!=299:
        raise ValueError('the original exact visual inventory is not fully covered')
    merged['Indice-Completo.json']=json.dumps(dict(
        scope='archived visual redesign, no active releases or runtime authority',states=299,
        archived_regular_materials_and_drops=283, archived_gear_states=16,
        archived_distinct_gear_drawings=15, runtime_mounted=False,
        items=sorted(index,key=lambda x:(x['cmd'],x.get('state','')))),
        indent=2,ensure_ascii=False).encode()+b'\n'
    merged['LEEME-es.txt']=(
        'ORIGINS / Archivo completo de redibujo de inventario histórico\n\n'
        '299 estados: 283 materiales o drops con versiones 16/32 y 16 estados de equipo (15 dibujos, '
        'porque Rompeolas comparte el gráfico entre reposo y bloqueo).\n'
        'Cada ID antiguo tiene su sprite, nombre y láminas del antes/después. Las 23 insignias y el '
        'conjunto de 31 estados actuales se rehicieron en entregas separadas y no se suman aquí.\n'
        'Esto no es una instalación, un paquete de recursos activo ni una alfa jugable. No modifica estados '
        'de equipo, ítems, crafteos, spawns o recompensas.\n').encode()
    with ZipFile(out,'x') as z:
        for name,raw in sorted(merged.items()):safe_add(z,name,raw)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--prior',action='append',required=True,type=Path)
    for key in ('catalog','material-sheet','final','complete'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--archive',action='append',required=True)
    p.add_argument('--ranked-sheet',action='append',required=True)
    a=p.parse_args()
    if len(a.prior)!=6:p.error('six exact prior review ZIPs required')
    final_wave(a.prior,a.catalog,args(a.archive),a.material_sheet,args(a.ranked_sheet),a.final)
    all_art(a.prior,a.catalog,a.final,a.complete)
