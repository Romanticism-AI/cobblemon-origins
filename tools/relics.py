"""Hand-built encounter footprints. All offsets except mine galleries face world north."""
import math
import random
from lands import (BOSSES, GALLERIES, LEVELS, REALMS, TRIALS,
                   here, resonators)

# Reused construction materials connect abandoned towns to their older shrines.
STONE = ('prismarine_bricks', 'mossy_stone_bricks', 'polished_blackstone_bricks')
TRIM = ('blue_ice', 'waxed_cut_copper', 'cut_red_sandstone')
LIGHT = ('sea_lantern', 'verdant_froglight', 'shroomlight')
STRATA = ('packed_ice', 'tuff', 'red_sandstone')


def altar(r, put, box, circle, entity, title):
    x,y,z = here(r,'altar')
    base, trim, lamp = STONE[r], TRIM[r], LIGHT[r]
    rng = random.Random(44+r)
    # A snapped apse, three radial inlays and a wall relief of paired flight feathers.
    # Gaps on the southern and lateral approaches leave room for groups.
    for u in range(-25,26):
        for v in range(-25,26):
            d=math.hypot(u,v)
            if d<9 or (d<20 and abs(d-14)<1 and rng.random()<.72):
                put(x+u,y,z+v,base if rng.random()<.78 else STRATA[r])
            if abs(u)<2 and -11<=v<=16 or abs(v)<2 and abs(u)<=17:
                put(x+u,y,z+v,trim if (u+v)%4 else lamp)
            if 19<=d<21 and v<-3 and abs(u)>3 and rng.random()<.91:
                box(x+u,y+1,z+v,x+u,y+1+int(3*(1+math.sin(.36*u))),z+v,base)
    for side in (-1,1):
        for j in range(1,17):
            # Serrated copper, curved ice and upturned sunstone have distinct silhouettes.
            rise=[round(7*math.sin(j/8)),j//2+2*(j%3==0),j*j//20][r]
            h=y+8+rise
            a=x+side*j
            b=z-10+j//4
            box(a,h-2-j%4,b,a,h,b+1,trim)
            put(a,h+1,b,lamp if j in (4,9,16) else base)
            if j in (2,9,15):
                box(a,y+1,b-1,a,h-1,b,base)
                if r==1:put(a,h+2,b,'lightning_rod')
        for j in range(4):
            a=x+side*(17-j*3)
            b=z+5+j*4
            h=y+rng.randint(2,9)
            box(a-1,y+1,b-1,a+1,y+2,b+1,base)
            box(a,y+2,b,a,h,b,trim)
            put(a,h+1,b,lamp if j==1 else STRATA[r])
    box(x-1,y+1,z-11,x+1,y+10,z-9,base)
    box(x,y+4,z-8,x,y+9,z-8,trim)
    put(x,y+10,z-8,lamp)
    # The plinth is behind the interaction point, so the center is walkable.
    box(x-2,y+1,z-5,x+2,y+1,z-3,base)
    box(x-1,y+2,z-4,x+1,y+2,z-4,trim)
    put(x,y+3,z-4,lamp)
    circle(x,y,z,4,trim,True)
    entity('marker',x,y+1,z,['or.altar',f'or.altar{r}'])
    title(x,y+5,z-3,'Altar de '+REALMS[r]+' · /trigger origins set 187','aqua')


def galleries(r, put, box):
    # Branches are bored perpendicular to the descent. Their steps match the
    # gallery grade, even at the inside corner. Always retain a solid roof.
    for idx,(offset,t) in enumerate(GALLERIES[r]):
        side=1 if offset>0 else -1
        for i in range(3,abs(offset)+7):
            for j in range(-6,7):
                du=i-abs(offset)
                inside=[du*du+j*j<31, abs(du)<=5 and abs(j)<=4,
                        abs(du)+abs(j)<8][r]
                if not inside and (i>abs(offset) or abs(j)>2):continue
                a,_,b=here(r,'mine',i*side,-t-j)
                y=70-min(13,(t+j-6)//3)
                h=5+int(inside)*2
                box(a,y,b,a,y+h+2,b,STRATA[r])
                box(a,y+1,b,a,y+h,b,'air')
                put(a,y,b,TRIM[r] if j==0 else STONE[r])
                if r==0 and inside and (i+j)%4==0:
                    box(a,y+h-abs(j)%3,b,a,y+h,b,'blue_ice')
                if r==1 and abs(j)==2:put(a,y,b,'iron_block')
                if r==2 and 3<=abs(j)+abs(du)<=5:put(a,y,b,'calcite')
                if abs(j)==2 and i==7:box(a,y+1,b,a,y+h,b,'spruce_log')
                if j==0 and i%4==0:put(a,y+h,b,LIGHT[r])


def courts(r, put, box, circle, arch, entity, title):
    # Each court has a different circulation pattern. Preserve the arena's
    # central combat floor and the harvest strips along the outer wall.
    x,y,z=here(r,'temple')
    stone,trim,lamp=STONE[r],TRIM[r],LIGHT[r]
    if r==0:
        # Storm-broken jetty, keeper's arcade and two missing spans.
        for i in range(-25,26):
            if abs(i)<6:continue
            for k in range(5):
                put(x+i,y,z+16+k,'spruce_planks' if (i+k)%8 else 'stripped_spruce_log')
            if i%6==0:
                box(x+i,y-1,z+20,x+i,y+2,z+20,'spruce_log')
                put(x+i,y+3,z+20,'lantern')
        for k in (-21,-13,-5):
            arch(x-18,y,z+k,stone,trim)
        for i in range(14):
            box(x-22+i,y+1,z-23,x-22+i,y+2+i%4,z-23,stone)
    elif r==1:
        # Two reading courts around a roofless rotunda and an electric bus.
        for angle in range(0,360,15):
            if angle%90==0:continue
            u,v=round(14*math.cos(math.radians(angle))),round(14*math.sin(math.radians(angle)))
            box(x+u,y+1,z+v,x+u,y+6+angle%4,z+v,stone)
            put(x+u,y+7+angle%4,z+v,trim)
        for j in (-23,-18,18,23):
            for v in range(-19,20):
                if abs(v)<4 or 9<abs(v)<14:continue
                box(x+j,y+1,z+v,x+j,y+3+(v+j)%3,z+v,'bookshelf')
        for step in range(-23,24):
            put(x+step,y,z-step,trim if step%5 else lamp)
    else:
        # Vaulted furnace nave and side aisles, with a collapsed eastern bay.
        for u in (-22,-13,13,22):
            for v in range(-17,18):
                if u==22 and v>4:continue
                h=round(3+10*math.sqrt(max(0,1-(v/17)**2)))
                box(x+u,y+h,z+v,x+u+1,y+h+1,z+v,stone)
                if abs(v)==17:box(x+u,y+1,z+v,x+u+1,y+h,z+v,stone)
                if v%5==0:put(x+u,y+h-1,z+v,lamp)
        for u in (-9,9):
            for v in range(-25,26):
                put(x+u,y,z+v,'orange_stained_glass')
                put(x+u,y-1,z+v,lamp)
    x,y,z=here(r,'peak')
    # Intermittent hanging glacier, three radial conductors or two lava fissures.
    for u in range(-28,29):
        for v in range(-28,29):
            d=math.hypot(u,v)
            if not 10<d<28:continue
            angle=math.atan2(v,u)
            if r==0 and v<0 and abs(u)>6 and abs(d-24)<2:
                h=round(8+5*math.sin(angle*9)+3*math.cos(u*.75))
                box(x+u,y+1,z+v,x+u,y+h,z+v,'packed_ice')
                put(x+u,y+h+1,z+v,'snow_block')
            if r==1 and abs(math.sin(angle*3+.3))*d<1.9:
                put(x+u,y,z+v,trim if int(d)%5 else lamp)
            if r==2 and abs(abs(u)-14-3*math.sin(v*.4))<1.5:
                put(x+u,y-1,z+v,lamp)
                put(x+u,y,z+v,'orange_stained_glass')
    for j,key in enumerate(BOSSES):
        a,h,b=here(r,key)
        i=r*3+j
        if not j:a,h,b=here(r,'mine')
        title(a,h+5,b+2,f'Nivel {LEVELS[j]} · '+TRIALS[r][j],'yellow')
        for k,(u,w,v) in enumerate(resonators(r,j)):
            # Doorways in the old walls have different orientations.
            for dx in range(-3,4):
                for dz in range(-3,4):
                    if j or abs(dz if r==0 else dx)<=1:
                        box(u+dx,w+1,v+dz,u+dx,w+4,v+dz,'air')
            if j:circle(u,w,v,3,trim)
            put(u,w,v,lamp)
            title(u,w+3,v,'Resonador '+str(k+1),'aqua')
            entity('marker',u,w+1,v,['or.res',f'or.res{i}_{k}'])


def caves(r, put, box):
    # Two overlapping erosion basins pierced by a natural skylight. The second
    # exposure opens toward the side, leaving a lower shelf for the ore nodes.
    for key in ('grotto','den'):
        x,y,z=here(r,key)
        radius=30 if key=='grotto' else 24
        for u in range(-radius,radius+1):
            for v in range(-radius,radius+1):
                d=math.hypot(u,v)+1.4*math.sin(.43*u)+1.6*math.cos(.32*v+r)
                if d>radius:continue
                depth=radius-d
                h=min(17,round(1.5*depth+1.5*math.sin(u*.5)+math.cos(v*.7)))
                if h<1:continue
                skylight=math.hypot(u+5,v-4)<4.5
                roof=min(h-2,6+round(2*math.cos(.3*u)+math.sin(v*.42)))
                opening=abs(u)<4 or abs(v)<4 or d<radius-6 or u*u+v*v<19*19
                if skylight:continue
                a,b=x+u,z+v
                if opening:
                    roof=max(5,roof)
                    box(a,y+1,b,a,y+roof,b,'air')
                    if h<=roof:continue
                    if (u*11+v*7)%59==0:put(a,y+roof,b,LIGHT[r])
                box(a,y+1+(roof if opening else 0),b,a,y+h,b,STRATA[r])
                put(a,y+h,b,('snow_block','moss_block','terracotta')[r])
                if opening and r==1 and (u*5+v*7)%23==0:put(a,y+roof-1,b,'cobweb')
        for dx,dz in ((-8,-7),(6,7),(8,-9)):
            box(x+dx,y+1,z+dz,x+dx,y+4,z+dz,'spruce_log')
            put(x+dx,y+5,z+dz,LIGHT[r])


def habitat(r, put, box, circle):
    x,y,z=here(r,'hollow')
    for n in range(6):
        u,v=[(-18,-6),(-8,-17),(6,-16),(17,-8),(15,10),(-14,13)][n]
        a,b=x+u,z+v
        if r==0:
            for i in range(8):
                put(a+i,y+1+i//5,b,'spruce_log')
                if i%3==1:put(a+i,y+2+i//5,b,'snow_block')
        elif r==1:
            circle(a,y,b,4,'mycelium')
            h=3+n%4
            box(a,y+1,b,a,y+h,b,'mushroom_stem')
            circle(a,y+h,b,3,'brown_mushroom_block')
            circle(a,y+h+1,b,2,'red_mushroom_block')
        else:
            for i in range(4+n%3):
                circle(a+i//2,y+i,b,3 if i<2 else 2,'red_sandstone' if i%3 else 'terracotta')
    # Reclaimed fruit trees, stunted pines and spreading wetland oaks.
    for key in ('wood','orchard','meadow','thicket'):
        x,y,z=here(r,key)
        for idx,(u,v) in enumerate([(6,5),(-6,3),(5,-6),(-6,-5)]):
            a,b=x+u,z+v
            h=7+(idx*3+len(key))%5
            trunk=('spruce_log','dark_oak_log','acacia_log')[r]
            leaf=('spruce_leaves','azalea_leaves','acacia_leaves')[r]
            if key=='orchard':leaf='flowering_azalea_leaves'
            box(a,y,b,a,y+h,b,trunk)
            if r==0:
                for i in range(7):circle(a,y+h+2-i,b,1+i//3,leaf)
                put(a,y+h+3,b,'snow_block')
            else:
                for arm in (-1,1):
                    for i in range(4):
                        put(a+i*arm,y+h-3+i,b,trunk)
                    circle(a+3*arm,y+h,b,3,leaf)
                    circle(a+3*arm,y+h+1,b,2,leaf)
                if r==1:circle(a,y+h+2,b,3,leaf)
    # A broken charcoal clamp, saw cradle or ceramic kiln at the trail margin.
    x,y,z=here(r,'hollow',-9,9)
    for i in range(-4,5):
        for j in range(-3,4):
            if max(abs(i),abs(j)+1)==4 and (i+j*2)%7 and abs(i)>1:
                box(x+i,y+1,z+j,x+i,y+1+(i+2*j)%3,z+j,STONE[r])
    box(x-3,y+1,z,x+2,y+1,z,('spruce_log','coal_block','bricks')[r])
    put(x-3,y+2,z,'lantern')


def furnish(put,box,circle,arch,entity,title):
    for r in range(3):
        altar(r,put,box,circle,entity,title)
        galleries(r,put,box)
        courts(r,put,box,circle,arch,entity,title)
        caves(r,put,box)
        habitat(r,put,box,circle)
        hunt_grounds(r,put,box,circle)
        remains(r,put,box,circle)


def hunt_grounds(r,put,box,circle):
    """Three spaces for each family: shelter, open pursuit lane and feeding edge."""
    rng=random.Random(6139+r)
    x,y,z=here(r,'roost')
    # An arc of breeding ledges. The short end is a staircase to the nests.
    for t in range(-16,17):
        b=z-17+round(t*t/49)
        h=1+(t+16)//3
        for j in range(4):
            box(x+t,y,b-j,x+t,y+h,b-j,STRATA[r])
        if t in (-7,2,11):
            circle(x+t,y+h+1,b-1,2,('spruce_log','mangrove_roots','terracotta')[r],True)
            put(x+t,y+h+1,b-1,'calcite')
    x,y,z=here(r,'shelf')
    for u,v in [(-11,-12),(4,11),(15,9)]:
        for j in range(4):
            a=x+u+rng.randint(-3,3)
            b=z+v+rng.randint(-3,3)
            if r==0:
                circle(a,y,b,2,'rooted_dirt')
                put(a,y+1,b,'fern')
            elif r==1:
                for n in range(1,5):circle(a,y+n,b,1 if n<3 else 0,'andesite')
            else:
                for t in range(5):
                    put(a+t,y,b+t,'coarse_dirt')
                    put(a+t,y,b+t+2,'gravel')
    x,y,z=here(r,'low')
    for n in range(-15,16):
        u=x+n
        b=z-13+round(3*math.cos(n*.42))
        h=2+rng.randrange(5)
        box(u,y,b,u,y+h,b+2,('andesite','deepslate','obsidian')[r])
        put(u,y+h,b+1,('snow_block','raw_iron_block','basalt')[r])
        if r==1 and n%6==0:
            box(u,y+1,b+4,u,y+4,b+4,'dark_oak_log')
            put(u,y+5,b+4,'iron_bars')
    x,y,z=here(r,'high')
    for u,v in [(-15,-11),(-5,9),(8,15),(16,-10)]:
        a,b=x+u,z+v
        if r==0:
            for j in range(13):
                circle(a+j//4,y+j,b,3-j//4,'packed_ice' if j%3 else 'blue_ice')
        elif r==1:
            for j in range(13):
                circle(a,y+j,b,2-j//5,'oxidized_copper',True)
            box(a,y+1,b,a,y+13,b,'iron_bars')
            put(a,y+14,b,'lightning_rod')
        else:
            for j in range(4):circle(a,y+j,b,4-j,'basalt',True)
            put(a,y+1,b,'shroomlight')
            put(a,y+2,b,'orange_stained_glass')
    # Families on the shore need both a dry retreat and an unobstructed channel.
    for key in ('marsh','estuary'):
        x,y,z=here(r,key)
        for n in range(-16,17,4):
            a=x+n
            if abs(n)<4:continue
            b=z-14+rng.randrange(-2,3)
            if r==0:
                for j in range(4 if key=='marsh' else 6):
                    circle(a,67+j,b,3-j//2,'packed_ice' if j<4 else 'snow_block')
            elif r==1:
                for j in range(3):
                    box(a+j,66,b,a+j,71+rng.randrange(3),b,'bamboo_block')
            else:
                circle(a,69,b,2,'calcite',True)
                if key=='marsh':put(a,69,b,'orange_stained_glass')
                else:put(a,69,b,'water')
    x,y,z=here(r,'thicket')
    for n in range(11):
        a,b=x+rng.randrange(-17,17),z+rng.randrange(-14,-8)
        if r==0:
            box(a,y,b,a,y+9,b,'spruce_log')
            box(a-3,y+5,b,a+3,y+5,b,'spruce_log')
            for j in range(4):circle(a,y+8+j,b,3-j,'spruce_leaves')
        elif r==1:
            for i in range(3):
                h=rng.randint(3,11)
                box(a+i,y,b,a+i,y+h,b,'bamboo_block')
                circle(a+i,y+h,b,1,'azalea_leaves')
        else:
            box(a,y,b,a,y+rng.randrange(2,6),b,'coal_block')
            circle(a,y+1,b,2,'acacia_leaves',True)


def remains(r, put, box, circle):
    """Relics of settlement visible from the orchards and family burial grounds."""
    x,y,z=here(r,'orchard')
    if r==0:
        # Glazed nursery. A drift came through the north end of the roof.
        for u in (-18,-13,-8,-3,2,7):
            for v in range(-19,-10):
                h=5+(4-abs(v+15))//2
                box(x+u,y+h,z+v,x+u,y+h,z+v,'spruce_log')
                if v in (-19,-11):box(x+u,y+1,z+v,x+u,y+h,z+v,'spruce_log')
                if u<7:
                    for t in range(1,5):
                        if (u+t+v)%7>1 and v>-18:
                            put(x+u+t,y+h,z+v,'light_blue_stained_glass')
        for j in range(4):circle(x-9,y+j,z-17,4-j,'snow_block')
    elif r==1:
        # Fallen regulator on a raised, open millrace and a wheel with missing blades.
        for u in range(-19,19):
            a=x+u
            if -5<u<1:continue
            if u%6==0:box(a,y+1,z-17,a,y+6,z-17,'mossy_cobblestone')
            box(a,y+6,z-18,a,y+6,z-16,'mossy_stone_bricks')
            put(a,y+7,z-18,'dark_oak_log')
            put(a,y+7,z-16,'dark_oak_log')
            if u>0:put(a,y+7,z-17,'water')
        for u in range(-6,7):
            for v in range(-6,7):
                if (25<=u*u+v*v<=37 and u+v<7) or (u*u+v*v<29 and (u*v==0 or abs(u)==abs(v))):
                    put(x+u-2,y+6+v,z-14,'dark_oak_log')
        box(x-2,y+6,z-16,x-2,y+6,z-12,'oxidized_copper')
    else:
        # A breached header tank feeds both of the existing irrigation furrows.
        circle(x,y,z-16,6,'cut_red_sandstone')
        circle(x,y,z-16,5,'water')
        for u in range(-13,14):
            put(x+u,y,z-10,'water')
            if abs(u)==13:box(x+u,y,z-10,x+u,y,z-6,'water')
        for v in range(-12,-9):put(x,y,z+v,'water')
        for u in (-6,6):
            box(x+u,y+1,z-16,x+u,y+4+(u>0)*3,z-16,'cut_red_sandstone')
    # Keep the eastern trail open through a split memorial hall.
    x,y,z=here(r,'grave')
    for u in range(-16,17):
        if -3<=u<=3:continue
        h=2+round(2*math.sin(u*.45))+int(u%6==0)*4
        box(x+u,y,z-13,x+u,y+h,z-13,STONE[r])
        if u%5==0:
            box(x+u,y+1,z-12,x+u,y+4,z-12,TRIM[r])
            put(x+u,y+5,z-12,'soul_lantern')
