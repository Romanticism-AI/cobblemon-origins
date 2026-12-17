"""Hangingwater Pass, physical Articuno level 4–6 extension of Shelterwood."""
import argparse, json, importlib.util
from math import sin,cos,exp,hypot,ceil,floor
from pathlib import Path
from hashlib import sha256
from shelterwood_sector import walk, voxels, cells, AIRLIKE

BASE_REV='3478de35d2c00f3345d7a9cd52b61ab3f67d7228'
WIDTH,SEAM,DEPTH=320,432,608
ENTRY=(214,79,553)
SPAWN=(158,112,116)
PASSES={
    'hangingwater_pass':[(174,432,84),(175,440,83),(176,450,82),(173,460,80),
                        (166,473,78),(169,480,77),(178,486,76),(188,490,75),(188,496,75),
                        (196,498,75),(202,509,76),(209,519,77),(211,530,78),
                        (216,540,79),(217,546,78),(214,553,78)],
    'frostiron_cut_trail':[(166,473,78),(162,474,79),(156,476,80),(154,479,80),
                          (152,483,79),(149,485,79)],
    'forebay_verge':[(196,498,75),(200,497,75),(204,498,74),(207,501,73),(209,504,73)],
}
RIVER=((431,239,59),(450,243,58),(472,251,57),(497,265,57),(518,271,56),(546,268,55),
       (571,278,55),(600,286,54),(607,286,54))
# Perched tributary moves south then east to offshoot and main valley below.
# (x,z,water support height). All early pools lie east of the route/forge.
TRIBUTARY=((226,480,81),(226,489,80),(229,500,76),(231,509,72),
           (237,517,68),(248,525,63),(258,532,59),(268,538,55))
CREST=((431,157,87),(455,147,92),(472,142,91),(493,139,94),(519,150,99),
       (540,156,100),(564,166,103),(586,172,108),(607,183,108))
INTAKE_HILL=((513,214,76),(533,213,81),(549,213,87),(569,215,93),(591,219,94),(607,221,91))
SITES={
 'frostiron_cut':{'name':'Frostiron Cut','x':154,'z':479,'feet_y':81,'kind':'mine','radius':4},
 'hangingwater_forge':{'name':'Hangingwater Forge','x':188,'z':490,'feet_y':76,'kind':'forge','radius':4},
 'iceglass_relay':{'name':'Iceglass Relay','x':214,'z':553,'feet_y':79,'kind':'dungeon','radius':5},
}
ORE=[
 ('frostiron_1',(152,80,475),(152,81,476)),
 ('frostiron_2',(150,80,480),(151,80,480)),
 ('frostiron_3',(147,79,486),(148,80,486)),
]
# Material depth bands tilt into the seam; the extraction face is not three
# floor markers floating loose in a generic flat quarry.
LEDGE=[(145,467),(147,468),(146,471),(149,472),(148,474),(149,474),
       (151,475),(152,475),(153,475),(150,479),(149,480),(150,480),
       (146,485),(146,486),(147,486),(147,487),(146,488)]
TREES=[
 (171,442),(179,446),(184,453),(184,460),(179,467),(176,474),
 (149,461),(147,457),(136,466),(134,470),(136,489),(139,495),(143,499),
 (169,491),(171,497),(173,504),(179,512),(176,518),(182,525),(187,528),
 (200,514),(202,518),(200,524),(194,532),(194,536),(199,543),
 (227,460),(221,465),(228,470),(242,471),(241,480),(242,489),
 (272,459),(279,464),(277,471),(280,478),(289,483),(293,494),
 (284,517),(283,521),(286,526),(297,535),(297,542),(296,549),
]

def fade(a):
    a=min(1,max(0,a));return a*a*(3-2*a)
def line(table,x):
    for a,b in zip(table,table[1:]):
        if x<=b[0]:
            d=max(0,(x-a[0])/(b[0]-a[0]))
            return tuple(u+(v-u)*d for u,v in zip(a[1:],b[1:]))
    return table[-1][1:]
def rivulet(x,z):
    best=(1e9,0)
    for (a,b,h),(c,d,y) in zip(TRIBUTARY,TRIBUTARY[1:]):
        dx,dz=c-a,d-b
        q=min(1,max(0,((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz)))
        delta=hypot(x-a-q*dx,z-b-q*dz)
        if delta<best[0]:best=(delta,round(h+(y-h)*q))
    return best

def form(edge,x,z):
    cx,water= line(RIVER,z);d=x-cx
    ridge,ry=line(CREST,z);hill,hy=line(INTAKE_HILL,z)
    west=x<cx
    rising=water+3+(ry-water-3)*fade((abs(d)-10)/(cx-ridge+10 if west else 57))
    if west:
        inversion=8*exp(-((x-184-(z-470)*.24)/27)**2-((z-484)/48)**2)
        rising=max(rising-inversion,water+(hy-water)*exp(-((x-hill)/41)**2)*fade((z-520)/34))
    else:
        rising+=11*exp(-((x-292+(z-520)*.13)/29)**2-((z-551)/70)**2)
    rising+=1.45*sin(z*.153+x*.165)+.56*cos(x*.28-z*.20)
    h=round(rising);mat='grass_block' if h<=75 else 'coarse_dirt' if h<=80 else 'andesite';wet=None
    if h>79 and x<164 and 453<z<521:
        mat='tuff' if (z+x//4+h)%11 in (1,2) else 'stone'
    if h>=94 and x<180 and z>540:mat='snow_block'
    if abs(d)<4.7+.9*sin(z*.072):
        wet=round(water);h=min(h,wet-1-int(abs(d)<2.1));mat='gravel'
    elif abs(d)<10 and h<=water+3:mat='gravel'
    distance,pool=rivulet(x,z)
    if distance<2.25 and 479<=z<=539:
        h=min(h,pool-1);wet=pool;mat='gravel'
    elif distance<5 and 479<=z<=539 and h<pool+4:mat='gravel'
    if 194<=x<=235 and 554<=z<=604:
        h=max(86,h);wet=None
        if h<90:mat='andesite'
    old,om,ow=edge[x]
    w=fade((z-431)/19)
    h=round(old*(1-w)+h*w)
    if w<.475 and wet is None:mat=om
    if wet is not None:h=min(h,wet-1)
    if z<=433 and ow is not None and abs(d)<8:
        wet=round(water);h=min(h,wet-1);mat='gravel'
    return [max(51,h),mat,wet]

def coppice(put,x,z,y,n):
    for h in range(1,n+1):put(x,y+h,z,'spruce_log')
    for j,r in ((max(3,n-3),2),(max(3,n-2),1),(n-1,2),(n,1),(n+1,0)):
        for u in range(-r,r+1):
            for v in range(-r,r+1):
                if abs(u)+abs(v)<=r+1 and (u or v or j>n):
                    put(x+u,y+j,z+v,'spruce_leaves')

def generate(base,dungeon=None):
    if (base['width'],base['depth'])!=(WIDTH,SEAM) or base['articuno_sector']['name']!='Shelterwood Basin':
        raise ValueError('Use the integrated Shelterwood Basin geometry at Articuno levels 1–3')
    if tuple(base['realms']['articuno']['anchor'])!=SPAWN or base['dungeon_status']!='authored_volume':
        raise ValueError('Stillwing spawn or the existing L3 dungeon is missing; load the actual integrated volume')
    floor=base['base_y']
    tiles=base['terrain']+[[form(base['terrain'][-1],x,z) for x in range(WIDTH)] for z in range(SEAM,DEPTH)]
    routes={s:cells(v) for s,v in PASSES.items()}
    paths={}
    for key,p in routes.items():
        for (x,z),y in p.items():
            for u in range(x-8,x+9):
                for v in range(max(SEAM,z-8),z+9):
                    d=hypot(u-x,v-z)
                    if d>7 or tiles[v][u][2] is not None or (194<=u<=235 and 554<=v<=604):continue
                    candidate=d,y,key
                    if (u,v) not in paths or candidate<paths[u,v]:paths[u,v]=candidate
    for (x,z),(distance,y,name) in paths.items():
        h,m,w=tiles[z][x]
        if distance<=1.65:
            tiles[z][x]=[y,'gravel' if name in ('hangingwater_pass','forebay_verge') else 'andesite',None]
        else:tiles[z][x][0]=round(y+(h-y)*fade((distance-1.65)/5.35))
    extra={}
    def put(x,y,z,m):
        if not(0<=x<WIDTH and floor<=y<186 and SEAM<=z<DEPTH):
            raise ValueError(('Must not alter existing world or bounds',x,y,z,m))
        extra[x,y,z]=m
    def top(x,z):return tiles[z][x][0]
    for i,(x,z) in enumerate(TREES):
        if (x,z) in paths or tiles[z][x][2] is not None or top(x,z)>94:continue
        coppice(put,x,z,top(x,z),4+i%4)
    # A continuous working bench behind one tilted iron-bearing face.
    for x,z in LEDGE:
        if (x,z) in paths and paths[x,z][0]<=1:continue
        y=top(x,z);lip=82+int(x>148)+int(z<475)
        for h in range(y+1,lip+1):
            put(x,h,z,'stone' if (x+z+h)%6 else 'tuff')
    for key,(ox,oy,oz),(ax,ay,az) in ORE:
        # Expose the one working normal, protecting the claimed node and its
        # dry approach while leaving other rock strata irregular.
        for z in range(az-1,az+2):
            for x in range(ax-1,ax+2):
                put(x,ay-1,z,'andesite')
                for y in range(ay,ay+4):put(x,y,z,'air')
        put(ox,oy,oz,'iron_ore')
        for y in range(oy-2,oy):put(ox,y,oz,'stone')
    # Industrial shelter built where water supply and dry pack route meet.
    # Structure has an asymmetric slanted eave, working interior, no doorway lock.
    for z in range(485,496):
        for x in range(184,194):
            ell=((x-188)/5.2)**2+((z-490)/6)**2
            if ell>1.05:continue
            for y in range(min(top(x,z),74),75):put(x,y,z,'andesite')
            put(x,75,z,'stone_bricks' if (x+z)%6==0 else 'andesite')
            for y in range(76,81):put(x,y,z,'air')
    for x,z,h in ((184,487,80),(185,493,81),(191,485,82),(193,490,83),(191,495,81)):
        for y in range(76,h+1):put(x,y,z,'stripped_spruce_log')
    for z in range(485,495):
        for x in range(185,193):
            if (x in (185,192) and z in (485,494)):continue
            put(x,81+(x>188)+(z>490),z,'deepslate_tiles' if z>487 else 'spruce_planks')
    for x,z,m in ((190,492,'blast_furnace'),(191,491,'smithing_table'),(190,493,'barrel'),
                  (188,486,'barrel'),(189,493,'anvil')):
        put(x,76,z,m)
    for x,z in ((184,487),(192,491)):
        for h in range(76,78):put(x,h,z,'stripped_spruce_log')
        put(x,78,z,'lantern')
    # A hydraulic flume hints what the route does; the standing trail never
    # crosses its channel. Posts carry a deliberately small raised lever rack.
    for x,z in ((210,505),(212,507),(214,509),(216,510),(218,511),(220,511),(221,510),(223,509)):
        y=72+int(x>217)
        for v in (-1,1):
            put(x,y+1,z+v,'spruce_planks')
        put(x,y,z,'spruce_planks')
    # Door cut sits inside actual hanging spur and overlooks a working bracket.
    # Exterior writes end at z553: the encounter owns the interior southward.
    for z in range(547,554):
        width=3 if z<551 else 2
        for x in range(214-width,215+width):
            put(x,78,z,'stone_bricks' if x in (212,216) else 'gravel')
            for y in range(79,84):put(x,y,z,'air')
    for x in (211,217):
        for h in (79,80,81,82,83):put(x,h,552,'stripped_spruce_log')
    for x in range(211,218):put(x,83,552,'spruce_planks')
    put(211,82,550,'stone_bricks');put(211,83,550,'lantern')
    encounter=dungeon(put,top) if dungeon else {}
    sites={**base['sites'],**SITES}
    fresh=dict(base,depth=DEPTH,title='Articuno — Stillwing to Iceglass Relay',terrain=tiles,
               blocks=[*base['blocks'],*[[x,y,z,m] for (x,y,z),m in sorted(extra.items())]],sites=sites,
               routes={**base['routes'],**{k:[[x,z,y] for (x,z),y in p.items()] for k,p in routes.items()}},
               upper_pass_stage='authored_volume' if dungeon else 'entrance_geometry_only')
    if encounter and isinstance(encounter.get('sites'),dict):
        for k,v in encounter['sites'].items():
            if k in fresh['sites']:raise ValueError(('overwrite',k))
            fresh['sites'][k]=v
    reached=walk(fresh)
    at,_=voxels(fresh)
    nodes=[]
    for key,block,use in ORE:
        if at(*block)!='iron_ore' or use not in reached or hypot(*[a-b for a,b in zip(block,use)])>2:
            raise ValueError(('Ore station not reachable',key,block,use,at(*block),reached.get(use)))
        nodes.append(dict(id=key,block=list(block),use_from=list(use),material='iron_ore',
                          output='Frostiron Ore',status='authored_geometry_external_harvest'))
    forge=(188,76,490)
    if forge not in reached:raise ValueError(('Forge dry station unavailable',forge))
    fresh['articuno_upper_pass']=dict(name='Hangingwater Pass',levels=[4,5,6],base_revision=BASE_REV,
        bounds=[0,SEAM,WIDTH-1,DEPTH-1],resources=nodes,forge=dict(name='Hangingwater Forge',feet=list(forge),
            bench=[190,76,492],status='authored_geometry_external_crafting'),
        entrance=dict(name='Iceglass Relay',feet=list(ENTRY),next=[214,79,554],status=fresh['upper_pass_stage']),
        combat_status='no_runtime_events_added_by_geometry',reachable_count=len(reached))
    fresh['upper_pass_cameras']=[
        dict(label='Eastern Bypass',feet=[174,85,432],toward=[167,87,473]),
        dict(label='Frostiron Cut',feet=[154,81,479],toward=[150,81,475]),
        dict(label='Hangingwater Forge',feet=[188,76,490],toward=[190,77.5,492]),
        dict(label='Iceglass Relay - Approach',feet=[216,80,540],toward=[214.5,81,552.5]),
        dict(label='Iceglass Relay - Entrance',feet=[214,79,553],toward=[214.5,80,561]),
    ]
    return fresh

def load_dungeon(path):
    if not path:return None
    spec=importlib.util.spec_from_file_location('iceglass_dungeon',path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod.architecture

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--shelterwood',required=True,type=Path);p.add_argument('--dungeon',type=Path)
    p.add_argument('--output',required=True,type=Path);p.add_argument('--manifest',type=Path)
    a=p.parse_args()
    raw=a.shelterwood.read_bytes()
    d=generate(json.loads(raw),load_dungeon(a.dungeon))
    d['articuno_upper_pass']['input_sha256']=sha256(raw).hexdigest()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    if a.manifest:
        a.manifest.parent.mkdir(parents=True,exist_ok=True)
        a.manifest.write_text(json.dumps(d['articuno_upper_pass'],ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(d['title'],d['depth'],d['upper_pass_stage'],d['articuno_upper_pass']['reachable_count'])
if __name__=='__main__':main()
