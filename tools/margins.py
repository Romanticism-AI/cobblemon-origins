"""Local landscape transitions and the broken outer precinct. Never plant on a spawn pad."""
import math,random
from lands import LANDMARKS,DATA,HALF,WET,BOSSES
def detail(put,box,circle,top,block,blocks,paths,protected,water):
    rng=random.Random(207813)
    def occ(x,y,z):return blocks[y-48,z+HALF,x+HALF]
    def safe(x,z):
        return not (paths[z+HALF,x+HALF] or water[z+HALF,x+HALF] or occ(x,top(x,z)+1,z))
    def plant(x,z,r,height,species):
        h=top(x,z)
        if h+height>123:return
        stem,leaf=[('spruce','spruce'),('oak','azalea'),('acacia','acacia')][r]
        if species=='wood' and r==1:stem,leaf='dark_oak','dark_oak'
        if species=='orchard':leaf='flowering_azalea' if r else 'birch'
        end=h+height
        box(x,h+1,z,x,end,z,stem+'_log')
        if r==0:
            for j in range(height//2):
                rad=min(4,1+j//2)
                circle(x,end-j,z,rad,leaf+'_leaves')
                if j%2==0:circle(x,end-j+1,z,rad-1,'snow_block')
            put(x,end+1,z,'snow_block')
        elif r==1:
            for dx,dz in [(2,0),(-1,2),(-2,-1)]:
                for j in (1,2):put(x+round(dx*j/2),end-3+j,z+round(dz*j/2),stem+'_log')
                for j,rad in enumerate((2,3,2,1)):circle(x+dx,end-1+j,z+dz,rad,leaf+'_leaves')
        else:
            for side in (-1,1):
                for j in range(1,4):put(x+j*side,end-4+j,z+side,stem+'_log')
                circle(x+side*3,end-1,z+side,3,leaf+'_leaves')
                circle(x+side*3,end,z+side,2,leaf+'_leaves')
    # Three surviving colonnades. Their broken ends face inward across the processional clearings.
    for r,phase in enumerate((-math.pi/2,5*math.pi/6,math.pi/6)):
        rock,rim,cap=[('stone_bricks','chiseled_quartz_block','packed_ice'),
           ('mossy_stone_bricks','cracked_stone_bricks','oxidized_cut_copper'),
           ('polished_blackstone_bricks','cracked_polished_blackstone_bricks','cut_red_sandstone')][r]
        for side in (-1,1):
            previous=None
            for k in range(6):
                t=phase+side*(.26+.129*k)
                x,z=round(39*math.cos(t)),round(39*math.sin(t))
                h=top(x,z)
                if paths[z+HALF,x+HALF]:previous=None;continue
                end=(82+2*r if k in ([0,1,2] if side>0 else [1,2]) else h+rng.randrange(2,8))
                box(x-1,h,z-1,x+1,h+2,z+1,rock)
                box(x,h+2,z,x,end,z,rock)
                for dx,dz in [(0,1),(0,-1),(1,0),(-1,0)]:
                    box(x+dx,h+2,z+dz,x+dx,end-1,z+dz,rim if k%2 else rock)
                box(x-1,end,z-1,x+1,end,z+1,cap)
                if previous and previous[2]==end:
                    a,b,_=previous
                    for j in range(7):
                        u,v=round(a+(x-a)*j/6),round(b+(z-b)*j/6)
                        box(u,end+1,v,u,end+2,v,rock)
                        put(u,end+3,v,cap)
                        if j in (0,1,5,6):put(u,end-1,v,rock)
                        elif r==1:box(u,end-rng.randint(2,5),v,u,end,v,'mangrove_roots')
                previous=x,z,end
                for j in range(14):
                    a,b=x+rng.randint(-5,5),z+rng.randint(-5,5)
                    if not safe(a,b):continue
                    y=top(a,b)
                    put(a,y,b,rng.choice([rock,rim,'gravel','moss_block']))
                    if j%4==0:put(a,y+1,b,rock)
            for j in range(42):
                t=phase+side*rng.uniform(.25,.98)
                dist=rng.uniform(47,69)
                x,z=round(dist*math.cos(t)),round(dist*math.sin(t))
                if safe(x,z) and not protected[z+HALF,x+HALF] and abs(top(x,z)-70)<5:
                    if j%5==0:plant(x,z,r,rng.randint(7,12),'trail')
                    else:put(x,top(x,z),z,rng.choice([rim,'moss_block','gravel']))
    for place in LANDMARKS[1:]:
        x,h,z=place['pos']
        r=place['r'];key=place['site']
        if key in ('deep','mine') or r>2:continue
        pads=[d['pos'][::2] for d in DATA if d['r']==r and d['site']==key]
        def buffer(a,b):
            return safe(a,b) and all((u-a)**2+(v-b)**2>36 for u,v in pads)
        # In the first clearings, use the kingdom canopy even if the wider landscape is open.
        if key in ('trail','pasture','meadow','brook','wood','orchard','thicket','pond','camp','ford'):
            dense=key in ('wood','trail','thicket','orchard')
            for th in range(7 if dense else 4):
                theta=rng.uniform(0,6.28);radius=rng.randint(30,49)
                a,b=x+round(radius*math.cos(theta)),z+round(radius*math.sin(theta))
                planted=[]
                for j in range(16 if dense else 7):
                    u,v=a+rng.randint(-11,11),b+rng.randint(-11,11)
                    if (u-x)**2+(v-z)**2<24**2 or not buffer(u,v) or protected[v+HALF,u+HALF]:continue
                    if any((u-m)**2+(v-n)**2<38 for m,n in planted):continue
                    if blocks[top(u,v)-47:top(u,v)-30,v+HALF-2:v+HALF+3,u+HALF-2:u+HALF+3].any():continue
                    plant(u,v,r,rng.randint(8,15) if dense else rng.randint(7,10),key)
                    planted.append((u,v))
        if key in WET or key in BOSSES or 'extra' in place:continue
        # Irregular clumps of mineral litter, moss, snow banks and low cover along clearings.
        base=[['snow_block','podzol','grass_block'],['moss_block','grass_block','rooted_dirt'],['red_sandstone','coarse_dirt','terracotta']][r]
        for j in range(24):
            t=rng.uniform(0,6.28);radius=rng.randint(17,51)
            a,b=x+round(radius*math.cos(t)),z+round(radius*math.sin(t))
            mat=rng.choice(base)
            for k in range(32):
                u,v=a+round(rng.gauss(0,3)),b+round(rng.gauss(0,2))
                if not buffer(u,v) or (u-x)**2+(v-z)**2<17**2:continue
                y=top(u,v)
                if y>100 or occ(u,y,v) not in {block(m) for m in base+['stone','gravel','sandstone','dirt','blackstone','basalt','orange_terracotta']}:continue
                put(u,y,v,mat)
                if k%9==0 and not protected[v+HALF,u+HALF]:
                    put(u,y+1,v,['spruce_leaves','azalea_leaves','granite'][r] if k else ['andesite','mossy_cobblestone','acacia_leaves'][r])
