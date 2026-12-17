"""Stillwing Sanctuary: hand-shaped Articuno terrain; no imports from earlier maps."""
from collections import deque
import argparse
import json
from math import exp, hypot, floor, ceil, sin, cos, sqrt
from pathlib import Path

WIDTH, DEPTH, BASE = 320, 256, 48
SPAWN = (158,112,116) # x, feet, z
RESERVE=(143,96,175,130)
# Points are x, z, support Y. Curves are intentionally not shortest graph edges.
WAYS = {
    'windbreak_approach': [(81,79,94),(93,85,98),(105,86,101),(112,91,103),
                          (119,99,104),(126,104,107),(133,109,109),(139,111,111),(142,113,111),(145,113,111)],
    'departure': [(159,125,111),(159,131,111),(160,138,109),(164,147,107),(162,157,105),
                  (155,163,103),(147,169,100),(143,175,96),(133,180,94),(124,185,92),
                  (115,193,91),(108,204,88),(101,214,84),(96,223,81),(93,239,77)],
    'vista_branch': [(133,180,94),(126,177,94),(121,173,94),(116,169,93),(112,168,93)],
}
ROUTE_HALF={'windbreak_approach':2.1,'departure':2.2,'vista_branch':1.3}
SITES = {
    'stillwing_sanctuary': {'name':'Stillwing Sanctuary','x':158,'z':116,'kind':'sanctuary','feet_y':112,'radius':5},
    'windbreak_approach': {'name':'Windbreak Approach','x':93,'z':85,'kind':'trail','feet_y':99,'radius':5},
    'south_landing': {'name':'South Landing','x':162,'z':157,'kind':'trail','feet_y':106,'radius':4},
    'lee_overlook': {'name':'Lee Overlook','x':112,'z':168,'kind':'overlook','feet_y':94,'radius':3},
    'shelterwood_pass': {'name':'Shelterwood Pass','x':96,'z':223,'kind':'departure','feet_y':82,'radius':5},
}
CAMERAS=[
 ('Windbreak Approach',(105,102,86),(145,122,113)),
 ('Last Turn',(133,110,109),(151,121,113)),
 ('Sanctuary Arrival',SPAWN,(170.5,115.85,112.6)),
 ('South Landing',(162,106,157),(157,125,116)),
 ('First Vista',(115,92,193),(131,91,231)),
]
# Knots of the glacial valleys, moraine ridges and prows. No randomized heightfields.
WEST_KNOTS=[(0,121),(32,128),(67,111),(91,109),(120,105),(151,98),(173,92),(216,87),(255,81)]
EAST_KNOTS=[(0,110),(34,125),(58,135),(86,135),(116,134),(153,125),(188,110),(224,101),(255,91)]
THALWEG=[(0,196,89),(38,214,87),(83,207,84),(122,224,80),(167,233,76),(199,249,71),(255,235,66)]
LEDGE=[(88,124,106),(108,140,112),(130,156,110),(153,159,105),(181,140,94),(213,111,87),(255,94,79)]
GROVES=[
 [(60,128),(65,134),(61,143),(72,144),(78,153),(74,159),(84,164)],
 [(91,168),(93,174),(87,181),(98,186),(91,193),(101,200)],
 [(121,156),(123,164),(129,162),(125,173),(130,174)],
 [(70,221),(75,220),(82,220),(79,227),(86,230),(81,235),(73,241),(106,232),(113,235)],
 [(274,178),(280,184),(270,189),(280,197),(290,206),(285,214),(274,225)]
]
AIRLIKE={'air','fern','short_grass','snow'}


def clamp(v,lo=0,hi=1):return min(hi,max(lo,v))
def fade(x):return (u:=clamp(x))*u*(3-2*u)
def curve(knots,z):
    for a,b in zip(knots,knots[1:]):
        if z<=b[0]:
            f=fade((z-a[0])/(b[0]-a[0]))
            return tuple(x+(y-x)*f for x,y in zip(a[1:],b[1:]))
    return knots[-1][1:]
def section(knots,z):
    # Piecewise-linear thalweg: changing gradient without backwater inversions.
    for a,b in zip(knots,knots[1:]):
        if z<=b[0]:
            f=clamp((z-a[0])/(b[0]-a[0]))
            return tuple(x+(y-x)*f for x,y in zip(a[1:],b[1:]))
    return knots[-1][1:]
def bedrock(x,z):
    tx,fy=section(THALWEG,z)
    west=curve(WEST_KNOTS,z)[0];east=curve(EAST_KNOTS,z)[0]
    d=x-tx
    flank=east if d>0 else west
    widening=48+10*fade((z-122)/120)
    # Glaciated trough: broad wet floor, thicker near headwall on east.
    side=fade((abs(d)-7)/widening) if d>0 else fade((abs(d)-8)/107)
    outer=fy+(flank-fy)*side
    spur_x,spur_y=curve(LEDGE,z)
    prow=fy+(spur_y-fy)*exp(-((x-spur_x)/(34+z*.04))**2)*fade((z-53)/31)
    # Folded cirque headwalls and oblique rock band above sheltered terrace.
    wall=44*exp(-(((x-168)-(z-51)*.75)/43)**2-((z-47)/36)**2)
    buttress=22*exp(-(((x-279)+(z-66)*.47)/36)**2-((z-57)/66)**2)
    # Downwind western reentrant; not a whole world-edge rim around a square.
    cleft=9*exp(-(((x-107)-(z-106)*.81)/15)**2-((z-111)/51)**2)
    h=max(outer,prow)+wall+buttress-cleft
    h+=1.4*sin((x+z*.51)*.161)+.8*sin((z-x*.21)*.19)
    # Nested central ledge is at a naturally reached contour; masonry footprint
    # support is narrower than its weathered ramp shoulder.
    terrace=fade((24-abs(x-156))/15)*fade((29-abs(z-114))/14)
    h=h*(1-terrace)+111*terrace
    w=None; c='gneiss'
    on_ice=(z<95 and abs(d)<12+7*(1-z/96))
    if on_ice:
        c='packed_ice' if abs(d)>3 else 'blue_ice'
        h=min(h,fy+3)
    elif abs(d)<3.0+2.0*fade((z-144)/98) and z>=95:
        w=round(fy)
        h=min(h,w-1-int(abs(d)<1.4));c='gravel'
    elif z>=95 and abs(d)<11 and h<fy+3.8:
        c='gravel'
    elif h>=123 and (z<122 or x>211):
        c='snow_block' if (5*x+2*z)%49>2 else 'gneiss'
    else:
        dx=abs(d)
        # Tune the snowmelt woodland edge by elevation, wind shelter and a
        # broad oblique drainage contour rather than a north/south block row.
        lee_edge=125+7*sin(z*.041)-5*cos(z*.087)
        forest_reach=(h<94 or h<102 and x<lee_edge and z>118+7*sin(x*.063))
        open_slope=(z-185)/24+(98-h)/19+.41*sin(x*.083+z*.035)+.22*cos(z*.23-x*.19)
        if forest_reach:c='grass_block' if open_slope>.35 else 'podzol'
        elif h<112 and z>137+11*sin(x*.057) and x<173+8*cos(z*.047):c='coarse_dirt'
        elif abs((h+x*.13-z*.24)%18-8)<2.3:c='andesite'
        else:c='gneiss'
    return [round(h),('stone' if c=='gneiss' else c),w]

def cells(points):
    result={}
    for (x,z,h),(X,Z,H) in zip(points,points[1:]):
        n=max(abs(X-x),abs(Z-z))
        for t in range(n+1):
            p=(round(x+(X-x)*t/n),round(z+(Z-z)*t/n))
            y=round(h+(H-h)*t/n)
            if result:
                u,v=next(reversed(result))
                if u!=p[0] and v!=p[1]:result[(p[0],v)]=y
            result[p]=y
    return result

def generate(architecture=None):
    terrain=[[bedrock(x,z) for x in range(WIDTH)] for z in range(DEPTH)]
    routes={name:cells(points) for name,points in WAYS.items()}
    treads={}
    for name,route in routes.items():
        half=ROUTE_HALF[name]
        for (x,z),h in route.items():
            for u in range(x-6,x+7):
                for v in range(z-6,z+7):
                    d=hypot(u-x,v-z)
                    if d>half+3.2 or terrain[v][u][2] is not None:continue
                    tap=(d,h,name)
                    if (u,v) not in treads or tap<treads[(u,v)]:treads[u,v]=tap
    for (x,z),(d,h,name) in treads.items():
        prev,mat,w=terrain[z][x]
        half=ROUTE_HALF[name]
        if d<=half:
            # Alternating stone lands across the stairs/turns makes rise readable.
            mat=('stone_bricks' if x>=117 and name=='windbreak_approach' and (x+z//2)%6<2
                 else 'andesite' if name!='departure' or z<181
                 else 'gravel' if z%7<3 else 'dirt_path')
            terrain[z][x]=[h,mat,None]
        else:
            terrain[z][x][0]=round(h+(prev-h)*fade((d-half)/3.2))
    # The sheltered throne platform alone has firm support. Bedrock under the
    # articulated side wings remains irregular and is the architect's footing.
    for z in range(109,121):
        for x in range(151,166):
            terrain[z][x]=[111,'andesite',None]
    # Joint threshold interfaces rather than an entire rectangular plaza.
    for z in range(110,117):
        for x in range(139,146):terrain[z][x]=[111,'andesite',None]
    for z in range(125,132):
        for x in range(156,162):terrain[z][x]=[111,'andesite',None]
    overlay={}
    def put(x,y,z,m):
        if not(0<=x<WIDTH and BASE<=y<186 and 0<=z<DEPTH):
            raise ValueError((x,y,z,m))
        overlay[x,y,z]=m
    def top(x,z):return terrain[z][x][0]
    for groups in GROVES:
        for i,(x,z) in enumerate(groups):
            h=top(x,z)
            if (x,z) in treads or h>105:continue
            draw_tree(put,x,h,z,4+i%3)
    # Material continuity: glacial erratics only in the waterward recess and lee.
    for x,z,n in ((72,103,4),(69,98,2),(92,108,3),(82,125,2),(116,133,4),(164,165,2),(176,174,4),(141,198,3)):
        for v in range(-n,n+1):
            for u in range(-n,n+1):
                if abs(u)+abs(v)>n+1 or (x+u,z+v) in treads:continue
                y=top(x+u,z+v)
                for j in range(1,max(1,n-(abs(u)+abs(v))//2)):
                    put(x+u,y+j,z+v,'tuff' if j==1 else 'andesite')
    # Off-axis edge protection only where the authored trail skirts steep ground.
    for x,z in ((125,102),(130,105),(136,108),(140,110),(155,135),(160,144),(166,147),(165,156)):
        if (x,z) in treads and treads[(x,z)][0]<1.5:continue
        y=top(x,z);put(x,y+1,z,'cobblestone');put(x,y+2,z,'spruce_fence')
    # Resting rail at return vista prevents false onward jumps without a world wall.
    for x,z in ((111,168),(110,169),(109,169),(109,170)):
        if (x,z) not in treads or treads[(x,z)][0]>1:
            put(x,top(x,z)+1,z,'cobblestone')
    geometry=architecture(put,top) if architecture else {}
    if geometry and tuple(geometry.get("anchor",SPAWN))!=SPAWN:
        raise ValueError("Architecture does not agree with authored Articuno spawn.")
    sites={k:dict(v) for k,v in SITES.items()}
    for index,(name,(x,y,z)) in enumerate(geometry.get("services",{}).items(),1):
        sites[f"stillwing_service_{index}"]={'name':name,'x':x,'z':z,'feet_y':y,'kind':'service','radius':2}
    return dict(schema='origins-world-zero/1',title='Stillwing Sanctuary',width=WIDTH,depth=DEPTH,base_y=BASE,
                terrain=terrain,blocks=[[x,y,z,m] for (x,y,z),m in sorted(overlay.items())],
                spawn=[SPAWN[0],SPAWN[2]],spawn_y=SPAWN[1],
                realms={'articuno':{'status':'built' if architecture else 'terrain_only',
                                   'sanctuary':'Stillwing Sanctuary','anchor':list(SPAWN),'yaw':-108,'pitch':-10},
                        'zapdos':{'status':'planned'},'moltres':{'status':'planned'}},
                sites=sites,routes={k:[[x,z,y] for (x,z),y in r.items()] for k,r in routes.items()},
                cameras=[{'label':label,'feet':feet,'toward':aim} for label,feet,aim in CAMERAS],
                authored_architecture=bool(architecture),return_deck=[])

def draw_tree(put,x,y,z,n):
    for j in range(1,n+1):put(x,y+j,z,'spruce_log')
    for j,r in ((n-3,2),(n-2,1),(n-1,2),(n,1),(n+1,0)):
        for a in range(-r,r+1):
            for b in range(-r,r+1):
                if abs(a)+abs(b)<=r+1 and (a or b or j>n):
                    put(x+a,y+j,z+b,'spruce_leaves')

def read_voxels(world):
    overlay={(x,y,z):m for x,y,z,m in world['blocks']}
    def at(x,y,z):
        if not(0<=x<world['width'] and 0<=z<world['depth'] and y>=world['base_y']):return 'air'
        if (x,y,z) in overlay:return overlay[x,y,z]
        ground,surface,wet=world['terrain'][z][x]
        if y==ground:return surface
        if y<ground:return 'dirt' if y>=ground-2 and surface=='grass_block' else 'stone'
        return 'water' if wet is not None and y<=wet else 'air'
    return at

def paths(world,start=SPAWN):
    """Cardinal voxel walk: actual support and headroom on step-up/down."""
    G=world['terrain'];at=read_voxels(world)
    tops={}
    for x,y,z,m in world['blocks']:
        if m not in AIRLIKE:tops[x,z]=max(y,tops.get((x,z),0))
    def valid(x,y,z):
        return at(x,y-1,z) not in AIRLIKE|{'water'} and at(x,y,z) in AIRLIKE and at(x,y+1,z) in AIRLIKE
    if not valid(*start):raise ValueError(('unwalkable spawn',start))
    q=deque([start]);seen={start:0}
    while q:
        x,y,z=q.popleft()
        for u,v in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
            if not(0<=u<world['width'] and 0<=v<world['depth']):continue
            ground=G[v][u][0]
            if ground>y+4 and (u,v) not in tops: continue
            for h in (y,y+1,y-1):
                k=(u,h,v)
                if k in seen or not valid(u,h,v):continue
                if h>y and at(x,h+1,z) not in AIRLIKE:continue
                if h<y and at(u,y+1,v) not in AIRLIKE:continue
                seen[k]=seen[x,y,z]+1
                q.append(k)
    return seen

def ray(at,a,b):
    along=tuple(q-p for p,q in zip(a,b));steps=max(1,ceil(hypot(*along)*8))
    for i in range(1,steps):
        if at(*(floor(p+q*i/steps) for p,q in zip(a,along))) not in AIRLIKE:return False
    return True

def first_opaque(at,a,b):
    along=tuple(q-p for p,q in zip(a,b));steps=max(1,ceil(hypot(*along)*10))
    for i in range(1,steps+1):
        xyz=tuple(floor(p+q*i/steps) for p,q in zip(a,along))
        mat=at(*xyz)
        if mat not in AIRLIKE:return xyz,mat
    return None,None

def load_module(path):
    import importlib.util
    spec=importlib.util.spec_from_file_location('stillwing_architecture',path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    return m.architecture

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--architecture',type=Path)
    cli.add_argument('--output',type=Path,required=True)
    opts=cli.parse_args()
    world=generate(load_module(opts.architecture) if opts.architecture else None)
    opts.output.parent.mkdir(parents=True,exist_ok=True)
    opts.output.write_text(json.dumps(world,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    print(world['title'],world['width'],world['depth'],'architecture='+str(world['authored_architecture']),opts.output)
if __name__=='__main__':main()
