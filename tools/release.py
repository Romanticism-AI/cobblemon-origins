"""Assemble a fresh save and field references from a closed list of generated files."""
import csv, io, hashlib, zlib, struct
import nbtlib
from collections import Counter
from zipfile import ZipFile,ZIP_DEFLATED
from cosmetics import ROOT,BUILD
from trades import CAT,RECIPES,SPEC,GEAR,describe,skin
from lands import DATA,REALMS,PLACES,NODES,HUB,ALPHAS,BOSSES,BORDER,HUNTS,resonators,bearing,LANDMARKS,seals
from pathlib import Path

world=BUILD/'Tres-Coronas'
release=BUILD/'ORIGINS-0.11.0-alpha.1.zip'
level=nbtlib.load(world/'level.dat')['Data']
assert 'Player' not in level and int(level['GameType'])==2 and int(level['BorderSize'])==BORDER
assert 'file/ORIGINS-Data.zip' in level['DataPacks']['Enabled']
tags=Counter()
uuids=set()
places=set()
def check_region(path,terrain):
    buf=path.read_bytes()
    _,rx,rz,_=path.name.split('.')
    for i in range(1024):
        entry=int.from_bytes(buf[i*4:i*4+4],'big')
        if not entry:
            assert not terrain
            continue
        offset=4096*(entry>>8)
        length,kind=struct.unpack_from('>IB',buf,offset)
        assert kind==2 and length+4<=4096*(entry&255)
        raw=zlib.decompress(buf[offset+5:offset+4+length])
        cx,cz=int(rx)*32+i%32,int(rz)*32+i//32
        if terrain:
            assert b'minecraft:full' in raw
            continue
        chunk=nbtlib.File.parse(io.BytesIO(raw))
        assert tuple(chunk['Position'])==(cx,cz)
        for e in chunk['Entities']:
            uid=tuple(e['UUID'])
            assert uid not in uuids
            uuids.add(uid)
            if 'or.discovery' in e['Tags']:
                d=LANDMARKS[int(e['data']['idx'])]
                x,y,z0=d['pos']
                assert list(e['Pos'])==[x+.5,y+1,z0+.5]
            tags.update(e['Tags'])
            if e['id']=='minecraft:villager':assert 'or.sage' in e['Tags']
            for tag in ('or.hab','or.node'):
                if tag in e['Tags']:
                    a,y,b=e['Pos']
                    places.add((tag,int(a-.5),int(y-1),int(b-.5)))
def csv_text(rows):
    buf=io.StringIO()
    csv.writer(buf,delimiter=';').writerows(rows)
    return buf.getvalue().encode('utf-8-sig')
def address(s):
    return REALMS[s['r']]+' · '+next(d['name'] for d in LANDMARKS if d['site']==s['site'] and d['r']==s['r'])
def xyz(s):
    x,y,z=s['pos']
    return f'{x} / {y+1} / {z}'
fishing=[['Reino y muelle','Flotador X / Y / Z','Grado','Pesca mínima','Tiempo en segundos','Especie','Parte garantizada','Material adicional']]
for d in DATA:
    if 'catch' not in d:continue
    t=d['id']-9
    n=next(n for n,v in SPEC.items() if v['s']==d['catch'])
    fishing.append([address(d),xyz(d),t+1,[0,6,16][t],NODES[d['id']][5],d['catch'],CAT[n]['name'],d['name']])
assert len(fishing)==91
drops=[['Especie','Material especial','Probabilidad en hábitat o rastreo (%)','Skinning','Encuentro','Lugares y coordenadas X Y Z','Referencia de familia']]
for n,d in SPEC.items():
    ref=CAT[n]['ref']
    sites=' | '.join(address(s)+' '+xyz(s) for s in DATA if s['kind']=='home' and s['name']==d['family'])
    drops.append([d['s'],CAT[n]['name'],65,CAT[skin(n)]['name'],'Salvaje' if d['wild'] else 'Rastreo '+str(d['stage']),sites,
        'Diseño ORIGINS' if ref=='-' else 'https://wiki.pokexgames.com/'+ref])
labels=dict(weapon='Arma',armor='Armadura',shield='Escudo',charm='Talismán',ring='Anillo',pendant='Colgante',relic='Reliquia')
equipment=[['Especie','Clase preferente','Pieza','Categoría','Nivel humano','Pieza previa consumida','Materiales de esta etapa','Oficios de los componentes','Modelo']]
names={(g['n'],g['cat']):g['name'] for g in GEAR}
for g in sorted(GEAR,key=lambda v:v['n']):
    n=g['n']
    d=SPEC[n]
    jobs=' + '.join(RECIPES[k]['job'] for k in g['cost'] if k in RECIPES)
    equipment.append([d['s'],d['role'],g['name'],labels[g['cat']],2*d['stage'],names[n-1,g['cat']] if d['stage']>1 else '',
                      describe(g['cost']),jobs,g['model']])
materials=[['Producto','Oficio','Grado','Coste','Comando en el taller']]
for k,c in RECIPES.items():
    materials.append([CAT[k]['name'],c['job'],c['tier'],describe(c['inputs']),'/trigger origins set '+str(k)])
materials.append(['24 flechas','Carpentry',1,describe({4110:1}),'/trigger origins set 118'])
atlas=[['Zona','Tipo','Punto','X','Y','Z','Recurso o especies salvajes','Oficio','Regeneración en segundos','Turno de aparición']]
for s in DATA:
    x,y,z=s['pos']
    t=s['kind']
    res=NODES[s['id']] if t=='node' else None
    atlas.append([address(s),dict(home='Hábitat',site='Lugar',node='Recurso')[t],s['name'],x,y+1,z,
                  res[0] if res else ', '.join(s.get('wild',[])),res[1] if res else '',res[5] if res else '',s.get('phase','')])
atlas.append(['Centro','Lugar',HUB,0,71,0,'Eira · 0 / 71 / -3','Taller · 0 / 71 / 21','',''])
routes=[['Reino','Destino','Descripción','Rumbo desde Tres Alas','Distancia horizontal en línea recta','Coto de caza','Alfa','Resonadores o sellos X / Y / Z']]
for d in DATA:
    if d['kind']!='site':continue
    key,r=d['site'],d['r']
    road,dist=bearing(d)
    alpha,points='',''
    if key in BOSSES:
        j=BOSSES.index(key)
        alpha=ALPHAS[r][j]
        points=' | '.join(xyz(dict(pos=p)) for p in resonators(r,j))
    if d.get('extra')=='vault':points=' | '.join(xyz(dict(pos=p)) for p in seals(d))
    routes.append([REALMS[r],d['name'],d['desc'],road,dist,d['hunt'],alpha,points])
with ZipFile(release,'w',ZIP_DEFLATED,compresslevel=6) as z:
    z.write(ROOT/'README.md','LEEME.md')
    for path in [*sorted((ROOT/'docs').glob('*.md')),*sorted((ROOT/'content').glob('*.tsv'))]:
        z.write(path,path.relative_to(ROOT).as_posix())
    for title,rows in [('Drops',drops),('Pesca',fishing),('Equipo',equipment),('Taller',materials),('Mapa',atlas),('Exploración',routes)]:
        z.writestr('Tablas/'+title+'.csv',csv_text(rows))
    for name in ['ORIGINS-Atlas.html','ORIGINS-Galeria.html','ORIGINS-Tres-Coronas.html','ORIGINS-Blockbench.zip','ORIGINS-Volumen.zip','ORIGINS-Models.zip','ORIGINS-3D.zip']:
        z.write(BUILD/name,name)
    z.writestr('SHA1-3D.txt',hashlib.sha1((BUILD/'ORIGINS-3D.zip').read_bytes()).hexdigest()+'\n')
    z.write(BUILD/'habitats.csv','Tablas/Subbiomas.csv')
    z.write(BUILD/'Continente.png','Mapas/Continente.png')
    for name in REALMS:z.write(BUILD/(name+'.png'),'Mapas/'+name+'.png')
    z.write(world/'level.dat','Tres-Coronas/level.dat')
    for folder in ('region','entities'):
        for rx in range(-4,4):
            for rz in range(-4,4):
                region=world/folder/f'r.{rx}.{rz}.mca'
                check_region(region,folder=='region')
                z.write(region,region.relative_to(BUILD).as_posix())
    z.write(BUILD/'ORIGINS-Data.zip','Tres-Coronas/datapacks/ORIGINS-Data.zip')
    z.write(BUILD/'ORIGINS-Models.zip','Tres-Coronas/resources.zip')
    z.writestr('SHA1-recursos.txt',hashlib.sha1((BUILD/'ORIGINS-Models.zip').read_bytes()).hexdigest()+'\n')
    assert [tags['or.'+t] for t in ('hab','node','sage','shop','arena','egg','res','post','hunt','hub')]==[283,495,1,7,9,3,18,6,24,1]
    assert tags['or.pool']==90
    assert tags['or.discovery']==len(LANDMARKS)==115 and tags['or.day']==tags['or.night']==51
    assert {('or.hab' if d['kind']=='home' else 'or.node',*d['pos']) for d in DATA if d['kind']!='site'}==places
with ZipFile(release) as z:
    assert not z.testzip() and len(set(z.namelist()))==len(z.namelist())
    assert not any(p.endswith(('.jar','.class','.exe','.dat_old')) for p in z.namelist())
print('Verified 65536 chunks,',len(uuids),'distinct entities, all gathering and habitat locations.',release.name,release.stat().st_size)
