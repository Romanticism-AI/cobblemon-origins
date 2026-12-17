"""Stormlee Sanctuary and its first wet-meadow trade route, authored from zero."""
from collections import deque
from pathlib import Path
from math import exp,hypot,sin,cos,atan2,degrees,floor,ceil
import argparse
import json
import importlib.util

WIDTH,DEPTH,BASE=320,248,50
SPAWN=(132,88,113)
YAW=-79
PITCH=-3
SHELTER=(119,99,145,127)
AIRLIKE={'air','fern','short_grass','sugar_cane','reeds','tall_grass'}
# x,z,support Y. Flow is towards the east/southern estuary, not a wrapped moat.
PRIMARY=[(0,173,78),(42,169,77),(75,177,76),(102,185,75),(140,194,74),
         (158,189,73),(180,184,72),(213,193,72),(247,205,71)]
SECONDARY=[(68,224,76),(87,225,75),(117,220,75),(143,216,74),(159,216,73),
           (178,211,72),(196,207,72),(214,194,72)]
SHEAR=[(0,119,107),(44,109,106),(89,114,109),(124,113,105),(150,105,103),
       (177,94,97),(211,84,93),(247,76,89)]
LOW_BANK=[(0,261,92),(55,257,90),(94,248,86),(141,245,82),(174,251,82),(203,260,82),(247,286,79)]
# Ordered hand-authored field routes. Causeway deliberately carries through the
# two wet threads at one level, while retaining eroded ground between them.
ROUTES={
    'shelter_exit':[(132,113,87),(134,116,87),(134,119,87),(137,121,87),(145,121,87)],
    'trade_trail':[(145,121,87),(150,126,86),(154,133,84),(158,140,82),(162,149,80),
                   (167,155,78),(174,158,77),(180,157,76),(196,157,76),(208,157,76),
                   (224,157,76),(234,159,77),(241,165,78),(249,172,80)],
    'meadow_verge':[(162,149,80),(160,155,79),(159,162,78),(161,169,77),(167,174,77),(172,178,76)],
}
SITES={
    'stormlee_sanctuary':{'name':'Stormlee Sanctuary','x':132,'z':113,'feet_y':88,'kind':'sandbox_sanctuary','radius':5},
    'reedlock_causeway':{'name':'Reedlock Causeway','x':194,'z':157,'feet_y':77,'kind':'bridge','radius':5},
    'tollreed_exchange':{'name':'Tollreed Exchange','x':249,'z':172,'feet_y':81,'kind':'trade','radius':4},
}
# Authored recharge/approach clusters with no production drops.
WILLOWS=((160,106),(167,117),(163,128),(152,145),(154,156),(157,172),(168,186),
         (250,151),(254,154),(259,163),(260,178),(249,181),(258,189),(255,193))
ALDERS=((135,88),(141,89),(149,96),(149,107),(126,133),(132,142),(136,150),
        (147,176),(152,183),(156,190),(168,197),(170,208),(167,218),
        (253,132),(255,139),(264,147),(268,160),(268,171),(278,178))

def fade(a):
    a=min(1,max(0,a));return a*a*(3-2*a)
def linear(knots,z):
    if z<knots[0][0]:return knots[0][1:]
    for u,v in zip(knots,knots[1:]):
        if z<=v[0]:
            d=(z-u[0])/(v[0]-u[0])
            return tuple(a+(b-a)*d for a,b in zip(u[1:],v[1:]))
    return knots[-1][1:]

def geology(x,z):
    channel,river=linear(PRIMARY,z)
    shear,crest=linear(SHEAR,z)
    eastbank,limit=linear(LOW_BANK,z)
    d=x-channel
    base=river+2.5
    # Cross-section: steep west shear, sheltered platform under its shoulder,
    # then long low flood meadow and east's old permeable freight terrace.
    if d<0:
        base+=(crest-river-3)*fade((abs(d)-13)/max(19,channel-shear))
        if x<shear:
            base+=4*sin(z*.042)*fade((shear-x)/11)
        toe=4.5*exp(-((x-124)/25)**2-((z-115)/43)**2)
        base+=toe
    else:
        base+=(limit-river-2)*fade((d-22)/max(30,eastbank-channel-10))
    # Oblique pillows and one diagonal fault face, not concentric rock walls.
    basalt_crease=3.1*exp(-((x-shear+8+(z-117)*.14)/14)**2)*sin(z*.23)
    base+=basalt_crease+1.1*sin(x*.105+z*.028)+.85*cos(z*.13-x*.065)
    terrace=fade((23-abs(x-132))/14)*fade((23-abs(z-114))/13)
    base=base*(1-terrace)+87*terrace
    sx,water2=linear(SECONDARY,z)
    ds=abs(x-sx)
    width=3.9+1.3*sin(z*.074)
    other=2.6 if 68<=z<=213 else 0
    flooded=None
    m='grass_block'
    if abs(d)<width or other and ds<other:
        flooded=round(min(river,water2)) if abs(d)<width and other and ds<other else round(river if abs(d)<width else water2)
        base=flooded-1-int(abs(d)<width*.45 or other and ds<1.2)
        m='gravel' if abs(d)<width else 'mud'
    elif abs(d)<width+7 or other and ds<other+5:
        base=max(base,river+.7)
        m='mud' if min(abs(d)-width,ds-other if other else 10)<2.6 else 'coarse_dirt'
    elif x<shear+13:
        m='basalt' if base>89 and (int(base)+z//12)%8<6 else 'tuff'
    elif x>eastbank-17:
        m='coarse_dirt' if z>130 and base>78 else 'grass_block'
    if 118<=x<=146 and 98<=z<=129 and base<87.5:
        m='andesite'
    return [round(base),m,flooded]

def gridline(points):
    out={}
    for (x,z,y),(X,Z,Y) in zip(points,points[1:]):
        steps=max(abs(X-x),abs(Z-z));assert steps
        for i in range(steps+1):
            p=round(x+(X-x)*i/steps),round(z+(Z-z)*i/steps)
            h=round(y+(Y-y)*i/steps)
            if out:
                a,b=next(reversed(out))
                if a!=p[0] and b!=p[1]:out[p[0],b]=h
            out[p]=h
    return out

def tree(put,x,y,z,n,willow=False):
    for h in range(1,n+1):put(x,y+h,z,'oak_log' if willow else 'birch_log')
    for h,r in ((max(3,n-2),2),(max(3,n-1),3 if willow else 2),(n,1),(n+1,0)):
        for u in range(-r,r+1):
            for v in range(-r,r+1):
                if abs(u)+abs(v)<=r+1 and (u or v or h>n):
                    put(x+u,y+h,z+v,'oak_leaves' if willow else 'birch_leaves')

def generate(architecture=None):
    rows=[[geology(x,z) for x in range(WIDTH)] for z in range(DEPTH)]
    routes={key:gridline(row) for key,row in ROUTES.items()}
    chosen={}
    for key,section in routes.items():
        for (x,z),y in section.items():
            for u in range(x-6,x+7):
                for v in range(z-6,z+7):
                    d=hypot(u-x,v-z)
                    if d>5.8 or rows[v][u][2] is not None:continue
                    prop=(d,y,key)
                    if (u,v) not in chosen or prop<chosen[u,v]:chosen[u,v]=prop
    for (x,z),(d,y,key) in chosen.items():
        old,m,w=rows[z][x]
        if d<=1.9:rows[z][x]=[y,'andesite' if z<=131 else 'gravel' if key=='trade_trail' else 'coarse_dirt',None]
        else:rows[z][x][0]=round(y+(old-y)*fade((d-1.9)/3.9))
    for z in range(110,117):
        for x in range(129,137):rows[z][x]=[87,'andesite',None]
    for z in range(119,124):
        for x in range(140,148):rows[z][x]=[87,'andesite',None]
    overlays={}
    def put(x,y,z,m):
        if not (0<=x<WIDTH and BASE<=y<165 and 0<=z<DEPTH): raise ValueError((x,y,z,m))
        overlays[(x,y,z)]=m
    def top(x,z):return rows[z][x][0]
    for i,(x,z) in enumerate((*WILLOWS,*ALDERS)):
        if (x,z) in chosen or rows[z][x][2] is not None:continue
        tree(put,x,top(x,z),z,4+i%3,i<len(WILLOWS))
    for z in range(72,222,3):
        a,_=linear(PRIMARY,z);b,_=linear(SECONDARY,z)
        for x in set(round(n+delta+sin(z*.51)) for n in (a,b) for delta in (-9,-8,-7,6,7,9)):
            h,m,w=rows[z][x]
            if (x,z) in chosen or w is not None:continue
            if m in ('mud','coarse_dirt') and (z+x)%7<5:
                put(x,h+1,z,'fern' if (x+z)%5==0 else 'short_grass')
        if z%9==0:
            for x in (round(a-2),round(b+1)):
                w=rows[z][x][2]
                if w is not None and (x,z) not in chosen:put(x,w+1,z,'lily_pad')
    # Build decking exclusively over wetted spans. The dry continuation is
    # graded gravel. Bridges are not independently scattered props.
    wet_x=[]
    for (x,z),y in routes['trade_trail'].items():
        if rows[z][x][2] is None:continue
        wet_x.append(x)
        for q in (z-1,z,z+1):
            put(x,y,q,'spruce_planks')
            put(x,y+1,q,'air');put(x,y+2,q,'air')
        for q in (z-2,z+2):
            put(x,y+1,q,'stripped_spruce_log' if x%4==0 else 'spruce_fence')
            if x%4==0:
                for h in range(top(x,q)+1,y+1):put(x,h,q,'stone_bricks')
    # Freight station at the east bank: short shaped eave over a workbench,
    # posts support roof and rock pads under posts rather than a free platform.
    for x,z,y in ((245,170,83),(245,175,84),(251,170,84),(252,174,85)):
        put(x,top(x,z)+1,z,'andesite')
        for h in range(top(x,z)+2,y+1):put(x,h,z,'stripped_oak_log')
    for z in range(170,176):
        for x in range(245,253):
            h=84+int(z>=173)
            if x in (245,252) and z in (170,175):continue
            put(x,h,z,'weathered_copper' if x<249 else 'spruce_planks')
    put(247,81,173,'cartography_table')
    put(248,81,174,'barrel')
    put(245,83,173,'lantern')
    # Architecture is not reused. A terrain-only render leaves this roof absent.
    art=architecture(put,top) if architecture else {}
    if art and tuple(art.get('anchor',SPAWN))!=SPAWN:raise ValueError('Art and terrain disagree on Stormlee feet')
    meta=dict(name='Stormlee Sanctuary',anchor=list(SPAWN),yaw=YAW,pitch=PITCH,
              status='isolated_architecture' if architecture else 'terrain_only',realm='Zapdos')
    sites={k:dict(v) for k,v in SITES.items()}
    for i,(name,(x,y,z)) in enumerate(art.get('services',{}).items()):
        sites['stormlee_service_'+str(i)]={'name':name,'x':x,'z':z,'feet_y':y,'kind':'service','radius':2}
    return dict(schema='origins-world-zero/1',title='Stormlee Sanctuary',width=WIDTH,depth=DEPTH,base_y=BASE,
      terrain=rows,blocks=[[x,y,z,m] for (x,y,z),m in sorted(overlays.items())],
      spawn=[132,113],spawn_y=88,sandbox_arrival=meta,realms={k:{'status':'planned'} for k in ('articuno','zapdos','moltres')},
      sites=sites,routes={k:[[x,z,y] for (x,z),y in row.items()] for k,row in routes.items()},return_deck=[],
      emerged_wet_crossings=sorted(set(wet_x)),authored_architecture=bool(architecture),
      cameras=[
       {'label':'Stormlee Arrival','feet':SPAWN,'toward':[145.5,90.31,116.0]},
       {'label':'Meadow Prospect','feet':[150,87,126],'toward':[199,78,153]},
       {'label':'Reedlock Causeway','feet':[181,77,157],'toward':[216,76,157]},
       {'label':'Tollreed Exchange','feet':[242,79,166],'toward':[249,83,173]},
      ])

def access(d):
    sparse={(x,y,z):m for x,y,z,m in d['blocks']}
    def at(x,y,z):
        if not (0<=x<d['width'] and 0<=z<d['depth'] and y>=BASE):return 'air'
        if (x,y,z) in sparse:return sparse[x,y,z]
        h,m,w=d['terrain'][z][x]
        if y==h:return m
        if y<h:return 'stone'
        return 'water' if w is not None and y<=w else 'air'
    return at

def walk(d):
    at=access(d)
    def safe(x,y,z):
        return at(x,y-1,z) not in AIRLIKE|{'water','spruce_fence'} and all(at(x,y+i,z) in AIRLIKE for i in (0,1))
    if not safe(*SPAWN):raise ValueError('No valid stormlee sandbox spawn')
    nodes={SPAWN:0};q=deque([SPAWN])
    while q:
        x,y,z=q.popleft()
        for u,v in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            if not(0<=u<WIDTH and 0<=v<DEPTH):continue
            for h in (y,y+1,y-1):
                p=u,h,v
                if p in nodes or not safe(*p):continue
                if h>y and at(x,h+1,z) not in AIRLIKE:continue
                if h<y and at(u,y+1,v) not in AIRLIKE:continue
                nodes[p]=nodes[x,y,z]+1;q.append(p)
    return nodes

def load_art(path):
    if path is None:return None
    spec=importlib.util.spec_from_file_location('stormlee_art',path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod.architecture

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--architecture',type=Path);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args(); d=generate(load_art(a.architecture))
    a.output.parent.mkdir(exist_ok=True,parents=True)
    a.output.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    print(d['title'],d['width'],d['depth'],d['sandbox_arrival']['status'],len(d['blocks']))
if __name__=='__main__':main()
