"""Deterministic terrain-derived cartography for the clean-room World Zero atlas."""
from base64 import b64encode
from pathlib import Path
import argparse
import json

PALETTE = {
    'stone':'81868a','dirt':'927658','grass_block':'718957','tuff':'777c76','andesite':'959792',
    'red_sandstone':'af7451','terracotta':'ac6958','granite':'ad8463','dripstone_block':'ba9871',
    'water':'608c91','gravel':'aaab93','mud':'7a6d53','coarse_dirt':'a08865','podzol':'687858',
    'reeds':'93964f','sugar_cane':'93964f','short_grass':'8ba26b','fern':'718c62',
    'spruce_log':'6b5947','stripped_spruce_log':'90734c','spruce_leaves':'405c4b',
    'spruce_planks':'a08459','spruce_fence':'8c734f','dark_oak_planks':'564934',
    'lantern':'e8c680','copper_block':'6b9283','weathered_copper':'789793',
    'oxidized_copper':'627e73','mossy_cobblestone':'828c6c','moss_block':'7d9460',
    'cobblestone':'81837c','calcite':'c5bca3','polished_andesite':'93938a',
    'deepslate_tiles':'626d6c','barrel':'8c7752','stone_bricks':'a6a89c','tuff_bricks':'95988c',
    'crafting_table':'a48958','spruce_slab':'8e7552','light_gray_stained_glass':'bdc5bd',
}
MARKERS = {
    'guide': ('landmarks','Construido · interacción en el visor','Puesto del relevo. Recibe y cierra el encargo del cauce.'),
    'junction': ('landmarks','Construido','Ramificación entre el carrizal de ribera y la senda alta del Diente Rojo.'),
    'ford': ('landmarks','Construido','Puente norte que cruza el cauce. Conecta ambas orillas antes de abrir el retorno.'),
    'watch': ('landmarks','Construido','Formación mineral partida que corona la senda alta.'),
    'reedbed': ('resources','Observación · no extraíble','Juncal de la terraza húmeda. Solo observación en el prototipo; sin nodo, recompensa ni profesión.'),
    'survey': ('landmarks','Construido · interacción en el visor','Marcas de crecida a las que se llega desde el puente.'),
    'return': ('landmarks','Condicional · cerrado al inicio','El contrapeso del visor baja una pasarela. Frente al trayecto inicial, la prueba geométrica reduce 20 pasos entre la galería y el refugio.'),
}
ROUTES = {
    'refuge':('Refugio y cruce','principal'),'river':('Ribera baja','ribera'),
    'ridge':('Senda del Diente Rojo','alta'),'east':('Cruce y aforo','principal'),
    'east_return':('Ribera oriental de regreso','vuelta'),'west_return':('Vuelta al refugio','vuelta'),
}
REALMS = [
    {'name':'Articuno','region':'Valle glacial / fiordo','color':'#769da9','dungeons':[
        [3,'Desagüe de la Morrena','Captación abandonada: lee huellas de crecida y abre un pasaje seco.'],
        [6,'Astillero del Valle Colgado','Antigua infraestructura de izado en un tributario colgado.'],
        [10,'Cámara de la Lengua Fría','Resonancias y refugios de hielo antes del guardián.'],
    ]},
    {'name':'Zapdos','region':'Piedemonte / río trenzado','color':'#7b9570','dungeons':[
        [3,'Sector de aforo de Zapdos','Inspiración provisional en Quebrada Ciega. No se ha asignado la muestra a una facción concreta.'],
        [6,'Archivo de las Bobinas','Distribución de carga en el antiguo archivo del escarpe.'],
        [10,'Nido del Trueno Hueco','Cubiertas y resguardo entre pulsos en un frente expuesto.'],
    ]},
    {'name':'Moltres','region':'Caldera / salina','color':'#ba8d65','dungeons':[
        [3,'Tiro de los Caldereros','Ventilación y ventanas frías bajo la galería del horno.'],
        [6,'Salina de las Balanzas','Carga y rutas firmes en antiguas rampas de evaporación.'],
        [10,'Vena del Horno','Ritmo de presión y refugios bajo el borde de caldera.'],
    ]},
]
COORD_NOTE = 'Coordenadas de la muestra; no son las de los reinos futuros.'

def encode(values):
    return b64encode(bytes(values)).decode('ascii')

def atlas(layout, content=None):
    w,d=layout['width'],layout['depth']
    baseline = {(x,z):tuple(c) for z,row in enumerate(layout['terrain']) for x,c in enumerate(row)}
    overlays={}
    for x,y,z,m in layout['blocks']:
        overlays.setdefault((x,z),{})[y]=m
    materials=list(PALETTE)
    material_ids={m:i for i,m in enumerate(materials)}
    ids=[]; relief=[]; heights=[]
    for z in range(d):
        for x in range(w):
            ground,surface,water=baseline[x,z]
            column=overlays.get((x,z),{})
            for y in range(max(ground,water or ground,max(column,default=ground)),layout['base_y']-1,-1):
                m=column[y] if y in column else surface if y==ground else 'stone' if y<ground else 'water' if water is not None and y<=water else 'air'
                if m!='air':
                    if m not in material_ids:
                        material_ids[m]=len(materials)
                        materials.append(m)
                    ids.append(material_ids[m]);relief.append(y);heights.append(ground);break
            else: raise ValueError(f'No surface in column {(x,z)}')
    authored_y={(x,z):h for route in layout['routes'].values() for x,z,h in route}
    unlocked_y={(x,z):y for x,y,z,m in layout['return_deck'] if m=='spruce_planks'}
    markers=[]
    content=content or layout.get('content') or {}
    entrance=next((q for q in content.get('pois',[]) if q['id']=='boca_galeria_servicio'),None)
    for key,site in layout['sites'].items():
        if key=='lever':continue  # Internal interaction; the public destination is the entrance.
        layer,status,desc=MARKERS.get(key,('landmarks','Atlas de geometría · sin ficha','Hito construido sin ficha editorial.'))
        point=(site['x'],site['z'])
        support=unlocked_y.get(point) if key=='return' else authored_y.get(point)
        if support is None:support=relief[site['z']*w+site['x']] if key=='ford' else baseline[point][0]
        markers.append(dict(id=key,name=site['name'],x=site['x'],z=site['z'],layer=layer,status=status,desc=desc,
                            y=support+1,yRole='pies condicional' if key=='return' else 'pies'))
    markers.append(dict(id='spawn',name='Inicio del recorrido',x=layout['spawn'][0],z=layout['spawn'][1],
                        y=layout['spawn_y'],yRole='pies',layer='landmarks',status='Construido',
                        desc='Punto de partida de la prueba. La coordenada Y indica los pies del jugador.'))
    ex,ez,ey=entrance['anchor'] if entrance else (89,42,authored_y.get((89,42),57))
    markers.append(dict(id='boca_galeria_servicio',name='Boca de la galería de servicio',x=ex,z=ez,y=ey+1,yRole='pies',layer='dungeons',
                        status='Prototipo de galería · no mazmorra completa',
                        desc='Entrada en la ladera oriental, después del medidor. El contrapeso está dentro; esta marca indica por dónde se entra. No hay combate ni jefe.'))
    known={m['id'] for m in markers}|{'lever','contrapeso'}
    for tag,layer in [('hunts','hunts'),('resource_patches','resources'),('pois','landmarks')]:
        for q in content.get(tag,[]):
            key=q.get('id')
            if not key or key in known or q.get('terrain_site') in known:continue
            x,z,y=q['anchor']
            if type(x) is not int or type(z) is not int or not(0<=x<w and 0<=z<d):raise ValueError(f'Atlas marker outside authored sector: {key}')
            mode=q.get('status','planned_only')
            draft=mode not in ('built_geometry','browser_prototype')
            if layer in ('hunts','resources'):draft=True
            known.add(key)
            markers.append(dict(id=key,name=q.get('label') or q['name'],x=x,z=z,y=y,yRole='suelo de referencia',layer=layer,draft=draft,
                                status='Propuesta · no activa' if draft else 'Referencia del prototipo',
                                desc=q.get('desc') or q.get('description') or 'Punto candidato del diseño de contenido; no es un encuentro ni un recurso disponible.'))
    routes=[]
    for k,points in layout['routes'].items():
        label,kind=ROUTES[k]
        routes.append(dict(id=k,label=label,kind=kind,points=[[x,z] for x,z,y in points]))
    # The only straight connectors are extracted from the actual built/tested decks.
    public=[[x,z] for x,y,z,m in layout['blocks'] if m=='spruce_planks' and z==layout['sites']['ford']['z'] and y==relief[z*w+x]]
    private=[[x,z] for x,y,z,m in layout['return_deck'] if z==layout['sites']['return']['z'] and m=='spruce_planks']
    for k,pts,style,label in [('bridge',public,'principal','Puente del norte'),('return',private,'cerrado','Pasarela condicionada')]:
        if pts:
            routes.append(dict(id=k,label=label,kind=style,points=sorted(pts)))
    return dict(title=layout['title'],width=w,depth=d,materials=materials,
                palette=[PALETTE.get(m,'807b6b') for m in materials],
                surface=encode(ids),relief=encode(relief),ground=encode(heights),
                markers=markers,routes=routes,roadmap=REALMS,coordNote=COORD_NOTE)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--geometry',type=Path)
    ap.add_argument('--content',type=Path)
    ap.add_argument('--source-ref',default='60be45099c46cc8125f817427e84147ce931d777')
    ap.add_argument('--output',type=Path,default=Path(__file__).with_name('preview')/'ORIGINS-Atlas.html')
    args=ap.parse_args()
    if args.geometry: layout=json.loads(args.geometry.read_text(encoding='utf8'))
    else:
        from world import build
        layout=build()
    content=json.loads(args.content.read_text(encoding='utf8')) if args.content else None
    data=atlas(layout,content)
    data['sourceRef']=args.source_ref
    payload=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    html=Path(__file__).with_name('atlas.html').read_text(encoding='utf8').replace('/* ATLAS_DATA */',payload)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(html,encoding='utf8')
    print(args.output)

if __name__=='__main__': main()
