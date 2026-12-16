"""Settlements and ruins with human functions and readable approaches."""
from lands import here, REALMS, DATA

STONE=('stone_bricks','mossy_stone_bricks','cut_red_sandstone')
WOOD=('spruce_planks','dark_oak_planks','acacia_planks')
ROOF=('deepslate_tiles','dark_prismarine','red_sandstone')

def hub(put,box,villager,title,sage):
    # A former crossroads sanctuary, not a circular field of columns.
    box(-17,68,-16,17,70,16,'stone_bricks')
    for x in (-16,16):
        for z in range(-15,16):
            if abs(z)<5:continue
            box(x,71,z,x,72+(z<-6)*2,z,'mossy_stone_bricks')
    for x in range(-16,17):
        if abs(x)<5:continue
        box(x,71,-15,x,76-abs(x)//6,-14,'stone_bricks')
    for x in (-13,13):
        box(x-2,71,-15,x+2,78,-11,'stone_bricks')
        box(x-3,78,-16,x+3,78,-10,'chiseled_stone_bricks')
    # Two ruined side rooms retain the central crossing and the sage's approach.
    for side in (-1,1):
        x=side*13
        box(x-3,70,8,x+3,70,14,'mossy_cobblestone')
        box(x-3,71,8,x+3,73,8,'stone_bricks')
        box(x-3,71,9,x-3,73,14,'stone_bricks')
        box(x-3,74,8,x+3,74,10,'spruce_planks')
    for x in range(-3,4):
        for z in range(-12,17):
            put(x,70,z,'smooth_stone' if abs(x)<3 else 'chiseled_stone_bricks')
    villager(0,71,-3,sage+' · Sabia de las Tres Alas','or.sage')
    title(0,74,-3,'Hablar · /trigger origins set 80')

def gateway(r,a,b,put,box,title):
    s=STONE[r]
    # Each gate frames its outward route; no obstruction in the center.
    for side in (-1,1):
        if r==0:
            x,z=a+side*5,b
        else:x,z=a,b+side*5
        box(x-1,70,z-1,x+1,71,z+1,s)
        box(x,72,z,x,77,z,s)
        put(x,78,z,('packed_ice','oxidized_copper','cut_red_sandstone')[r])
        put(x,79,z,'lantern')
    title(a,77,b,REALMS[r])

def workshop(a,h,b,r,put,box,entity,title):
    wood,stone,roof=WOOD[r],STONE[r],ROOF[r]
    box(a-5,h-1,b-4,a+5,h,b+4,stone)
    box(a-4,h,b-3,a+4,h,b+3,wood)
    for x in (-5,5):
        for z in range(-4,5):
            if z in (-1,0,1):continue
            box(a+x,h+1,b+z,a+x,h+3,b+z,stone if r==2 else wood)
    for x in range(-5,6):
        if abs(x)<2:continue
        box(a+x,h+1,b-4,a+x,h+3,b-4,stone)
        if abs(x)>3:box(a+x,h+1,b+4,a+x,h+3,b+4,wood)
    if r==0:
        # Alpine roof designed to shed snow; one collapsed east bay.
        for j in range(5):
            for side in (-1,1):
                box(a-5,h+3+j,b+side*(4-j),a+(2 if side>0 else 5),h+3+j,b+side*(4-j),roof)
    elif r==1:
        # Wide overhang and open ventilation in a humid climate.
        for j in range(3):
            box(a-6,h+4+j,b-5+j*2,a+4,h+4+j,b-4+j*2,roof)
            box(a-6,h+4+j,b+4-j*2,a+4,h+4+j,b+5-j*2,roof)
    else:
        # Low, shaded roof behind a parapet with a fallen southeast corner.
        box(a-5,h+4,b-4,a+5,h+4,b+1,roof)
        box(a-5,h+4,b+2,a+1,h+4,b+4,roof)
        box(a-5,h+5,b-4,a+5,h+5,b-4,stone)
    put(a-4,h+1,b+1,'lantern')
    for i,m in enumerate(['smithing_table','anvil','loom','stonecutter','cartography_table','crafting_table']):
        put(a-3+i,h+1,b-2,m)
    entity('marker',a,h+1,b,['or.shop'])
    title(a,h+3,b+3,'Taller · /trigger origins set 81','aqua')

def wayside(r,put,box):
    s=STONE[r]
    a,h,b=here(r,'haven')
    # Garden cloister: walls and roof survive only along two connected sides.
    box(a-10,h-1,b-9,a+10,h,b+9,s)
    for x in (-9,9):
        for z in (-8,0,8):
            box(a+x-1,h+1,b+z-1,a+x+1,h+4,b+z+1,s)
    box(a-10,h+5,b-9,a-8,h+5,b+8,ROOF[r])
    box(a-10,h+5,b-9,a+9,h+5,b-7,ROOF[r])
    a,h,b=here(r,'lookout')
    # A retaining wall and accessible observation platform set beside the route.
    x,z=a+9,b-8
    box(x-4,h,z-4,x+4,h+5,z+4,s)
    for i in range(6):
        box(x-2,h,z+10-i,x+2,h+i,z+10-i,s)
    box(x-4,h+6,z-4,x+4,h+6,z+4,WOOD[r])
    for dx,dz in ((-4,-4),(4,-4),(-4,4),(4,4)):
        box(x+dx,h+7,z+dz,x+dx,h+8,z+dz,s)
    # Waypoint itself remains an open clearing.
    a,h,b=here(r,'cliff')
    for z in range(-12,13):
        if abs(z)<3:continue
        box(a-12,h,b+z,a-11,h+1,b+z,s)
    for x in (-11,11):
        box(a+x,h,b-12,a+x,h+4,b-12,s)
        put(a+x,h+5,b-12,'lantern')
