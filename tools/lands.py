"""Territory coordinates, trophic niches, routes and harvest points shared with the atlas."""
import math
from cosmetics import rows
SIZE=4096
HALF=SIZE//2
BORDER=4064
REALMS=['Articuno','Zapdos','Moltres']
CENTER=[(0,-930),(-940,560),(940,560)]
SAGE='Eira'
HUB='Ruina de las Tres Alas'
# Local east / south pairs in each territory. The western and eastern valleys flow along X.
REGIONS={
 'altar':([(0,-39),(0,0),(-5,5)],['Altar de Articuno','Altar de Zapdos','Altar de Moltres']),
 'hollow':([(187,584),(-167,560),(-432,450)],['Senda de las Garras','Claro de los Micelios','Barranco de las Huellas']),
 'grotto':([(-1050,77),(-494,22),(-469,65)],['Cueva de los Ecos','Sima de la Seda','Abrigo de los Caparazones']),
 'trail':([(0,826),(-506,845),(-506,845)],['Sendero del Abeto','Linde del Roble','Era del Cobre']),
 'brook':([(-210,750),(-340,670),(-355,670)],['Arroyo de Agujas','Remanso de los Juncos','Alberca del Alfarero']),
 'pasture':([(-136,621),(-548,551),(-544,557)],['Pastos de la Escarcha','Prados del Alba','Sabana de Ocre']),
 'pass':([(-24,455),(-315,480),(-308,555)],['Paso del Carámbano','Puente del Trueno','Portillo de Cobre']),
 'camp':([(35,95),(-96,100),(76,114)],['Refugio del Abeto','Taller del Pararrayos','Forja de la Acequia']),
 'meadow':([(-211,213),(-144,312),(-36,344)],['Prado de Campanillas','Llanura de la Lana','Pastizal del Mediodía']),
 'wood':([(-465,263),(-390,200),(-372,206)],['Bosque del Velo','Bosque del Relámpago','Palmeral del Viento']),
 'pond':([(580,200),(70,320),(250,380)],['Bahía del Deshielo','Marisma del Junco','Oasis del Cántaro']),
 'mine':([(-380,446),(-260,362),(-242,405)],['Mina del Eco','Mina del Imán','Mina de Sal Roja']),
 'deep':([(-380,374),(-260,290),(-242,333)],['Pozo de Cristal','Galería de Ferrita','Cámara de Halita']),
 'ridge':([(-780,-279),(-575,-286),(-540,-216)],['Morrena Blanca','Cantera de Ámbar','Cañón de los Dientes']),
 'temple':([(1120,-21),(875,425),(860,409)],['Faro de las Ánimas','Archivo de la Tormenta','Cripta de Ceniza']),
 'orchard':([(585,52),(355,152),(534,104)],['Huertos de la Niebla','Terrazas de Polen','Huertos del Sol']),
 'peak':([(80,-600),(205,-570),(292,-560)],['Corona del Glaciar','Aguja de Tormenta','Boca de la Caldera']),
 'den':([(-840,17),(-636,87),(-562,2)],['Gruta de Pizarra','Cueva de la Bobina','Túnel de Basalto']),
 'grove':([(870,225),(590,610),(450,260)],['Caleta de las Auroras','Lago de la Lluvia','Termas del Espejo']),
 'cliff':([(807,-363),(621,-354),(586,-415)],['Balcón Boreal','Torre del Viento','Cornisa Solar']),
 'estuary':([(1510,105),(1030,795),(1030,710)],['Fiordo de los Témpanos','Delta del Loto','Laguna de las Sales']),
 'thicket':([(-783,285),(-616,391),(-636,370)],['Pinar de la Lechuza','Bambusal de las Hoces','Jaral de Ceniza']),
 'marsh':([(260,495),(360,670),(470,720)],['Vega de las Nutrias','Ciénaga del Veneno','Cauce de Vapor']),
 'grave':([(907,-90),(673,-58),(701,-176)],['Necrópolis del Vigía','Catacumbas del Cobre','Campos de Escoria']),
 'roost':([(-1196,-303),(-637,-459),(-606,-440)],['Nido del Ventisquero','Tajo de las Golondrinas','Nido de la Falla']),
 'shelf':([(-1212,142),(-657,-118),(-651,-101)],['Banco de los Colmillos','Barranca de los Brazos','Meseta de los Cuernos']),
 'spring':([(1450,-140),(950,30),(930,-190)],['Laguna de Cristal','Manantial del Ojo','Saladar del Espejismo']),
 'high':([(245,-257),(155,-269),(206,-231)],['Agujas de la Ventisca','Observatorio de Carga','Respiraderos de Azufre']),
 'low':([(-206,-248),(-247,-338),(-293,-352)],['Pedrera del Alud','Patio de las Armaduras','Cantera de Obsidiana']),
 'haven':([(217,89),(133,71),(101,-84)],['Soto de la Campana','Monasterio del Camino','Jardín de Toba']),
 'ford':([(-1130,320),(768,728),(760,716)],['Abra de las Manadas','Vado del Pastor','Acequia de las Flores']),
 'lookout':([(1070,338),(725,540),(754,418)],['Mirador de la Marea','Mirador de la Nube','Mirador del Humo'])}
PLACES=REGIONS
BOSSES=['deep','temple','peak']
LEVELS=(3,6,10)
# Local offsets, in activation order. Galleries use lateral and downhill coordinates.
GALLERIES=(((12,21),(-13,43)),((-14,18),(13,40)),((14,23),(14,44)))
COURTS=(
    (((-19,-12),(17,16)), ((-21,9),(14,-18))),
    (((-12,20),(18,-13)), ((-18,-15),(21,7))),
    (((-21,-9),(12,21)), ((-14,19),(16,-17))))
TRIALS=[
 ['Entra por la mina. La primera lámpara está en el hielo del este y la segunda bajo el alud del oeste.',
  'Sigue la luz de la lente rota al NO y cruza hasta el embarcadero SE.',
  'Busca la aguja de poniente al SO y sube al espolón NE entre las costillas de hielo.'],
 ['Entra por la mina. Recorre el desvío sur de los rieles y después el torno del norte.',
  'Cruza el depósito SO. Sigue las estanterías hacia el pararrayos NE.',
  'Conecta primero la toma NO y después el colector de cobre al SE.'],
 ['Entra por la mina. Sigue las dos cubas del sur desde la más alta hasta la más profunda.',
  'Entra en el nicho NO y busca al SE la urna de los hornos.',
  'Empieza en la chimenea SO. Rodea la fisura hasta el respiradero NE.']]
ALPHAS=[['Glalie','Chandelure','Mamoswine'],['Lairon','Gengar','Luxray'],['Naclstack','Houndoom','Hydreigon']]
BOSS_NAMES=[['Alfa · '+s for s in batch] for batch in ALPHAS]
HUNTS={'hollow':['sneasel','shroomish','sandile'],'grotto':['zubat','joltik','dwebble'],
       'thicket':['hoothoot','scyther','growlithe'],'roost':['rufflet','taillow','bagon'],
       'shelf':['swinub','machop','rhyhorn'],'grave':['misdreavus','gastly','houndour'],
       'marsh':['buizel','croagunk','fuecoco'],'high':['vanillite','magnemite','numel'],
       'low':['geodude','aron','larvitar'],'estuary':['spheal','poliwag','psyduck']}
# Field routes link landmarks in travel order. The mine ramp is the only access to deep.
LINKS=['trail brook pasture pass meadow camp haven orchard pond marsh pass','pass wood thicket ford',
       'wood meadow','camp altar low','altar high','pass mine wood','den grotto ridge','grotto shelf','brook hollow pass','camp den thicket','wood den','low ridge den shelf roost ridge',
       'low peak high temple grave cliff peak','haven high','camp low','orchard temple cliff spring grave',
       'grave estuary lookout grove pond','estuary orchard','spring estuary','grove marsh','shelf thicket']
# Distinct regional trail networks: a glacial fork, a western valley loop,
# and an eastward caravan road. All sites remain reachable without a shortcut.
REGIONAL_LINKS=(
 ('trail brook hollow pass mine wood meadow camp altar low peak',
  'brook pasture pass','wood thicket ford shelf grotto den ridge roost',
  'den camp','ridge low','camp haven orchard temple grave cliff high peak',
  'orchard pond marsh pass','pond grove lookout estuary spring grave','grove marsh'),
 ('trail pasture brook hollow pass mine wood camp altar low high peak',
  'pass meadow camp','wood thicket den grotto shelf roost ridge low',
  'camp haven orchard pond marsh grove estuary temple grave cliff high',
  'estuary spring lookout ford thicket','grove pond'),
 ('trail brook pasture hollow pass mine wood camp altar low high peak',
  'pass meadow camp','wood thicket den grotto shelf roost ridge low',
  'camp haven orchard pond grove marsh ford lookout temple grave cliff high',
  'orchard estuary spring grave','marsh pass'),
)
WET=('pond','grove','estuary','marsh','brook','spring')
LANDSCAPES={
 'altar':'Ruina votiva del reino. Consulta el itinerario y vuelve tras vencer a los tres alfas.',
 'hollow':'Coto de iniciación entre el arroyo y el paso. Hay lino y cobre cerca del refugio.',
 'grotto':'Coto de caverna con dos bocas, hierro y cuarzo entre los derrumbes.',
 'trail':'Borde del asentamiento · herramientas básicas y primer lote de materiales.',
 'brook':'Agua dulce somera y vegetación de ribera. Primer muelle de pesca.',
 'pasture':'Praderas abiertas donde se alimentan pequeños grupos y aves.',
 'pass':'Paso de migración entre el valle central y las tierras altas.',
 'camp':'Antiguo obrador saqueado. Los artesanos han rescatado las mesas y una baliza.',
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
 'ford':'Restos de una parada de caravanas. Queda un banco de trabajo entre los escombros.',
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
 ('Alga de ribera','Fishing','fishing_rod fishing_rod fishing_rod','sea_lantern','prismarine',32),
 ('Nácar de remanso','Fishing','fishing_rod fishing_rod fishing_rod','prismarine_bricks','prismarine',50),
 ('Seda de corriente','Fishing','fishing_rod fishing_rod fishing_rod','pearlescent_froglight','prismarine',70)]
SITES=['trail meadow mine den pasture hollow','mine ridge shelf low grotto','deep ridge high grotto','trail meadow wood camp pasture','wood orchard thicket ford','cliff high roost','trail meadow camp wood brook hollow','orchard temple marsh haven','peak cliff spring','brook pond grove marsh','pond grove estuary','grove spring estuary']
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
    return {'deep':57,'mine':70,'peak':115,'ridge':88,'cliff':94,'temple':76,'den':70,'wood':72,'pass':73,
        'shelf':83,'high':99,'low':81,'roost':95,'lookout':86,'thicket':74,'grave':74}.get(key,70)
def here(r,k,a=0,b=0):
    u,v=local(r,k)
    x,z=xy(r,u+a,v+b)
    return x,level(k),z
def available(f,r):
    return f['realms']=='all' or REALMS[r].lower() in f['realms'].split(',')
# West shallows, backwater and east channel. Entries run from near to far on the pier.
SCHOOLS={
 'brook':{9:['Piplup Squirtle Oshawott','Poliwag Psyduck Magikarp','Psyduck Magikarp Psyduck']},
 'pond':{9:['Spheal Psyduck Seel','Lotad Poliwag Psyduck','Psyduck Magikarp Psyduck'],
         10:['Buizel Prinplup Wartortle','Poliwhirl Lombre Poliwag','Golduck Psyduck Magikarp']},
 'marsh':{9:['Poliwag Shellder Spheal','Psyduck Magikarp Poliwag','Magikarp Psyduck Magikarp']},
 'grove':{9:['Shellder Frillish Squirtle','Poliwag Magikarp Psyduck','Magikarp Psyduck Magikarp'],
          10:['Dewott Frillish Sealeo','Poliwhirl Poliwag Psyduck','Golduck Magikarp Psyduck'],
          11:['Cloyster Jellicent Samurott','Poliwrath Golduck Ludicolo','Golduck Gyarados Golduck']},
 'estuary':{10:['Floatzel Sealeo Wartortle','Poliwhirl Magikarp Psyduck','Golduck Magikarp Psyduck'],
            11:['Walrein Empoleon Dewgong','Gyarados Golduck Poliwrath','Gyarados Golduck Gyarados']},
 'spring':{11:['Blastoise Dewgong Cloyster','Golduck Poliwrath Poliwhirl','Golduck Gyarados Golduck']}}
# Each waterfront has a single dry shore and water on the other side.
# The shoreline curve is shared by the terrain, fishing nodes and field tests.
WET_SHAPE={
 'brook': (43,24,8), 'pond':(49,39,12), 'grove':(57,45,14),
 'marsh':(66,32,18), 'estuary':(75,57,20), 'spring':(40,29,7),
}
def shoreline(r,key,u):
    _,_,bend=WET_SHAPE[key]
    return round(bend*.18*math.sin(u/15+r*.65)+bend*.09*math.sin(u/7+len(key))-bend*.09*math.sin(len(key)))
def wet_uv(r,key,u,v):
    # Turn every shoreline toward its drainage or open lowland.
    turns={'brook':(0,2,0),'pond':(1,0,2),'grove':(1,1,3),
           'marsh':(0,0,2),'estuary':(1,1,1),'spring':(3,2,0)}
    return [(u,v),(-v,u),(-u,-v),(v,-u)][turns[key][r]]
def wet_here(r,key,u,v):
    return here(r,key,*wet_uv(r,key,u,v))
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
                if key in WET and i<9:dx,dz=-10+int(i-6)*10,-19
                if key in BOSSES and key!='deep':dx,dz=-20,16
                for d in (-2,0,2):
                    if i>=9:
                        u=[-14,0,14][i-9]+d
                        v=shoreline(r,key,u)+3
                        x,_,z=wet_here(r,key,u,v)
                        catch=SCHOOLS[key][i][r].split()[1+d//2]
                        yield dict(r=r,site=key,name=NODES[i][0],kind='node',id=i,pos=(x,69,z),catch=catch)
                    else:
                        yield dict(r=r,site=key,name=NODES[i][0],kind='node',id=i,pos=wet_here(r,key,dx+d,dz) if key in WET else here(r,key,dx+d,dz))
            pool=[s for s in PREF.get(key,'').split() if available(FAMILY[s],r)]
            if hunt and hunt not in pool:pool.append(hunt)
            if key=='mine' and r==0:pool.append('snorunt')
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
                    elif key in WET:a,b=(-24+spot*16 if count==3 else -20+j*7),-10-(j%2)*6
                    elif key=='temple':a,b=-7+14*j,12
                    elif count==3:a,b=[(-12,3),(9,-2),(0,16)][spot]
                    else:
                        theta=(j+.35)*math.tau/len(pool)
                        a,b=round(17*math.cos(theta)),round(17*math.sin(theta))
                    x,y,z=wet_here(r,key,a,b) if key in WET else here(r,key,a,b)
                    if key=='mine': y=70-max(0,(-b-6)//3)
                    yield dict(r=r,site=key,name=name,kind='home',pos=(x,y,z),wild=f['wild'].split(','),stages=f['stages'].split(','),
                               behavior=f['behavior'],hunt=count>1)
DATA=list(layout())
assert len({i['pos'] for i in DATA})==len(DATA)

def boss_spawn(r,j):
    # Keep the activation marker and the spawn inside one chunk.
    x,h,z=here(r,BOSSES[j])
    if z%16<=12:return x,h,z+3
    return x+(3 if x%16<=12 else -3),h,z

def resonators(r,j):
    x,h,z=here(r,BOSSES[j])
    if j:
        return [(x+u,h,z+v) for u,v in COURTS[r][j-1]]
    return [(here(r,'mine',u,-t)[0],70-min(13,(t-6)//3),here(r,'mine',u,-t)[2]) for u,t in GALLERIES[r]]

# Contours sampled once per chunk. Terrain, title transitions and atlas use this same table.
def divide(axis,c):
    u=c*16+8
    if axis=='x':return round(-22-.43*abs(u)+31*math.sin(u/141)+15*math.sin(u/48))
    return round(42*math.sin(u/133)+17*math.sin(u/59))
CUTS={a:[divide(a,c) for c in range(-128,128)] for a in 'xz'}
def region(x,z):
    if x*x+z*z<=72**2:return 3
    if z<divide('x',x//16):return 0
    return 1 if x<divide('z',z//16) else 2

# Nine satellite vaults. Two distinct microhabitats are active on opposite shifts.
VAULTS=[
 (0,-1440,-782,'Hielera de las Cuerdas','ice','bergmite','zubat',1,'Los cargadores cortaban hielo con cuerdas tensas. En el pozo seco quedaron dos contrapesos.'),
 (0,-530,-1365,'Osario del Alud','rib','swinub','sneasel',4,'Un alud sepultó las bestias de carga. De noche los carroñeros recorren el costillar.'),
 (0,575,-1260,'Coro de las Grietas','chime','chingling','misdreavus',2,'El viento atraviesa los tubos rotos. Las dos notas más graves proceden de abajo.'),
 (1,-1390,450,'Batán de las Raíces','mill','shroomish','joltik',4,'Una raíz frenó la rueda del batán. Los hongos prosperan en el lecho de fibra húmeda.'),
 (1,-935,850,'Colmenar Invertido','comb','weedle','gastly',7,'Sobre las antiguas cubas de cera cuelgan celdas vacías. El humo aún atrae sombras.'),
 (1,-500,970,'Aljibe del Relámpago','coil','magnemite','duskull',1,'La lluvia unía las placas de cobre. Busca los bornes bajo el depósito partido.'),
 (2,1370,210,'Secadero de las Mudas','shed','sandile','ekans',7,'Las pieles secaban al sol entre telas de arcilla. La sombra de los telares guarda madrigueras.'),
 (2,805,837,'Horno de Vidrio Negro','kiln','numel','houndour',2,'La última colada se enfrió en las chimeneas. Los respiraderos siguen calientes de noche.'),
 (2,195,680,'Costillas del Acueducto','arc','dwebble','ekans',5,'El agua escapó por la bóveda rota. Los caparazones se confunden con sus mosaicos.')]
EDGES=[
 ('x',-1200,'Garganta de la Piedra Azul','frost',2,'El hielo fractura la roca de cobre. Las geodas quedan expuestas junto a las láminas azules.'),
 ('x',-598,'Turbera de las Centellas','bog',7,'La nieve alimenta una turbera. Las hierbas crecen bajo los troncos carbonizados.'),
 ('x',592,'Jardín de Fumarolas','fume',8,'La escarcha se retira alrededor de las bocas calientes. Las flores arraigan en ese anillo.'),
 ('x',1264,'Pedernal de la Nieve','flint',1,'El basalto atraviesa el nevero. La roca oxidada marca el filón que buscan los mineros.'),
 ('z',458,'Raíces de Carbón','roots',5,'El borde del bosque quedó vitrificado. La madera más densa sobrevivió bajo la corteza.'),
 ('z',1224,'Soto de las Dos Lluvias','rain',4,'La última lluvia del oeste se condensa en las ramas que miran al páramo.')]
WILDS=[
 (0,-512,-992,'Dientes de la Morrena','teeth',2,'bergmite snorunt swinub','sneasel zubat snom','Las crestas de hielo dejan tres cuencas de grava. En la cuenca central asoman cristales de Star Quartz.'),
 (0,1380,-842,'Pinar de Cristal','glass',4,'snom chingling starly','hoothoot misdreavus sneasel','El viento dobla las copas hacia la costa. Los insectos de hielo se repliegan al oscurecer y llegan los cazadores.'),
 (0,846,-480,'Tundra de los Cascabeles','bells',7,'chingling togepi pidgey','litwick zorua ralts','La salvia brota entre círculos de piedra. Al caer la luz se ven llamas en las depresiones.'),
 (0,-866,-508,'Lengua del Deshielo','thaw',6,'swinub buizel psyduck','snom zubat hoothoot','El agua traza surcos entre dos orillas de grava. Busca el lino en los bancos de tierra húmeda.'),
 (1,-288,544,'Catedral de las Lianas','bough',5,'sewaddle rowlet shroomish','joltik paras gastly','Las raíces se curvan sobre las sendas de los insectos. Los troncos viejos concentran Ironwood.'),
 (1,-1088,480,'Termiteros del Ámbar','spore',4,'weedle caterpie pikachu','shroomish paras joltik','Los termiteros retienen la humedad del bosque. Los hongos fructifican junto al cedro cuando oscurece.'),
 (1,-1184,960,'Lomas de la Magnetita','magnet',1,'beldum magnemite aron','joltik geodude duskull','Los filones de hierro atraen familias metálicas. Es fácil confundir los caparazones de roca con la mena.'),
 (1,-530,820,'Vivero de los Faroles','glow',8,'oddish chikorita budew','gastly rowlet croagunk','Las flores se abren bajo una cubierta de hojas luminosas. De noche el anfibio acecha desde los bordes.'),
 (2,960,384,'Laberinto de Toba','tufa',0,'trapinch sandshrew dwebble','ekans sandile houndour','Entre los tabiques erosionados quedan pequeñas bolsas de cobre. Las madrigueras se vacían al anochecer.'),
 (2,1344,544,'Escalera de las Salinas','salt',2,'nacli rhyhorn dwebble','larvitar onix gible','Los cristales se acumulan al pie de las terrazas blancas. De noche emergen comedores de roca.'),
 (2,1056,992,'Vega de los Almendros','almond',7,'petilil cherubi ponyta','vulpix ekans houndour','Las raíces alcanzan el viejo canal. Hay salvia bajo los frutales y patrullas nocturnas en los márgenes.'),
 (2,320,480,'Pilares de la Brasa','char',3,'torchic cyndaquil numel','growlithe vulpix houndour','El fuego vació los troncos viejos. Entre sus restos crece una segunda generación de robles.')]
COHORTS={'frost':('machop','joltik'),'bog':('budew','croagunk'),'fume':('numel','vulpix'),
         'flint':('nacli','sandile'),'roots':('growlithe','houndour'),'rain':('cherubi','vulpix')}
def expansion():
    for axis,u,name,key,ore,story in EDGES:
        v=divide(axis,u//16)
        a,b=(u,v) if axis=='x' else (v,u)
        # Keep both home markers inside the receiving bank.
        if axis=='x':b+=27
        else:a+=112
        yield region(a,b),a,b,name,key,*COHORTS[key],ore,story
def annex():
    for r,a,b,name,key,day,night,i,desc in VAULTS+list(expansion()):
        cave=key in {v[4] for v in VAULTS}
        assert region(a,b)==r,(key,r,region(a,b))
        yield dict(kind='site',site=key,name=name,pos=(a,72,b),r=r,desc=desc,hunt='',extra='vault' if cave else 'edge')
        for offset in (-3,0,3):
            yield dict(kind='node',site=key,pos=(a+offset,60 if cave else 72,b-11),id=i,name=NODES[i][0],r=r)
        for phase,f,dx in [('day',day,-10),('night',night,10)]:
            fam=FAMILY[f]
            assert available(fam,r)
            yield dict(kind='home',site=key,pos=(a+dx,60 if cave else 72,b+4),r=r,name=f,
                wild=fam['wild'].split(','),stages=fam['stages'].split(','),behavior=fam['behavior'],hunt=False,phase=phase)
def outcrops():
    for r,a,b,name,key,i,day,night,desc in WILDS:
        assert region(a,b)==r
        yield dict(kind='site',site=key,name=name,pos=(a,76,b),r=r,desc=desc,hunt='',extra='wild')
        for offset in (-3,0,3):
            yield dict(kind='node',site=key,pos=(a+offset,76,b-7),id=i,name=NODES[i][0],r=r)
        for phase,pool,angle in [('day',day,.17),('night',night,1.16)]:
            for t,f in enumerate(pool.split()):
                fam=FAMILY[f]
                A=angle+t*math.tau/3
                u,v=a+round(46*math.cos(A)),b+round(46*math.sin(A))
                assert available(fam,r) and region(u,v)==r,(name,f)
                yield dict(kind='home',site=key,pos=(u,76,v),r=r,name=f,wild=fam['wild'].split(','),
                           stages=fam['stages'].split(','),behavior=fam['behavior'],hunt=False,phase=phase)
DATA.extend(annex())
DATA.extend(outcrops())
LANDMARKS=[dict(kind='site',r=3,site='hub',name=HUB,pos=(0,70,0),hunt='',desc='Las tres alas señalan los dominios. Eira custodia la única hoguera habitada.')]+[d for d in DATA if d['kind']=='site']
EXTRA=[d for d in LANDMARKS if 'extra' in d]
def seals(d):
    a,h,b=d['pos']
    west,east={'ice':(-6,-6),'rib':(4,-10),'chime':(-11,1),'mill':(-4,3),'comb':(-11,-11),
               'coil':(3,3),'shed':(1,-9),'kiln':(-10,1),'arc':(-6,-12)}[d['site']]
    return [(a-13,h-12,b+west),(a+13,h-12,b+east)]
def bearing(d):
    a,h,b=d['pos']
    return ['E','SE','S','SO','O','NO','N','NE'][round(math.atan2(b,a)*4/math.pi)%8],round(math.hypot(a,b))
assert len({i['pos'] for i in DATA})==len(DATA)

# Fragments read in situ. Unvisited pages stay anonymous.
MEMORIES={
 'ice':'El último cargamento nunca salió. Las cuerdas se usaron para bajar a los heridos del Osario.',
 'rib':'En el arnés se lee «Tres Alas». La caravana volvió por los rezagados antes de que cediera la cornisa.',
 'chime':'El fuelle conserva tres notas. La última era la orden de abandonar el faro y buscar el valle común.',
 'mill':'El eje quedó atascado con un trozo de tela de socorro. El musgo ocultó años su color.',
 'comb':'Los moldes producían velas para los pasos de montaña. Los últimos llevan la marca de una sola ala.',
 'coil':'Los operarios soltaron los bornes para salvar el agua de la cisterna. El archivo quedó a oscuras.',
 'shed':'Las últimas mudas no se curtieron. Quedan patrones para toldos de refugiados, iguales a los del valle.',
 'kiln':'La última hornada fue de lentes para el faro. Una conserva entre las burbujas ceniza del derrumbe.',
 'arc':'Los canales se cegaron desde dentro. Los guardianes del agua desviaron el último caudal hacia Tres Alas.'}
TERRAIN_STORIES={
 'deep':['Vetas azules y una costra de hielo aplastan las antiguas vagonetas.','Los rieles de la fundición terminan en un depósito de hierro rojo.','Las antiguas cubas dejaron anillos blancos de sal en el suelo.'],
 'temple':['El faro sin linterna conserva una lente rota en el patio oeste.','Los estantes del archivo se abren sobre un patio de cobre en ruinas.','Los nichos de las familias del horno rodean la cripta de ceniza.'],
 'peak':['Los hielos se levantan como costillas alrededor del huevo.','La descarga derribó una de las torres del pararrayos.','El borde de la caldera se abre en canales de roca negra.'],
 'grave':['En el hielo aún se leen las últimas guardias del faro.','Las pequeñas lápidas de cobre señalan las criptas de los archivistas.','La escoria sigue tibia. La jauría duerme entre las urnas rotas.'],
 'thicket':['Las ramas más bajas sirven de posadero a las aves del pinar.','Las hojas cortadas a la misma altura delatan a los cazadores del bambusal.','Los arbustos calcinados ocultan una camada que patrulla el borde de la ceniza.'],
 'low':['Las piedras del alud se desplazan incluso con el viento en calma.','La antigua armería atrae a los comedores de hierro.','Los nidos de roca joven se ocultan en las fracturas de la obsidiana.'],
 'shelf':['Los hocicos levantan la nieve en busca de tubérculos.','Entre los cantos rodados hay pilas de roca apiladas por la manada.','Surcos paralelos cruzan las capas de ocre. Aquí embisten en grupo.'],
 'roost':['Las corrientes que suben del hielo sostienen el vuelo junto al risco.','Las golondrinas anidan debajo de las repisas más expuestas.','Las pequeñas alas se entrenan en el salto desde los bordes de la falla.'],
 'high':['Las agujas desprenden cristales helados que se confunden con la fauna.','Los pararrayos abandonados conservan carga y atraen grupos metálicos.','Las manadas duermen junto a las grietas calientes de las fumarolas.'],
 'marsh':['Un laberinto de hielo roto resguarda a las nutrias del viento.','El sotobosque inundado mantiene húmeda la piel de los anfibios.','La sal y las corrientes calientes dejan islotes aptos para los nidos.'],
 'orchard':['La nieve entró por el tejado del invernadero. Los frutales que aún quedan protegen a las crías.','Una rueda rota detuvo el molino. Los antiguos canales riegan ahora el sotobosque.','Una brecha en el aljibe alimenta las acequias. Los frutales sirven de refugio entre los salares.'],
 'hollow':['Los cazadores esperan tras los troncos caídos del deshielo.','El micelio invade una carbonera que quedó a la sombra de los robles.','Los bancos de arena esconden madrigueras junto al cauce seco.'],
 'grotto':['Las colonias se refugian bajo las estalactitas de hielo.','Las telas aprovechan los antiguos soportes de la mina.','Lajas de arenisca se desprenden del techo y sirven de refugio.'],
 'estuary':['Los témpanos varados son refugios de cría entre dos mareas.','Las puestas se agrupan cerca de la sombra de los cañaverales.','Una acequia de agua dulce mantiene la colonia de Psyduck al margen de la sal.']}
for d in LANDMARKS:
    if d['site'] in TERRAIN_STORIES:d['desc']=TERRAIN_STORIES[d['site']][d['r']]
