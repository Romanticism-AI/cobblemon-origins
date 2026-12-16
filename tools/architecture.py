"""Settlements and ruins with human functions and readable approaches."""
from lands import here, REALMS, DATA

STONE=('stone_bricks','mossy_stone_bricks','cut_red_sandstone')
WOOD=('spruce_planks','dark_oak_planks','acacia_planks')
ROOF=('deepslate_tiles','dark_prismarine','red_sandstone')

def hub(put,box,villager,title,sage):
    """Remains of the old crossroad town: an open square surrounded by distinct former uses."""
    box(-28,68,-26,28,70,27,'stone_bricks')
    # The three radial exits and the south workshop lane remain open.
    for x in range(-28,29):
        for z in range(-26,28):
            if (abs(x)<=5 or abs(z)<=5 or abs(z-x//2)<=3 or abs(z+x//2)<=3):
                put(x,70,z,'smooth_stone' if (x+z)%13 else 'cracked_stone_bricks')
            elif (x*x+z*z)>19**2:
                put(x,70,z,'mossy_cobblestone')
            elif (x*11+z*7)%23==0:
                put(x,70,z,'cracked_stone_bricks')
    # North-east: collapsed archive, roof beams still connected to load-bearing walls.
    box(9,71,-25,25,76,-24,'stone_bricks')
    box(24,71,-23,25,76,-10,'mossy_stone_bricks')
    box(9,71,-23,10,74,-14,'stone_bricks')
    for z in (-21,-15):
        box(24,73,z-1,25,75,z+1,'air')
    for x in (11,17,23):
        box(x,71,-24,x,77,-24,'chiseled_stone_bricks')
        box(x,76,-23,x,76,-13,'spruce_log')
        box(x-1,77,-23,x+1,77,-17,'spruce_planks')
    for x in (12,16,20):box(x,71,-22,x+1,73,-22,'bookshelf')
    box(12,71,-17,15,71,-16,'stone_bricks')
    # North-west: waystation with its store room, loading porch and broken gabled roof.
    box(-25,71,-25,-9,74,-24,'stone_bricks')
    box(-25,71,-23,-24,75,-10,'stone_bricks')
    box(-10,71,-23,-9,74,-17,'mossy_stone_bricks')
    for x in (-23,-15):
        box(x,71,-12,x,75,-12,'spruce_log')
        box(x,75,-23,x,75,-12,'spruce_log')
    for t in range(4):
        box(-24+t,75+t,-23,-24+t,75+t,-13,'deepslate_tiles')
        if t<2:box(-10-t,75+t,-23,-10-t,75+t,-18,'deepslate_tiles')
    for x,z in ((-22,-20),(-19,-20),(-22,-17)):
        put(x,71,z,'barrel')
    # Southern fragments: low houses and a well just off the main lane.
    for side in (-1,1):
        x=side*21
        box(x-5,71,13,x+5,74,14,'mossy_stone_bricks')
        box(x-5,71,15,x-4,73,25,'stone_bricks')
        box(x+4,71,20,x+5,74,25,'stone_bricks')
        box(x-5,75,13,x+1,75,16,'spruce_planks')
        for i in range(4):
            put(x-4+i,71,19+i,'cobblestone')
    # A ruined water cistern outside the central procession axis.
    box(-13,70,7,-7,70,13,'stone_bricks')
    for x in range(-13,-6):
        for z in range(7,14):
            if x in (-13,-7) or z in (7,13):put(x,71,z,'mossy_stone_bricks')
            else:put(x,70,z,'water')
    # Keep the actual tutorial interaction and three approaches unobstructed.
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
