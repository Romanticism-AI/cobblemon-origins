"""Emberwell Sanctuary: local Moltres respawn slice, no imported terrain."""
import argparse
import json
from math import exp, hypot, sin, cos
from pathlib import Path

NAME='Emberwell Sanctuary'
SPAWN=(65,67,81)
WIDTH,DEPTH,BASE=140,144,40
# Routes are separate from the old waterworks. Heights specify support blocks.
MAIN=((65,81,66),(68,89,66),(75,95,65),(88,99,63),(100,104,62),(112,113,61),(120,130,60))
WELL=((65,81,66),(60,82,66),(56,87,66),(52,93,65),(49,100,64))
SHRINE=((65,81,66),(65,73,67),(62,67,69),(60,63,70))
CAMERAS=(
 ('Realm Respawn',SPAWN,(77,68,94)),
 ('Traveler Approach',(96,63,102),(65,71,75)),
 ('Cistern Overflow',(49,65,100),(38,63,96)),
 ('Shrine Outlook',(60,71,63),(82,68,96)),
)

def grade(net,route,radius=2.4):
    for (x,z,y),(a,b,c) in zip(route,route[1:]):
        ll=(a-x)**2+(b-z)**2
        for v in range(min(z,b)-3,max(z,b)+4):
            for u in range(min(x,a)-3,max(x,a)+4):
                t=max(0,min(1,((u-x)*(a-x)+(v-z)*(b-z))/ll))
                d=hypot(u-x-(a-x)*t,v-z-(b-z)*t)
                if d<=radius and ((u,v) not in net or d<net[u,v][0]):
                    net[u,v]=(d,round(y+(c-y)*t))

def generate():
    net={}
    for line in (MAIN,WELL,SHRINE):grade(net,line)
    terrain=[]
    for z in range(DEPTH):
        row=[]
        for x in range(WIDTH):
            center=42-0.15*(z-68)+4*sin(z/25)
            d=x-center
            # Eastern welded tuff scarp, western broken basalt cap.
            hill=19*exp(-((x-65)**2/630+(z-48)**2/950))+16*exp(-((x-115)**2/570+(z-32)**2/1450))
            hill+=7*exp(-((x-14)**2/270+(z-80)**2/2400))
            y=round(61+hill+.7*cos(z/7)+1.3*sin((x+z)/14)-8*exp(-d*d/50))
            m='tuff' if y>76 else 'basalt' if y>68 else 'terracotta'
            if abs(d)<2.6:y,m=53,'gravel'
            elif abs(d)<5:y,m=min(y,57),'gravel'
            elif abs(d)<8:m='coarse_dirt'
            if (x,z) in net:
                distance,y=net[x,z];m='tuff' if distance>1.6 else 'smooth_basalt'
            row.append([y,m,55 if abs(d)<2.6 and y<55 else None])
        terrain.append(row)
    blocks={}
    def put(x,y,z,m):blocks[x,y,z]=m
    # Scraped usable interior and side bench, not hidden underneath the scarp.
    for z in range(77,87):
        for x in range(60,70):
            terrain[z][x]=[66,'tuff',None]
    for z in range(77,85):
        for x in range(60,69):
            if (x,z) not in net and (x==60 or z==77 or (x==68 and z<80)):
                for y in range(67,71 if z==77 else 70):
                    put(x,y,z,'polished_blackstone_bricks')
            if z<=80 and x<68:
                put(x,71,z,'polished_blackstone_bricks')
    put(61,70,79,'lantern')
    put(65,70,78,'lantern')
    # The breached aqueduct marks the safe outbound bend. Only one span
    # survives; retaining buttresses key into ash instead of a symmetric gate.
    for x,z,size in ((69,94,7),(78,92,9),(81,91,6)):
        if (x,z) in net: continue
        y=terrain[z][x][0]
        for dy in range(1,size+1):
            put(x,y+dy,z,'polished_blackstone_bricks')
    for x in range(70,79):
        z=94-(x-70)//4
        if x not in (73,74):
            for y in (70,71):put(x,y,z,'polished_blackstone_bricks')
    for x in range(60,66):put(x,72,80,'polished_blackstone_bricks')
    # Perched shrine: an off-axis basalt hood with a copper feather rising
    # from one side. No fire, lava or heat-emitting block on any route.
    for z in range(56,66):
        for x in range(55,64):
            if (x,z) not in net: terrain[z][x]=[70,'basalt',None]
            if z==56 or (x==55 and z<63):
                for y in range(71,80-(z-56)//2):put(x,y,z,'polished_blackstone_bricks')
    for x,z,y in [(57,58,71),(57,57,72),(58,57,73),(59,57,74),(60,57,75),(61,56,76),(62,56,77)]:
        put(x,y,z,'cut_copper')
    # A plugged spillway and shallow enclosed cistern independent of the river.
    for z in range(92,100):
        for x in range(42,49):
            if (x,z) in net:continue
            ring=x in (42,48) or z in (92,99)
            terrain[z][x]=[63 if ring else 60,'tuff' if ring else 'stone',None if ring else 62]
            if ring and ((x==42 and z!=96) or z==92):
                put(x,64,z,'polished_blackstone_bricks')
    for z in (94,100):put(48,65,z,'copper_block')
    # Sparse vegetation in the ash pockets and waterward gullies only.
    for x,z in [(35,71),(39,88),(34,111),(31,124),(82,107),(103,113),(26,47),(45,79),(93,90),(77,124)]:
        if (x,z) in net:continue
        y,m,wet=terrain[z][x]
        if wet is not None:continue
        for a,b in [(x,z),(x-1,z),(x+1,z),(x,z+1)]:
            h=terrain[b][a][0]
            if (a,b) not in net:put(a,h+1,b,'dead_bush')
    sites={}
    for id,name,xyz,kind in [('emberwell','Emberwell Sanctuary',SPAWN,'sanctuary'),
          ('rain_cistern','Old Rain Cistern',WELL[-1],'service'),
          ('cinder_perch','Cinder Perch',SHRINE[-1],'shrine'),
          ('ashford_rise','Ashford Rise',MAIN[-1],'route')]:
        x,y,z=xyz
        if id!='emberwell':x,z,y=xyz;y+=1
        sites[id]=dict(name=name,x=x,z=z,feet_y=y,kind=kind,radius=3)
    return dict(schema='origins-world-zero/1',title=NAME,width=WIDTH,depth=DEPTH,
        base_y=BASE,terrain=terrain,blocks=[[x,y,z,m] for (x,y,z),m in sorted(blocks.items())],
        spawn=[SPAWN[0],SPAWN[2]],spawn_y=SPAWN[1],
        realms={'moltres':dict(status='built',sanctuary=NAME,anchor=list(SPAWN),yaw=-43,pitch=0),
                'articuno':{'status':'planned'},'zapdos':{'status':'planned'}},
        sites=sites,routes={'ashford':[[x,z,y] for x,z,y in MAIN], 'cistern':list(WELL),'shrine':list(SHRINE)},
        cameras=[dict(label=n,feet=list(p),toward=list(a)) for n,p,a in CAMERAS],
        authored_architecture=True,return_deck=[])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);o=p.parse_args().output
    o.write_text(json.dumps(generate(),separators=(',',':'))+'\n')

