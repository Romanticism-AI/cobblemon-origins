"""Territory coordinates, trophic niches, routes and harvest points shared with the atlas."""
import math
from cosmetics import rows
SIZE=3072
HALF=SIZE//2
BORDER=3024
REALMS=['Articuno','Zapdos','Moltres']
CENTER=[(0,-930),(-940,560),(940,560)]
SAGE='Eira'
HUB='Ruina de las Tres Alas'
# Local east / south pairs in each territory. The western and eastern valleys flow along X.
REGIONS={
 'trail':([(0,826),(-506,845),(-506,845)],['Sendero del Abeto','Linde del Roble','Era del Cobre']),
 'brook':([(96,717),(-416,733),(-416,733)],['Arroyo de Agujas','Remanso de los Juncos','Alberca del Alfarero']),
 'pasture':([(-136,621),(-548,551),(-544,557)],['Pastos de la Escarcha','Prados del Alba','Sabana de Ocre']),
 'pass':([(-24,455),(-315,480),(-308,555)],['Paso del Carámbano','Puente del Trueno','Portillo de Cobre']),
 'camp':([(35,95),(-96,100),(76,114)],['Refugio del Abeto','Taller del Pararrayos','Forja de la Acequia']),
 'meadow':([(-211,213),(-144,312),(-36,344)],['Prado de Campanillas','Llanura de la Lana','Pastizal del Mediodía']),
 'wood':([(-465,263),(-390,200),(-372,206)],['Bosque del Velo','Bosque del Relámpago','Palmeral del Viento']),
 'pond':([(425,266),(112,380),(235,276)],['Bahía del Deshielo','Marisma del Junco','Oasis del Cántaro']),
 'mine':([(-410,-80),(-310,-71),(-174,-76)],['Mina del Eco','Mina del Imán','Mina de Sal Roja']),
 'deep':([(-410,-152),(-310,-143),(-174,-148)],['Pozo de Cristal','Galería de Ferrita','Cámara de Halita']),
 'ridge':([(-780,-279),(-575,-286),(-540,-216)],['Morrena Blanca','Cantera de Ámbar','Cañón de los Dientes']),
 'temple':([(500,-170),(335,-134),(400,-208)],['Faro de las Ánimas','Archivo de la Tormenta','Cripta de Ceniza']),
 'orchard':([(585,52),(355,152),(534,104)],['Huertos de la Niebla','Terrazas de Polen','Huertos del Sol']),
 'peak':([(0,-447),(39,-458),(80,-450)],['Corona del Glaciar','Aguja de Tormenta','Boca de la Caldera']),
 'den':([(-840,17),(-580,48),(-562,2)],['Gruta de Pizarra','Cueva de la Bobina','Túnel de Basalto']),
 'grove':([(695,373),(516,432),(555,442)],['Caleta de las Auroras','Lago de la Lluvia','Termas del Espejo']),
 'cliff':([(807,-363),(621,-354),(586,-415)],['Balcón Boreal','Torre del Viento','Cornisa Solar']),
 'estuary':([(1030,125),(790,231),(734,111)],['Fiordo de los Témpanos','Delta del Loto','Laguna de las Sales']),
 'thicket':([(-783,285),(-616,391),(-636,370)],['Pinar de la Lechuza','Bambusal de las Hoces','Jaral de Ceniza']),
 'marsh':([(254,467),(303,601),(402,647)],['Vega de las Nutrias','Ciénaga del Veneno','Cauce de Vapor']),
 'grave':([(907,-90),(673,-58),(701,-176)],['Necrópolis del Vigía','Catacumbas del Cobre','Campos de Escoria']),
 'roost':([(-1196,-303),(-637,-459),(-606,-440)],['Nido del Ventisquero','Tajo de las Golondrinas','Nido de la Falla']),
 'shelf':([(-1212,142),(-657,-118),(-651,-101)],['Banco de los Colmillos','Barranca de los Brazos','Meseta de los Cuernos']),
 'spring':([(1214,-254),(823,-226),(808,-320)],['Laguna de Cristal','Manantial del Ojo','Saladar del Espejismo']),
 'high':([(245,-257),(155,-269),(206,-231)],['Agujas de la Ventisca','Observatorio de Carga','Respiraderos de Azufre']),
 'low':([(-206,-248),(-247,-338),(-293,-352)],['Pedrera del Alud','Patio de las Armaduras','Cantera de Obsidiana']),
 'haven':([(217,89),(133,71),(101,-84)],['Soto de la Campana','Monasterio del Camino','Jardín de Toba']),
 'ford':([(-1077,416),(768,728),(760,716)],['Abra de las Manadas','Vado del Pastor','Acequia de las Flores']),
 'lookout':([(1106,385),(725,540),(754,418)],['Mirador de la Marea','Mirador de la Nube','Mirador del Humo'])}
PLACES=REGIONS
BOSSES=['deep','temple','peak']
ALPHAS=[['Glalie','Chandelure','Mamoswine'],['Aggron','Gengar','Luxray'],['Garganacl','Houndoom','Hydreigon']]
BOSS_NAMES=[['Alfa · '+s for s in batch] for batch in ALPHAS]
HUNTS={'thicket':['hoothoot','scyther','houndour'],'roost':['rufflet','taillow','bagon'],
       'shelf':['swinub','machop','rhyhorn'],'grave':['misdreavus','gastly','houndour'],
       'marsh':['buizel','croagunk','fuecoco'],'high':['vanillite','magnemite','numel'],
       'low':['geodude','aron','larvitar'],'estuary':['spheal','poliwag','lotad']}
# Field routes link landmarks in travel order. The mine ramp is the only access to deep.
LINKS=['trail brook pasture pass meadow camp haven orchard pond marsh pass','pass wood thicket ford',
       'wood meadow','camp mine den thicket','wood den','mine low ridge den shelf roost ridge',
       'low peak high temple grave cliff peak','haven high','camp low','orchard temple cliff spring grave',
       'grave estuary lookout grove pond','estuary orchard','spring estuary','grove marsh','shelf thicket']
WET=('pond','grove','estuary','marsh','brook','spring')
LANDSCAPES={
 'trail':'Borde del asentamiento · herramientas básicas y primer lote de materiales.',
 'brook':'Agua dulce somera y vegetación de ribera. Primer muelle de pesca.',
 'pasture':'Praderas abiertas donde se alimentan pequeños grupos y aves.',
 'pass':'Paso de migración entre el valle central y las tierras altas.',
 'camp':'Refugio de expediciones. Taller público y punto de regreso.',
 'meadow':'Pasto y semillas para pequeñas especies de llanura.',
 'wood':'Dosel cerrado con madera, setas y refugio entre raíces.',
 'pond':'Ensenada protegida. Busca a la fauna junto a las pasarelas.',
 'mine':'Galería apuntalada. Sigue las luces hasta la cámara subterránea.',
 'deep':'Cámara mineral bajo la montaña. Primer desafío de la ruta.',
 'ridge':'Afloramientos expuestos y piedra fracturada en altura.',
 'temple':'Ruinas interiores con dos patios y un altar de invocación.',
 'orchard':'Terrazas irrigadas, frutales y plantas de oficio.',
 'peak':'Último santuario. Los pilares rodean un huevo en letargo.',
 'den':'Abrigo rocoso con galerías cortas y especies de penumbra.',
 'grove':'Orilla resguardada, con aguas profundas junto al embarcadero.',
 'cliff':'Cornisas de nidificación y árboles resistentes al viento.',
 'estuary':'Orilla baja con bancos de peces y grupos que dependen del agua.',
 'thicket':'Sotobosque denso donde la visibilidad es limitada.',
 'marsh':'Humedal. Las presas se congregan entre la ribera y los juncos.',
 'grave':'Ruinas funerarias, losas rotas y sombras entre las columnas.',
 'roost':'Nidos elevados en repisas abiertas, lejos de los caminos principales.',
 'shelf':'Meseta erosionada donde pastan manadas junto a los afloramientos.',
 'spring':'Cuenca aislada de aguas minerales. La pesca exige alejarse del camino.',
 'high':'Cota alta expuesta al clima del reino y a sus especies dominantes.',
 'low':'Desprendimiento rico en vetas y especies de roca.',
 'haven':'Jardín protegido con un pequeño claustro de piedra.',
 'ford':'Cruce fronterizo de caravanas. Taller de campo y ruta entre territorios.',
 'lookout':'Atalaya de los humedales y punto de orientación.'}
# Resource, track, tool (tier I, II, III), active block, dormant block, regeneration in seconds.
NODES=[
 ('Copper','Mining','stone_pickaxe iron_pickaxe diamond_pickaxe','copper_ore','stone',30),
 ('Iron','Mining','stone_pickaxe iron_pickaxe diamond_pickaxe','iron_ore','andesite',48),
 ('Star Quartz','Mining','stone_pickaxe iron_pickaxe diamond_pickaxe','amethyst_block','tuff',75),
 ('Oak','Woodcutting','stone_axe iron_axe diamond_axe','oak_log','stripped_oak_log',35),
 ('Cedar','Woodcutting','stone_axe iron_axe diamond_axe','spruce_log','stripped_spruce_log',55),
 ('Ironwood','Woodcutting','stone_axe iron_axe diamond_axe','dark_oak_log','stripped_dark_oak_log',80),
 ('Flax','Farming','stone_hoe iron_hoe diamond_hoe','fern','short_grass',28),
 ('Sage','Farming','stone_hoe iron_hoe diamond_hoe','azure_bluet','short_grass',40),
 ('Sun Lily','Farming','stone_hoe iron_hoe diamond_hoe','allium','short_grass',65),
 ('Trout','Fishing','fishing_rod fishing_rod fishing_rod','sea_lantern','prismarine',32),
 ('Perch','Fishing','fishing_rod fishing_rod fishing_rod','prismarine_bricks','prismarine',50),
 ('Pearlfish','Fishing','fishing_rod fishing_rod fishing_rod','pearlescent_froglight','prismarine',70)]
SITES=['trail meadow mine den pasture','mine ridge shelf low','deep ridge high','trail meadow wood camp pasture','wood orchard thicket ford','cliff high roost','trail meadow camp wood brook','orchard temple marsh haven','peak cliff spring','brook pond grove marsh','pond grove estuary','grove spring estuary']
PREF={
 'mine':'geodude zubat aron nacli','deep':'onix deino','den':'diglett snorunt joltik dwebble',
 'ridge':'larvitar rhyhorn charmander gible swinub machop sandshrew',
 'wood':'sneasel zorua snom pikachu bulbasaur weedle caterpie paras rowlet sewaddle shroomish growlithe vulpix',
 'pond':'squirtle psyduck oshawott magikarp seel piplup poliwag lotad','grove':'frillish shellder bergmite solosis dreepy turtwig',
 'meadow':'shinx mareep ponyta torchic','pasture':'pidgey rattata jigglypuff',
 'temple':'abra litwick duskull','haven':'riolu chingling ralts','high':'beldum cyndaquil','pass':'spearow ekans trapinch sandile',
 'cliff':'starly fletchling rookidee axew','orchard':'clefairy togepi oddish budew chikorita chansey cherubi petilil'}
FAMS=rows('families')
FAMILY={f['id']:f for f in FAMS}
HOME={k:p for p,s in PREF.items() for k in s.split()}
for p,pool in HUNTS.items():
    for k in pool:HOME.setdefault(k,p)
assert set(HOME)==set(FAMILY),set(FAMILY)^set(HOME)
def xy(r,u,v):
    x,z=CENTER[r]
    a,b=[(u,v),(v,u),(-v,u)][r]
    return x+a,z+b
def local(r,key):return PLACES[key][0][r]
def pos(r,key):return xy(r,*local(r,key))
def level(key):
    return {'deep':57,'mine':70,'peak':92,'ridge':79,'cliff':82,'temple':76,'den':70,'wood':72,'pass':73,
        'shelf':80,'high':85,'low':78,'roost':89,'lookout':82,'thicket':74,'grave':74}.get(key,70)
def here(r,k,a=0,b=0):
    u,v=local(r,k)
    x,z=xy(r,u+a,v+b)
    return x,level(k),z
def available(f,r):
    return f['realms']=='all' or REALMS[r].lower() in f['realms'].split(',')
def layout():
    for r,realm in enumerate(REALMS):
        for key,(_,names) in PLACES.items():
            hunt=HUNTS[key][r] if key in HUNTS else ''
            yield dict(r=r,site=key,name=names[r],kind='site',pos=here(r,key),hunt=hunt,desc=LANDSCAPES[key])
            for i,sites in enumerate(SITES):
                if key not in sites.split():continue
                dx,dz=[(-10,7),(10,7),(-10,-6),(10,12),(-10,12),(10,-9),(0,-12),(-13,-3),(-12,9),(-9,2),(0,2),(9,2)][i]
                if key=='mine':dz+=4
                if key=='deep':dx,dz=-12,10
                if key in WET and i<9:dx,dz=0,-23
                if key in BOSSES and key!='deep':dx,dz=-20,16
                for d in (-2,0,2):
                    yield dict(r=r,site=key,name=NODES[i][0],kind='node',id=i,pos=here(r,key,dx+d,dz))
            pool=[s for s in PREF.get(key,'').split() if available(FAMILY[s],r)]
            if hunt and hunt not in pool:pool.append(hunt)
            if key=='brook':pool+=['magikarp','psyduck']
            if key=='trail':pool+=['pidgey','rattata']
            if key=='ford':pool+=['jigglypuff','rattata']
            for j,name in enumerate(pool):
                f=FAMILY[name]
                assert available(f,r),(r,name)
                count=3 if name==hunt else 1
                for spot in range(count):
                    if key=='mine':a,b=[(-4,-10),(4,-20),(-4,-27)][j]
                    elif key=='deep':a,b=8 if j==0 else -8,-10
                    elif key in WET:a,b=(-14+spot*14 if count==3 else -15+j*5),9
                    elif key=='temple':a,b=-7+14*j,12
                    elif count==3:a,b=[(-12,3),(9,-2),(0,16)][spot]
                    else:
                        theta=(j+.35)*math.tau/len(pool)
                        a,b=round(17*math.cos(theta)),round(17*math.sin(theta))
                    x,y,z=here(r,key,a,b)
                    if key=='mine': y=70-max(0,(-b-6)//3)
                    yield dict(r=r,site=key,name=name,kind='home',pos=(x,y,z),wild=f['wild'].split(','),stages=f['stages'].split(','),
                               behavior=f['behavior'],hunt=count>1)
DATA=list(layout())
assert len({i['pos'] for i in DATA})==len(DATA)

def resonators(r,j):
    x,h,z=here(r,BOSSES[j])
    if j:
        return [(x+side*20,h,z) for side in (-1,1)]
    return [(here(r,'mine',0,-t)[0],70-min(13,(t-6)//3),here(r,'mine',0,-t)[2]) for t in (21,47)]

def itinerary(r,goal):
    """Shortest signed path between landmark centers along constructed roads."""
    from heapq import heappop,heappush
    graph={k:set() for k in PLACES}
    for chain in LINKS+['trail pasture','brook pass','camp pond','mine deep']+(['lookout ford marsh'] if r else []):
        seq=chain.split()
        for a,b in zip(seq,seq[1:]):
            graph[a].add(b)
            graph[b].add(a)
    q=[(math.dist((0,70,0),here(r,'trail')),['trail'])]
    settled=set()
    while q:
        dist,path=heappop(q)
        k=path[-1]
        if k==goal:return path,round(dist)
        if k in settled:continue
        settled.add(k)
        for nxt in graph[k]-settled:
            heappush(q,(dist+math.dist(here(r,k),here(r,nxt)),path+[nxt]))
    raise ValueError(goal)
