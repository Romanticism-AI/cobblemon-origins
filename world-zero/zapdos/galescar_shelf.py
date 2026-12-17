"""Galescar Shelf: connected and dormant Zapdos levels 4–6 authored geometry."""
from argparse import ArgumentParser
from hashlib import sha256
from math import exp, hypot, sin
from pathlib import Path
import json
from collections import deque

import reedlock_fen as fen

WIDTH,SEAM,DEPTH=320,424,592
ENTRANCE=(108,84,550)
SEAM_FEET=(184,72,424)
FORGE_FEET=(153,79,501)
ORE_SPOTS=[((137,82,513),(138,82,513)),((136,81,516),(137,81,516)),((134,82,519),(135,82,519))]
ROUTES={
    'Cinderfreight Road':[(184,424,71),(182,435,72),(172,451,73),(163,466,74),(167,483,76),(162,491,77),(153,501,78),(150,511,80),(145,521,81),(134,529,82),(131,538,83),(121,544,83),(115,549,83),(108,550,83)],
    'Galecrest Spur':[(163,466,74),(158,477,76),(150,481,78),(140,486,81),(137,497,84),(137,508,84),(140,512,84),(143,517,83),(145,521,81)],
    'Blackvein Spur':[(150,511,80),(146,512,81),(139,513,81),(138,513,81),(137,516,80),(137,518,81),(135,519,81)],
}
SITES={
    'cinderfreight_road':{'name':'Cinderfreight Road','x':163,'z':466,'feet_y':75,'kind':'route','radius':5},
    'galecrest_spur':{'name':'Galecrest Spur','x':137,'z':497,'feet_y':85,'kind':'route','radius':5},
    'stormslag_foundry':{'name':'Stormslag Foundry','x':153,'z':501,'feet_y':79,'kind':'forge','radius':5},
    'blackvein_cut':{'name':'Blackvein Cut','x':138,'z':513,'feet_y':82,'kind':'resource','radius':5},
    'fulgar_runworks':{'name':'Fulgar Runworks','x':108,'z':550,'feet_y':84,'kind':'dungeon','radius':5},
}
REEDS=((205,435),(207,439),(201,442),(199,447),(202,451),(205,457),(208,459))
# Five individually placed exposed basalt stacks reflect the same diagonal lava cooling joint.
JOINTS=((126,467,5),(127,470,7),(126,475,6),(118,486,8),(111,501,11),
        (116,510,9),(121,515,7),(122,521,5),(111,524,6),(100,525,9),
        (115,563,7),(117,567,8),(123,575,7),(81,569,10))
AIRLIKE=fen.AIRLIKE

def terrain(row,x,z):
    t=fen.fade((z-423)/28)
    cx=218-8*sin((z-423)*.024)
    level=65-(z-423)*.020
    dx=x-cx
    fan=level+3+11*fen.fade((abs(dx)-11)/69)
    # Basalt shelf west of the receding flood water, grading into grass for pasture.
    crest=level+33*exp(-((x-(91+(z-492)*.11))/68)**2-((z-544)/86)**2)
    hills=level+15*exp(-((x-283)/41)**2-((z-498)/78)**2)
    low=1.1*sin(x*.153+z*.122)+.9*sin(z*.071-x*.172)
    raw=max(fan,crest,hills)+low
    old,oldmat,oldwater=row[x]
    y=round(old*(1-t)+raw*t)
    wet=None
    shore=8+2*sin(z*.17)
    if abs(dx)<shore:
        wet=round(level)
        y=min(y,wet-1-int(abs(dx)<shore*.65))
        mat='gravel' if abs(dx)<shore*.7 else 'mud'
    elif abs(dx)<19:
        mat='mud' if y<level+3 else 'coarse_dirt'
    elif x<167 and (raw>81.8 or (crest>fan and sin((x+z*.28)*.122)>.36)):
        mat='basalt' if sin((x+z*.28)*.246)>.20 else 'tuff'
    else:
        mat='grass_block'
    if t<.22 and wet is None:mat=oldmat
    if 63<=x<=107 and 529<=z<=571:
        y=max(y,92 if x>=90 else 86)
        mat='basalt'
    return [y,mat,wet]

def walk(d,start=fen.SPAWN, area=None):
    at=fen.read(d)
    solidbad=AIRLIKE|{'water','lily_pad','spruce_fence','oak_fence','iron_bars'}
    def valid(x,y,z):
        return 0<=x<d['width'] and 0<=z<d['depth'] and (area is None or area(x,z)) and at(x,y-1,z) not in solidbad and at(x,y,z) in AIRLIKE and at(x,y+1,z) in AIRLIKE
    assert valid(*start),start
    dist={start:0};q=deque([start])
    while q:
        x,y,z=q.popleft();g=dist[x,y,z]+1
        for u,v in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            for h in (y,y+1,y-1):
                target=(u,h,v)
                if target in dist:continue
                if h==y+1 and at(x,y+2,z) not in AIRLIKE:continue
                if h==y-1 and at(u,y+1,v) not in AIRLIKE:continue
                if valid(*target):dist[target]=g;q.append(target)
    return dist

def generate(base,dungeon=None):
    if (base['width'],base['depth'])!=(WIDTH,SEAM) or base.get('zapdos_fen',{}).get('name')!='Reedlock Fen':
        raise ValueError('Requires the compiled 320×424 Reedlock Fen as input')
    soil=list(base['terrain'])+[[terrain(base['terrain'][-1],x,z) for x in range(WIDTH)] for z in range(SEAM,DEPTH)]
    cuts={k:fen.lane(knots) for k,knots in ROUTES.items()}
    blends={}
    for key,path in cuts.items():
        for (x,z),y in path.items():
            for v in range(max(SEAM,z-6),z+7):
                for u in range(x-6,x+7):
                    dis=hypot(x-u,z-v)
                    if dis>5.4 or soil[v][u][2] is not None or u<108:continue
                    rank=(round(dis,3),y,key)
                    if (u,v) not in blends or rank<blends[u,v]:blends[u,v]=rank
    for (x,z),(d,y,key) in blends.items():
        old,mat,_=soil[z][x]
        soil[z][x][0]=round(y+(old-y)*fen.fade((d-1.5)/3.9))
        if d<=1.5:soil[z][x][1]='coarse_dirt' if key=='Galecrest Spur' else 'gravel'
    cells={}
    def put(x,y,z,b):
        if not(0<=x<WIDTH and SEAM<=z<DEPTH and base['base_y']<=y<155):
            raise ValueError(('Outside Galescar authoring window',x,y,z,b))
        cells[x,y,z]=b
    def top(x,z):return soil[z][x][0]
    for x,z in REEDS:
        if soil[z][x][2] is None:put(x,top(x,z)+1,z,'fern')
    for i,(x,z,h) in enumerate(JOINTS):
        for u,v in [(x,z),(x-1,z),(x,z+1),(x+1,z-1)]:
            if (u,v) in blends and blends[u,v][0]<3:continue
            for a in range(1,h+1-(abs(u-x)+abs(v-z))*2):
                put(u,top(u,v)+a,v,'polished_basalt' if (a+i)%4==0 else 'basalt')
    # Dry work floor extends only to practical forge bay beside the freight lane.
    for z in range(498,505):
        for x in range(151,160):
            if ((x-155)/4.6)**2+((z-501)/3.7)**2>1:continue
            put(x,78,z,'stone_bricks')
            for y in range(79,84):put(x,y,z,'air')
    for x,z in [(156,498),(158,500),(157,503),(154,504)]:
        for y in range(79,84):put(x,y,z,'stripped_spruce_log')
    for z in range(498,505):
        for x in range(154,160):
            if ((x-156)/3.6)**2+((z-501)/3.7)**2<=1:put(x,83+int(x>=157),z,'deepslate_tiles')
    put(157,79,501,'blast_furnace')
    put(157,79,500,'smoker')
    put(158,79,502,'barrel')
    put(157,80,502,'lantern')
    # Natural isolated seams on the open slope; each has its own approach.
    for (x,y,z),(u,h,v) in ORE_SPOTS:
        put(x,y,z,'iron_ore')
        put(u,h-1,v,'andesite')
        for j in (0,1,2):put(u,h+j,v,'air')
        for j in (1,2):put(x,y+j,z,'air')
    for x,y,z in [(138,81,514),(137,80,515),(136,81,518)]:
        put(x,y,z,'andesite')
        for h in (y+1,y+2):put(x,h,z,'air')
    # Weathered industrial opening set into relief. Do not invent a milestone interior.
    for x in range(102,118):
        for z in range(547,554):
            delta=abs(z-550)
            if x<108 and delta>2:continue
            if x>113 and delta>1:continue
            put(x,83,z,'stone_bricks' if x<110 else 'andesite')
            for y in range(84,88 if delta<2 else 87):put(x,y,z,'air')
    for z in (547,553):
        for y in range(84,89):put(108,y,z,'polished_basalt')
    for z in range(547,554):put(108,88+int(abs(z-550)<2),z,'cut_copper')
    for z in (547,553):
        put(112,84,z,'andesite');put(112,85,z,'lantern')
    for z in range(548,553):
        for y in range(84,88):put(101,y,z,'basalt')
    for key in ('Galecrest Spur','Cinderfreight Road'):
        for (x,z),y in cuts[key].items():
            if z<SEAM+1 or x<109:continue
            put(x,y,z,'gravel' if key=='Cinderfreight Road' else 'coarse_dirt')
            for dy in (1,2):put(x,y+dy,z,'air')
    geo=dungeon(put,top) if dungeon else {}
    d=dict(base, depth=DEPTH,title='Stormlee to Galescar Shelf',terrain=soil,
        blocks=[*base['blocks'],*[[x,y,z,b] for (x,y,z),b in sorted(cells.items())]],
        sites={**base['sites'],**SITES},routes={**base['routes'],
            **{k:[[x,z,y] for (x,z),y in cut.items()] for k,cut in cuts.items()}})
    d['zapdos_galescar']=dict(bounds=[0,SEAM,319,DEPTH-1],level_band=[4,6],coordinate_space='local_sandbox',
        status='geometry_only_dormant_unplaced',approach=list(SEAM_FEET),forge_feet=list(FORGE_FEET),
        furnace=[157,79,501],seams=[dict(ore=list(a),feet=list(b),material='iron_ore') for a,b in ORE_SPOTS],
        dungeon=dict(entrance=list(ENTRANCE),inward='west',reserve=[63,529,107,571],status='authored_volume' if dungeon else 'receiving_lane_only'),
        dungeon_controls=geo.get('anchors',{}) if isinstance(geo,dict) else {})
    return d

def main():
    p=ArgumentParser(description=__doc__);p.add_argument('--reedlock',type=Path,required=True)
    p.add_argument('--dungeon',type=Path);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--manifest',type=Path,required=True);a=p.parse_args()
    raw=a.reedlock.read_bytes();d=generate(json.loads(raw),fen.load_dungeon(a.dungeon))
    manifest=d['zapdos_galescar'];manifest['input_sha256']=sha256(raw).hexdigest()
    manifest['reachable_count']=len(reached:=walk(d))
    manifest['steps_to_entrance']=reached.get(ENTRANCE)
    if manifest['steps_to_entrance'] is None:raise ValueError('Fulgar entrance unreachable')
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(d,separators=(',',':')),encoding='utf8')
    a.manifest.write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8')
    print(d['title'],manifest['reachable_count'],manifest['steps_to_entrance'])

if __name__=='__main__':main()
