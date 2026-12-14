"""The same placement list drives the world, encounters and expedition guide."""
import math, random
from cosmetics import rows

REALMS=['Articuno','Zapdos','Moltres']
CENTER=[(0,-280),(-270,202),(270,202)]
SAGES=['Eira','Tarek','Nara']
PLACES={
 'ruin':((0,0),['Atrio de la Escarcha','Atrio del Trueno','Atrio de la Brasa']),
 'camp':((44,36),['Refugio del Abeto','Taller del Pararrayos','Forja de la Acequia']),
 'meadow':((-48,32),['Prado de Campanillas','Llanura de la Lana','Pastizal del Mediodía']),
 'wood':((-104,85),['Bosque del Velo','Bosque del Relámpago','Palmeral del Viento']),
 'pond':((114,86),['Bahía del Deshielo','Marisma del Junco','Oasis del Cántaro']),
 'mine':((-111,-43),['Mina del Eco','Mina del Imán','Mina de Sal Roja']),
 'deep':((-111,-115),['Pozo de Cristal','Galería de Ferrita','Cámara de Halita']),
 'ridge':((-169,-138),['Morrena Blanca','Cantera de Ámbar','Cañón de los Dientes']),
 'temple':((95,-69),['Faro de las Ánimas','Archivo de la Tormenta','Cripta de Ceniza']),
 'orchard':((154,12),['Huertos de la Niebla','Terrazas de Polen','Huertos del Sol']),
 'peak':((0,-162),['Corona del Glaciar','Aguja de Tormenta','Boca de la Caldera']),
 'pass':((-24,158),['Paso del Carámbano','Puente del Trueno','Portillo de Cobre']),
 'den':((-155,2),['Gruta de Pizarra','Cueva de la Bobina','Túnel de Basalto']),
 'grove':((67,141),['Caleta de las Auroras','Lago de la Lluvia','Termas del Espejo']),
 'cliff':((138,-141),['Balcón Boreal','Torre del Viento','Cornisa Solar']),
}
BOSSES=['deep','temple','peak']
BOSS_NAMES=[['Custodio del Permafrost','Farero de la Niebla','Vigía del Invierno'],['Capataz de Ferrita','Oráculo del Rayo','Vigía del Trueno'],['Cantero de Sal','Guardián del Rescoldo','Vigía del Fuego']]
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
SITES=[['meadow','mine','den'],['mine','ridge'],['deep','ridge'],['meadow','wood','camp'],['wood','orchard'],['cliff','pass'],['meadow','camp','wood'],['orchard','temple'],['peak','cliff'],['pond','grove'],['pond','grove'],['pond','grove']]
PREF={
 'mine':'geodude zubat aron nacli',
 'deep':'onix beldum deino',
 'den':'diglett snorunt joltik dwebble',
 'ridge':'larvitar rhyhorn charmander gible swinub machop sandshrew',
 'wood':'sneasel zorua hoothoot snom pikachu bulbasaur weedle caterpie paras scyther rowlet sewaddle shroomish growlithe vulpix',
 'pond':'squirtle psyduck oshawott magikarp seel piplup poliwag croagunk lotad',
 'grove':'frillish buizel spheal shellder bergmite solosis dreepy turtwig fuecoco',
 'meadow':'pidgey rattata jigglypuff shinx mareep ponyta torchic',
 'temple':'abra misdreavus litwick riolu gastly duskull houndour',
 'peak':'chingling vanillite magnemite cyndaquil numel',
 'pass':'spearow taillow ekans trapinch sandile',
 'cliff':'rufflet starly fletchling rookidee bagon axew',
 'orchard':'clefairy togepi ralts oddish budew chikorita chansey cherubi petilil'}
HOME={k:p for p,s in PREF.items() for k in s.split()}
FAMS=rows('families')
assert set(HOME)=={f['id'] for f in FAMS}
def xy(r,u,v):
    x,z=CENTER[r]
    a,b=[(u,v),(v,u),(-v,-u)][r]
    return x+a,z+b
def pos(r,key):
    return xy(r,*PLACES[key][0])
def level(key):
    return {'deep':57,'mine':70,'peak':86,'ridge':79,'cliff':79,'temple':74,'den':70,'wood':72,'pass':73}.get(key,70)
def here(r,k,a=0,b=0):
    u,v=PLACES[k][0]
    x,z=xy(r,u+a,v+b)
    return x,level(k),z
def layout():
    for r,realm in enumerate(REALMS):
        for key,(_,names) in PLACES.items():
            yield dict(r=r,site=key,name=names[r],kind='site',pos=here(r,key))
        for i,sites in enumerate(SITES):
            for key in sites:
                # Three-node seams with space to stand between resources.
                dx,dz={0:(-9,6),1:(9,4),2:(-8,-5),3:(7,7),4:(-6,7),5:(8,-5),6:(0,-9),7:(-7,-6),8:(-9,6),9:(-8,2),10:(0,2),11:(8,2)}[i]
                if key=='mine':dz+=4
                for d in (-2,0,2):
                    yield dict(r=r,site=key,name=NODES[i][0],kind='node',id=i,pos=here(r,key,dx+d,dz))
        for key in PREF:
            pool=[f for f in FAMS if HOME[f['id']]==key and f['realms'] in ('all',realm.lower()) or
                  HOME[f['id']]==key and realm.lower() in f['realms'].split(',')]
            for j,f in enumerate(pool):
                if key=='mine':a,b=[(-4,-10),(4,-16),(-4,-21),(4,-25)][j]
                elif key=='deep':a,b=6,(-6 if j==0 else 6)
                elif key in ('pond','grove'):a,b=-14+j*5,9
                elif key=='peak':a,b=-12+j*5,12
                else:
                    theta=(j+.35)*math.tau/len(pool)
                    a,b=round(14*math.cos(theta)),round(14*math.sin(theta))
                xyz=here(r,key,a,b)
                if key=='mine':xyz=(xyz[0],70-max(0,(-b-6)//3),xyz[2])
                yield dict(r=r,site=key,name=f['id'],kind='home',pos=xyz,wild=f['wild'].split(','),stages=f['stages'].split(','))
DATA=list(layout())
assert len({i['pos'] for i in DATA})==len(DATA)
