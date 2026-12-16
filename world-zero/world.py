"""Quebrada Ciega: standalone clean-room voxel graybox. Standard library only."""
import json, math, sys
from collections import deque
from pathlib import Path

WIDTH, DEPTH, BASE = 144, 128, 36
# y below is the supporting voxel. Length and travel cost are distinct.
ROUTES={
    'refuge':[(39,112,54),(39,93,54),(41,84,55)],
    'river':[(41,84,55),(46,73,54),(48,63,54),(49,54,55),(49,46,55),(48,38,56),(51,30,57)],
    'ridge':[(41,84,55),(34,80,57),(27,75,60),(23,69,62),(19,61,64),
             (20,52,65),(24,45,65),(29,37,66),(36,34,64),(42,34,61),(46,33,59),(48,32,58),(51,30,57)],
    'east':[(79,30,57),(82,35,57),(83,41,57),(89,42,57),(101,42,57)],
    'east_return':[(83,41,57),(86,53,58),(84,61,57),(79,67,56),(76,75,55)],
    'west_return':[(51,75,55),(48,77,55),(41,84,55)],
}
SITES={
    'guide':{'name':'Guardia del Cauce','x':39,'z':94,'kind':'quest'},
    'junction':{'name':'Cruce de las dos huellas','x':41,'z':84,'kind':'fork'},
    'ford':{'name':'Paso del Malacate','x':65,'z':30,'kind':'bridge'},
    'watch':{'name':'Diente Rojo','x':29,'z':37,'kind':'lookout'},
    'reedbed':{'name':'Junqueras del Cuenco','x':48,'z':63,'kind':'gathering'},
    'survey':{'name':'Medidor de crecidas','x':84,'z':41,'kind':'quest'},
    'lever':{'name':'Contrapeso de la compuerta','x':101,'z':42,'kind':'quest'},
    'return':{'name':'Vado de servicio','x':61,'z':75,'kind':'shortcut'},
}
REFERENCES=[
    'https://forums.wynncraft.com/threads/2-1-rekindled-world-changelog.316880/',
    'https://hypixel.net/threads/skyblock-patch-0-12-crystal-hollows.4373121/',
    'https://saoworld.net/es/wiki/quests/en-route-vers-le-sud',
    'https://www.worldpainter.net/trac/wiki/Manual/Concepts',
]
SOLID_EXCEPT={'air','water','fern','grass','short_grass','reeds'}

def blend(x,a,b):
    k=max(0,min(1,(x-a)/(b-a)))
    return k*k*(3-2*k)

def river(z):
    return 63+6*math.sin(z*.070)+2*math.sin(z*.145+1.1)

def stream_height(z):
    return 49+round((127-z)*.043)

def terrain(x,z):
    w=stream_height(z)
    d=abs(x-river(z))
    # Carved bed, flood benches and terraces precede all sites/roads.
    if d<3.7+0.8*math.sin(z*.11):
        return [w-2-(1 if d<1.6 else 0),'gravel',w]
    if d<6.2:
        y=w-1+round((d-3.7)*.82)
        if y<w:return [y,'mud',w]
        return [y,'gravel',None]
    west=max(0,river(z)-x)
    east=max(0,x-river(z))
    north=blend(100-z,4,76)
    drift=.5*math.sin((x+z)*.16)+.36*math.cos(x*.25-z*.12)+.41*math.sin(z*.13)
    moraine=12*math.exp(-((x-17)/24)**2-((z-43)/42)**2)
    bedrock=14*math.exp(-((x-112)/32)**2-((z-28)/34)**2)
    bank=2.0+min(4,(d-6.2)*.18)
    rim=max(blend(15-x,1,12),blend(x-128,1,12),blend(12-z,1,12),blend(z-116,1,10))
    y=round(w+bank+(moraine+bedrock)*north+drift+rim*(9+2*math.sin((x+z)*.21)))
    if east>28 and z<52 and y>=63: surface='andesite'
    elif rim>.65: surface='tuff'
    elif west>22 and z<67 and y>=61: surface='podzol'
    elif d<10 and y<=w+3: surface='mud'
    else:surface='grass_block'
    return [y,surface,None]

def sample(waypoints):
    cells={}
    for (x,z,h),(X,Z,H) in zip(waypoints,waypoints[1:]):
        n=max(abs(X-x),abs(Z-z))
        for t in range(n+1):
            a,b,y=round(x+(X-x)*t/n),round(z+(Z-z)*t/n),round(h+(H-h)*t/n)
            if cells:
                u,v=next(reversed(cells))
                if u!=a and v!=b:cells[(a,v)]=y
            cells[(a,b)]=y
    return cells

def build():
    ground=[[terrain(x,z) for x in range(WIDTH)] for z in range(DEPTH)]
    solid={}
    route_cells={name:sample(w) for name,w in ROUTES.items()}
    paths={}
    def put(x,y,z,m):
        if not (0<=x<WIDTH and BASE<=y<96 and 0<=z<DEPTH):raise ValueError((x,y,z,m))
        solid[(x,y,z)]=m
    def top(x,z):return ground[z][x][0]
    # Foot grading limited to worn tread + shoulder; natural bench remains untouched.
    for name,route in route_cells.items():
        for (x,z),h in route.items():
            for u in range(x-3,x+4):
                for v in range(z-3,z+4):
                    dist=math.hypot(u-x,v-z)
                    if dist>3.5 or ground[v][u][2] is not None:continue
                    item=(dist,h,name)
                    if (u,v) not in paths or item<paths[(u,v)]:paths[(u,v)]=item
    for (x,z),(dist,h,name) in paths.items():
        y,surface,water=ground[z][x]
        if dist<=1.5:ground[z][x]=[h,'gravel' if name in ('river','east_return') else 'coarse_dirt',None]
        elif dist<=3.5:ground[z][x][0]=round(h+(y-h)*blend(dist,1.5,3.5))
    # Ground vegetation is conditional on water/slope/height, not uniform scatter.
    for z in range(6,DEPTH-6):
        for x in range(6,WIDTH-6):
            h,s,water=ground[z][x]
            if (x,z) in paths or water is not None:continue
            d=abs(x-river(z))
            m=(x*53+z*79+x*z*13)%109
            if s=='mud' and d<11 and m<28:put(x,h+1,z,'reeds')
            elif s=='podzol' and 22<z<77 and x<39 and m==7 and not (19<=x<=34 and 29<=z<=41):
                put(x,h+1,z,'spruce_log');put(x,h+2,z,'spruce_log');put(x,h+3,z,'spruce_log')
                for u,a,b in ((0,4,0),(-1,3,0),(1,3,0),(0,3,1),(0,3,-1),(0,3,0)):
                    put(x+u,h+a,z+b,'spruce_leaves')
            elif s=='grass_block' and m<13:put(x,h+1,z,'short_grass')
    # Public bridge is elevated above the meandering stream, with two human-height sides.
    for x in range(51,80):
        y=57
        for z in (29,30,31):
            put(x,y,z,'spruce_planks')
            for a in (1,2,3):put(x,y+a,z,'air')
        if x in (54,64,73,78):
            for z in (28,32):
                for a in range(max(49,top(x,z)),59):put(x,a,z,'stripped_spruce_log')
        if 54<=x<=77:
            for z in (28,32):
                if x%4!=1:put(x,58,z,'spruce_fence')
    # Return deck appears only once its existing counterweight is turned. No teleport.
    return_deck=[]
    for x in range(51,77):
        y=55
        for z in (74,75,76):
            return_deck.append([x,y,z,'spruce_planks'])
            for a in (1,2,3):return_deck.append([x,y+a,z,'air'])
    for x in (52,75):
        for z in (73,77):
            for y in range(top(x,z),58):put(x,y,z,'stripped_spruce_log')
        put(x,57,73,'lantern')
    # Small cave built around a drainage interruption, not a repetitious arena.
    # Verifiable first-person deep opening is interrupted only by its bend and
    # overlying native hillside. Human work is a timber brace and pipe/track.
    for x in range(89,107):
        for z in range(37,48):
            d=abs(z-41)+.45*abs(z-43)
            ytop=round(63+1.5*math.sin(x*.51+z*.32)-d*.45+min(3,(x-89)*.22))
            if x<92 and d>3.7:continue
            for y in range(57,max(59,ytop)+1):put(x,y,z,'andesite' if (x+3*z+y)%7>1 else 'tuff')
    for x in range(89,105):
        cz=42 if x<97 else 43
        for z in range(cz-2,cz+3):
            put(x,57,z,'gravel' if z==cz else 'andesite')
            for y in range(58,62 if x<92 else 63):put(x,y,z,'air')
    for x,z in ((91,40),(91,44),(96,40),(96,44)):
        put(x,57,z,'andesite')
        for y in (58,59,60):put(x,y,z,'stripped_spruce_log')
    for x in (91,96):
        for z in range(40,45):put(x,61 if x==91 else 62,z,'spruce_planks')
    for x,z in ((90,40),(94,44),(102,44),(85,39)):
        put(x,59,z,'lantern')
        put(x,58,z,'andesite')
    for z in (38,39):
        for x in range(97,104):
            put(x,56,z,'andesite');put(x,57,z,'water');put(x,58,z,'air')
    for x in range(88,93):put(x,57,43,'weathered_copper')
    put(89,58,40,'andesite');put(89,59,40,'lantern')
    # Hazard doesn't count as a traversable floor. The chamber dry lane remains wide.
    put(103,58,43,'copper_block');put(103,59,43,'dark_oak_planks')
    # Refuge and lookout are reserved for separately authored art when supplied.
    try:
        from landmark_art import architecture
    except ImportError:
        architecture=None
    if architecture:architecture(put,top)
    else:
        for x in range(33,39):
            for z in range(91,98):
                for y in (54,60):put(x,y,z,'spruce_planks')
                if x==33 or z in (91,97):
                    for y in range(55,60):put(x,y,z,'spruce_planks')
        put(38,56,94,'lantern')
        for y in range(66,73):
            for x in (27,28):
                for z in (33,34):put(x,y,z,'red_sandstone')
    from authored_content import load_for_world
    return dict(schema='origins-world-zero/1',title='Quebrada Ciega',width=WIDTH,depth=DEPTH,base_y=BASE,
                terrain=ground,blocks=[[x,y,z,m] for (x,y,z),m in sorted(solid.items())],
                spawn=[39,112],spawn_y=55,sites=SITES,return_deck=return_deck,
                routes={k:[[x,z,h] for (x,z),h in v.items()] for k,v in route_cells.items()},
                references=REFERENCES,**load_for_world())

def voxel(d,layers,x,y,z):
    if not(0<=x<d['width'] and 0<=z<d['depth']) or y<d['base_y']:return 'void'
    if (x,y,z) in layers:return layers[(x,y,z)]
    h,mat,water=d['terrain'][z][x]
    if y==h:return mat
    if y<h:return 'dirt' if y>=h-2 and mat=='grass_block' else 'stone'
    return 'water' if water is not None and y<=water else 'air'

def walkable(d,open_return=False):
    layers={(x,y,z):m for x,y,z,m in d['blocks']}
    if open_return: layers.update({(x,y,z):m for x,y,z,m in d['return_deck']})
    result={}
    for z in range(d['depth']):
        for x in range(d['width']):
            y=d['terrain'][z][x][0]
            for h in range(y-4,y+10):
                if voxel(d,layers,x,h,z) in SOLID_EXCEPT:continue
                if not all(voxel(d,layers,x,h+i,z) in SOLID_EXCEPT-{'water'} for i in (1,2)):continue
                result.setdefault((x,z),[]).append(h)
    return result

def reachable(d,open_return=False):
    floors=walkable(d,open_return)
    start=(*d['spawn'],d['spawn_y']-1)
    q=deque([start]);steps={start:0}
    while q:
        x,z,y=q.popleft()
        for u,v in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
            for h in floors.get((u,v),()):
                key=u,v,h
                if abs(h-y)<=1 and key not in steps:
                    steps[key]=steps[(x,z,y)]+1
                    q.append(key)
    return steps

def main():
    root=Path(__file__).resolve().parent
    out=Path(sys.argv[1]) if len(sys.argv)>1 else root/'build'
    out.mkdir(parents=True,exist_ok=True)
    data=build()
    serialized=json.dumps(data,separators=(',',':'),ensure_ascii=False)
    (out/'Quebrada-Ciega.json').write_text(serialized,encoding='utf-8')
    template=(root/'viewer.html').read_text(encoding='utf-8')
    (out/'ORIGINS-Quebrada-Ciega.html').write_text(template.replace('/* WORLD_DATA */',serialized),encoding='utf-8')
    print(out.resolve())
if __name__=='__main__':main()
