"""Thunderhead Divide, dormant Zapdos 7–10 landscape and encounter threshold."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from math import exp,hypot,sin
from pathlib import Path

import galescar_shelf as g
import reedlock_fen as fen

WIDTH,SEAM,DEPTH=320,592,768
JOIN=(131,83,592)
ENTRY=(203,100,725)
NEXT=(204,100,725)
BOWL=(204,705,253,747)
ROUTES={
 'Lee Road':[(131,592,82),(132,607,83),(137,620,84),(136,630,85),(128,643,86),
             (129,654,87),(139,662,88),(155,665,89),(163,673,91),(167,686,92),
             (180,690,94),(196,690,94),(200,690,96),(201,699,97),(199,710,98),
             (195,715,98),(196,722,99),(199,725,99),(203,725,99)],
 'Crown Traverse':[(136,630,85),(142,637,88),(146,646,91),(152,653,94),
                   (155,661,96),(158,671,96),(162,677,94),(164,683,92),(167,686,92)],
 'Barometer Walk':[(200,690,96),(208,689,96),(217,688,98),(226,688,99),(233,691,101),(238,694,102)],
}
SITES={
 'split_rib_lee':{'name':'Split Rib Lee','x':128,'z':643,'feet_y':87,'kind':'shelter','radius':5},
 'crown_traverse':{'name':'Crown Traverse','x':155,'z':661,'feet_y':97,'kind':'route','radius':5},
 'thunderhead_span':{'name':'Thunderhead Span','x':186,'z':690,'feet_y':95,'kind':'route','radius':5},
 'stormglass_lookout':{'name':'Stormglass Lookout','x':238,'z':694,'feet_y':103,'kind':'landmark','radius':5},
 'thunderhead_array':{'name':'Thunderhead Array','x':203,'z':725,'feet_y':100,'kind':'dungeon','radius':5},
}
# A descending watercourse runs under the sill, never over or at trail height.
STREAM=((591,226,62),(622,220,61),(650,201,60),(674,186,59),(695,188,58),
        (718,180,57),(746,170,56),(767,164,55))
RIBS=((112,614,6),(117,625,8),(120,631,8),(117,637,7),(122,643,6),(122,651,7),
      (141,644,5),(149,656,4),(157,662,5),(159,676,6),(162,684,4),(172,701,6),
      (195,704,8),(189,715,8),(198,735,6),(227,675,10),(246,681,9),(252,691,7),
      (256,711,8),(260,734,11),(250,756,6))
PADS=((114,659,125,668),(225,676,238,683))
CAMERAS=[
 dict(label='Lee Road',feet=[128,87,643],toward=[147,92,660]),
 dict(label='Crown Traverse',feet=[155,97,661],toward=[185,70,691]),
 dict(label='Thunderhead Span',feet=[186,95,690],toward=[210,102,709]),
 dict(label='Stormglass Lookout',feet=[238,103,694],toward=[186,74,690]),
 dict(label='Thunderhead Array – Threshold',feet=[196,100,722],toward=[203.5,101.7,725.5]),
]

def profile(z):
    for a,b in zip(STREAM,STREAM[1:]):
        if z<=b[0]:
            t=(z-a[0])/(b[0]-a[0])
            return a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t
    return STREAM[-1][1:]

def terrain(row,x,z):
    cx,level=profile(z);d=x-cx;dist=abs(d)
    width=5.6+1.15*sin(z*.088)
    fan=level+5+34*fen.fade((dist-width)/29)
    western=9*exp(-((x-126)/42)**2-((z-659)/53)**2)
    eastern=13*exp(-((x-239)/53)**2-((z-728)/56)**2)
    skin=1.3*sin(x*.169+z*.082)+.8*sin(z*.171-x*.111)
    bed=fan+(western if d<0 else eastern)+skin
    old,oldmat,oldwater=row[x];q=fen.fade((z-591)/29)
    mat='tuff' if sin(x*.16+z*.076)<.3 else 'basalt'
    if bed<level+14:mat='gravel' if dist<width+6 else 'coarse_dirt'
    elif bed<level+34 and sin(x*.068-z*.119)>.55:mat='grass_block'
    if q<.3:mat=oldmat
    y=round(old+(bed-old)*q);w=None
    if dist<width:
        w=round(level);y=w-1-int(dist<width*.7);mat='gravel'
    if z<595 and oldwater is not None and dist<width+3:
        w=round(level);y=min(w-1,y)
    # The approach is a purposefully open, inclined ring rather than a pad.
    if 204<=x<=253 and 705<=z<=747:
        ring=hypot((x-228)*.86,(z-726)*1.05)
        y=round(max(99,99+(x-205)*.073+4*fen.fade((ring-11)/11)+skin*.55))
        if 229<=x<=249 and 714<=z<=737:y=min(103,y)
        if x<208 and abs(z-725)<4:y=99
        w=None
    return [y,mat,w]

def generate(base,dungeon=None):
    if (base['width'],base['depth'])!=(WIDTH,SEAM) or 'zapdos_galescar' not in base:
        raise ValueError('Requires exact Galescar Shelf geometry, width 320 and seam 592')
    soil=list(base['terrain'])+[[terrain(base['terrain'][-1],x,z) for x in range(WIDTH)] for z in range(SEAM,DEPTH)]
    cuts={name:fen.lane(k) for name,k in ROUTES.items()}
    bridge=set()
    for x in range(173,202):
        for z in range(688,693):
            if abs(x-profile(z)[0])<15:bridge.add((x,z))
    blends={}
    for key,lane in cuts.items():
        width=4.1 if key=='Crown Traverse' else 6.2
        for (x,z),y in lane.items():
            for u in range(x-7,x+8):
                for v in range(max(SEAM,z-7),z+8):
                    dis=hypot(x-u,z-v)
                    if dis>width or (u,v) in bridge or soil[v][u][2] is not None:continue
                    if 204<=u<=253 and 705<=v<=747:continue
                    rank=(round(dis,4),y,key,width)
                    if (u,v) not in blends or rank<blends[u,v]:blends[u,v]=rank
    for (x,z),(dist,y,k,r) in blends.items():
        old,mat,w=soil[z][x]
        if old<y-4 and abs(x-profile(z)[0])<13:continue
        shoulder=.9 if k=='Crown Traverse' else 1.55
        soil[z][x][0]=round(y+(old-y)*fen.fade((dist-shoulder)/(r-shoulder)))
        if dist<=shoulder:soil[z][x][1]='coarse_dirt' if k=='Crown Traverse' else 'gravel'
    cells={}
    def put(x,y,z,m):
        if not(0<=x<WIDTH and base['base_y']<=y<163 and SEAM<=z<DEPTH):
            raise ValueError(('outside Thunderhead authoring bounds',x,y,z,m))
        cells[x,y,z]=m
    def top(x,z):return soil[z][x][0]
    # Multiple pressure joints carry across the saddle. Speleological void stays wet below.
    for x,z in bridge:
        if z not in (689,690,691) and (x+z)%4==0:continue
        h=min(94,87+int(abs(x-profile(z)[0])*.48)+int(z==690))
        for y in range(h,95):put(x,y,z,'andesite' if (x+y)%7==0 else 'basalt')
        if z in (689,691) and x%3!=1:put(x,95,z,'cobblestone_wall')
        if z==690:
            for y in (95,96):put(x,y,z,'air')
    for x,z,h in RIBS:
        for u,v,k in ((x,z,h),(x-1,z+1,h-2),(x+1,z,h-2),(x+1,z+1,h-4)):
            if 204<=u<=253 and 705<=v<=747:continue
            if (u,v) in blends and blends[u,v][0]<2.7:continue
            for i in range(1,k+1):
                put(u,top(u,v)+i,v,'polished_basalt' if i%4==0 else 'basalt')
    # Counterscar ledges cap the slow route on its upwind side and stop short of the travel axis.
    for start,end,offset in ((636,647,-3),(651,658,-3),(669,679,-3)):
        for (x,z),y in cuts['Lee Road'].items():
            if not start<=z<=end:continue
            blockx=x+offset
            for v in range(top(blockx,z)+1,y+4):
                put(blockx,v,z,'tuff' if (v+z)%4 else 'basalt')
            if z not in (start,end) and z%5!=0:
                put(blockx+1,y+4,z,'basalt')
                if z%3==0:put(blockx+2,y+4,z,'tuff')
    # Cairns mark ends of the exposed traverse, not every cell.
    for x,z in ((140,638),(161,681)):
        y=top(x,z)
        put(x,y+1,z,'tuff_bricks');put(x,y+2,z,'andesite')
    # Disused elevated lookout on one short spur; rails stop the obvious drop.
    for x in range(237,243):
        for z in range(692,697):
            if max(abs(239-x),abs(694-z))>2 and (x+z)%2:continue
            put(x,102,z,'tuff_bricks')
            for y in range(103,106):put(x,y,z,'air')
    for x,z in ((238,692),(239,692),(240,692),(241,693),(241,694),(241,695)):
        put(x,103,z,'cobblestone_wall')
    for y in range(103,108):put(240,y,696,'stripped_spruce_log')
    put(240,108,696,'lightning_rod');put(239,105,696,'waxed_weathered_cut_copper')
    put(239,103,696,'tuff_bricks');put(239,104,696,'lantern')
    # The entrance crosses between two non-identical pieces of a collapsed storm instrument.
    for x in range(200,205):
        for z in range(723,728):
            if x==204 and abs(z-725)>1:continue
            if x<203 and abs(z-725)>1:continue
            put(x,99,z,'tuff' if x<203 else 'polished_andesite')
            for h in range(100,104):put(x,h,z,'air')
    for x,z,n in ((201,723,6),(203,723,8),(202,727,5),(203,727,4)):
        y=top(x,z)
        for h in range(100,100+n):
            put(x,h,z,'polished_tuff' if (h-100)%4 else 'polished_basalt')
        put(x,100+n,z,'waxed_weathered_cut_copper')
    put(203,108,723,'lightning_rod')
    put(203,104,727,'waxed_exposed_cut_copper')
    # Explicit authored path centers override scenic debris and bridge joints, never the water.
    for key in ('Crown Traverse','Barometer Walk','Lee Road'):
        for (x,z),y in cuts[key].items():
            put(x,y,z,'andesite' if (x,z) in bridge else ('coarse_dirt' if key=='Crown Traverse' else 'gravel'))
            for dy in (1,2):put(x,y+dy,z,'air')
    placed=dungeon(put,top) if dungeon else {}
    placed=placed if isinstance(placed,dict) else {}
    d=dict(base,depth=DEPTH,title='Stormlee to Thunderhead Divide',terrain=soil,
        blocks=[*base['blocks'],*[[x,y,z,m] for (x,y,z),m in sorted(cells.items())]],
        sites={**base['sites'],**SITES,**placed.get('sites',{})},routes={**base['routes'],**{k:[[x,z,y] for (x,z),y in v.items()] for k,v in cuts.items()}})
    dist=g.walk(d)
    habitats=[]
    for x0,z0,x1,z1 in PADS:
        points=[(x,y,z) for x,y,z in dist if x0<=x<=x1 and z0<=z<=z1 and
            (x,z) not in blends and (x+z)%2==0 and y==top(x,z)+1]
        habitats.append(sorted(points))
    d['zapdos_thunderhead']=dict(level_band=[7,10],bounds=[0,SEAM,319,DEPTH-1],coordinate_space='local_sandbox',
        status='geometry_only_dormant_unplaced',connection=list(JOIN),cameras=CAMERAS,
        bridge_underflow=[188,58,690],
        habitats=[dict(label=n,status='geometry_only_no_spawns',cells=h) for n,h in zip(('Leeward Scree','Stormglass Bench'),habitats)],
        dungeon=dict(name='Thunderhead Array',feet=list(ENTRY),next=list(NEXT),inward='east',
            reserve=list(BOWL),vertical_reserve=[97,116],status='authored_volume' if dungeon else 'receiving_lane_and_open_bowl_only'),
        controls=placed.get('anchors',{}),reachable=len(dist),steps_to_entrance=dist.get(ENTRY))
    return d

def main():
    p=ArgumentParser(description=__doc__);p.add_argument('--galescar',type=Path,required=True)
    p.add_argument('--dungeon',type=Path);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--manifest',type=Path,required=True);a=p.parse_args()
    raw=a.galescar.read_bytes();d=generate(json.loads(raw),fen.load_dungeon(a.dungeon));m=d['zapdos_thunderhead']
    if m['steps_to_entrance'] is None:raise ValueError('Thunderhead Array is unreachable')
    m['input_sha256']=sha256(raw).hexdigest()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(d,separators=(',',':')),encoding='utf8');a.manifest.write_text(json.dumps(m,indent=2)+'\n',encoding='utf8')
    print(d['title'],m['reachable'],m['steps_to_entrance'])

if __name__=='__main__':main()
