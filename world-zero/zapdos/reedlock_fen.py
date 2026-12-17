"""Reedlock Fen: a contiguous level 1–3 Zapdos sandbox extension."""
from collections import deque
from hashlib import sha256
import importlib.util
import argparse
import json
from math import exp,sin,hypot
from pathlib import Path

WIDTH,SEAM,DEPTH=320,248,424
SPAWN=(132,88,113)
INLET=(215,73,365)
OUTLET=(167,73,365)
AIRLIKE={'air','short_grass','fern','reeds'}
FLOW=((247,205,71),(270,215,70),(289,218,69),(310,222,69),(328,232,68),
      (348,238,67),(368,238,67),(395,224,66),(423,218,65))
CUTS={
 'towpath':[(249,248,75),(251,260,75),(254,271,75),(255,284,75),(253,296,74),
             (248,305,73),(244,319,72),(245,333,72),(246,341,72),(245,346,71),
             (240,347,71),(230,347,71),(225,352,72),(224,357,72),(220,362,72),(215,365,72)],
 'reedfan_bend':[(253,296,74),(246,298,74),(241,301,73),(239,307,73),(238,314,72),(244,319,72)],
}
SITES={
 'towline_shed':{'name':'Towline Shed','x':257,'z':286,'feet_y':76,'kind':'shelter','radius':4},
 'reedfan_bank':{'name':'Reedfan Bank','x':235,'z':301,'feet_y':73,'kind':'hunt','radius':4},
 'claywater_bend':{'name':'Claywater Bend','x':239,'z':326,'feet_y':71,'kind':'hunt','radius':4},
 'reedglass_sluice':{'name':'Reedglass Sluice','x':215,'z':365,'feet_y':73,'kind':'dungeon','radius':5},
}
POINTS=[
 ('stormreed_1',234,305,'fern','Stormreed Fiber'),
 ('stormreed_2',235,308,'short_grass','Stormreed Fiber'),
 ('stormreed_3',236,312,'fern','Stormreed Fiber'),
 ('silt_clay_1',242,322,'clay','Silt Clay'),
 ('silt_clay_2',243,339,'clay','Silt Clay'),
]
WILLOWS=((235,263),(240,267),(246,275),(239,280),(238,283),(232,286),(227,294),
         (229,303),(231,312),(246,320),(249,324),(252,328),(250,340),(255,344),
         (223,345),(218,349),(222,355),(227,353),(246,375),(256,380),
         (177,315),(181,322),(183,329),(176,336),(162,339),(159,349),(161,379),
         (150,391),(158,403),(175,409),(186,401))

def fade(f):
    f=min(1,max(0,f));return f*f*(3-2*f)
def course(z):
    for a,b in zip(FLOW,FLOW[1:]):
        if z<=b[0]:
            t=max(0,(z-a[0])/(b[0]-a[0]));return tuple(x+(y-x)*t for x,y in zip(a[1:],b[1:]))
    return FLOW[-1][1:]

def hydro(edge,x,z):
    cx,water=course(z);d=x-cx
    limit=7+1.25*sin(z*.084)
    waterplain=water+1.85+(13 if d<0 else 11)*fade((abs(d)-10)/(63 if d<0 else 56))
    hill=water+16*exp(-((x-192-(z-365)*.13)/38)**2-((z-367)/37)**2)
    ground=max(waterplain,hill)+.64*sin(x*.18+z*.22)+.67*sin(z*.072-x*.08)
    mat='grass_block' if abs(d)>17 else 'coarse_dirt'
    w=None
    if abs(d)<limit:
        w=round(water);ground=w-1-int(abs(d)<limit*.6)
        mat='mud' if abs(d)>limit*.7 else 'gravel'
    elif abs(d)<limit+6:
        mat='mud'
    if 168<=x<=214 and 344<=z<=386:
        q=fade((x-168)/10)*fade((386-z)/5)*fade((z-344)/5)
        ground=max(ground,71+12*q)
        if 175<=x<=214 and 352<=z<=379:ground=max(80,ground)
        if x==168 and abs(z-365)<=2:ground=max(79,ground)
        w=None
        mat='grass_block' if z%8<6 else 'tuff'
    # Low oxbow west of the embankment; it never intersects the main towpath.
    if 142<=x<=162 and 350<=z<=381:
        arc=149+.022*(z-365)**2
        if abs(x-arc)<2.6:
            w=67;ground=min(ground,65);mat='mud'
    old,prev,oldwater=edge[x];c=fade((z-247)/20)
    y=round(old*(1-c)+ground*c)
    if c<.4 and w is None:mat=prev
    if w is not None:y=min(y,w-1)
    if z<250 and oldwater is not None and abs(d)<limit+2:
        w=round(water);y=min(y,w-1);mat='gravel'
    return [max(51,y),mat,w]

def lane(knots):
    out={}
    for (x,z,h),(X,Z,H) in zip(knots,knots[1:]):
        n=max(abs(X-x),abs(Z-z))
        for i in range(n+1):
            p=(round(x+(X-x)*i/n),round(z+(Z-z)*i/n))
            y=round(h+(H-h)*i/n)
            if out:
                a,b=next(reversed(out))
                if a!=p[0] and b!=p[1]:out[p[0],b]=y
            out[p]=y
    return out

def willow(put,x,y,z,n):
    for a in range(1,n+1):put(x,y+a,z,'oak_log')
    for h,r in ((n-2,2),(n-1,3),(n,2),(n+1,1)):
        for u in range(-r,r+1):
            for v in range(-r,r+1):
                if abs(u)+abs(v)<=r+1 and (u or v or h>n):
                    put(x+u,y+h,z+v,'oak_leaves')

def generate(base, dungeon=None):
    if (base['width'],base['depth'])!=(WIDTH,SEAM) or tuple(base.get('sandbox_arrival',{}).get('anchor',()))!=SPAWN:
        raise ValueError('Requires the exact Stormlee/Tollreed district as authored sandbox input')
    soil=base['terrain']+[[hydro(base['terrain'][-1],x,z) for x in range(WIDTH)] for z in range(SEAM,DEPTH)]
    routes={k:lane(v) for k,v in CUTS.items()}
    paths={}
    for key,path in routes.items():
        for (x,z),y in path.items():
            for u in range(x-7,x+8):
                for v in range(max(SEAM,z-7),z+8):
                    dis=hypot(u-x,v-z)
                    if dis>6.4 or soil[v][u][2] is not None or (168<=u<=214 and 344<=v<=386):continue
                    rank=dis,y,key
                    if (u,v) not in paths or rank<paths[u,v]:paths[u,v]=rank
    for (x,z),(dis,y,key) in paths.items():
        old,mat,_=soil[z][x]
        if dis<1.75:soil[z][x]=[y,'gravel' if key=='towpath' else 'coarse_dirt',None]
        else:soil[z][x][0]=round(y+(old-y)*fade((dis-1.75)/4.65))
    cells={}
    def put(x,y,z,m):
        if not(0<=x<WIDTH and base['base_y']<=y<165 and SEAM<=z<DEPTH):raise ValueError(('Outside new fen',x,y,z,m))
        cells[x,y,z]=m
    def top(x,z):return soil[z][x][0]
    for i,(x,z) in enumerate(WILLOWS):
        if (x,z) not in paths and soil[z][x][2] is None:willow(put,x,top(x,z),z,5+i%2)
    for z in range(279,411,3):
        centre,_=course(z)
        for u in (-11,-9,-7,7,8,10,14):
            x=round(centre+u+sin(z*.5))
            h,m,w=soil[z][x]
            if not w and (x,z) not in paths and m in ('mud','coarse_dirt'):
                put(x,h+1,z,'fern' if (x+z)%5==0 else 'short_grass')
        x=round(centre-2);_,_,w=soil[z][x]
        if w is not None and z%9==0 and (x,z) not in paths:put(x,w+1,z,'lily_pad')
    crossed=[]
    for (x,z),y in routes['towpath'].items():
        if soil[z][x][2] is None:continue
        crossed.append((x,y,z))
        for v in (z-1,z,z+1):
            put(x,y,v,'spruce_planks')
            for i in (1,2,3):put(x,y+i,v,'air')
        for v in (z-2,z+2):
            if x%4==0:
                for h in range(top(x,v)+1,y+2):put(x,h,v,'stripped_oak_log')
            else:
                put(x,y,v,'spruce_planks');put(x,y+1,v,'spruce_fence')
    # Freight lean-to: the working edge stays outside the walk axis, footings
    # sit on the natural bench, no square cut into the flood meadow.
    for z in range(283,291):
        for x in range(256,263):
            if ((x-259)/3.3)**2+((z-287)/4.4)**2>1:continue
            h=top(x,z)
            for i in range(min(74,h),75):put(x,i,z,'stone')
            put(x,75,z,'oak_planks')
            for i in (1,2,3,4):put(x,75+i,z,'air')
    for x,z in ((257,284),(260,284),(257,290),(261,289)):
        for h in range(76,81):put(x,h,z,'stripped_oak_log')
    for x in range(257,262):
        for z in range(284,291):put(x,80+int(z>=288),z,'spruce_planks')
    put(260,76,287,'barrel');put(259,76,289,'cartography_table')
    put(258,76,284,'stripped_oak_log');put(258,77,284,'lantern')
    # A lateral hydraulic gate set in a low embankment. Paired retaining
    # cheeks expose the channel and sills; no symmetrical temple front.
    for z in range(359,372):
        for x in range(215,222):
            if abs(z-365)<=2:
                put(x,72,z,'stone_bricks' if x<=217 else 'andesite')
                for y in range(73,77):put(x,y,z,'air')
            elif x<=219 and abs(z-365)<=5:
                for y in range(72,77+int(x<217)):put(x,y,z,'tuff_bricks' if y<75 else 'mossy_cobblestone')
    for z in (362,368):
        for y in range(73,77):put(215,y,z,'stripped_oak_log')
    for z in range(362,369):put(215,77,z,'spruce_planks')
    for x,z in ((219,362),(220,367)):
        put(x,73,z,'andesite');put(x,74,z,'lantern')
    # Inlet dry lane is three clear cells wide around each authored center.
    for (x,z),y in routes['towpath'].items():
        if x<222 and z>=360:
            put(x,y,z,'andesite')
            for i in (1,2,3):put(x,y+i,z,'air')
    # Daylight inspection pocket reached from the controlled interior only;
    # old masonry forms its stopping edge and makes the wet drop explicit.
    for x in range(164,168):
        for z in range(363,368):
            put(x,72,z,'andesite')
            for y in range(73,78):put(x,y,z,'air')
    for x,z in [(164,z) for z in range(363,368)]+[(x,z) for x in range(165,168) for z in (363,367)]:
        put(x,73,z,'mossy_cobblestone');put(x,74,z,'oak_fence')
    for key,x,z,m,_ in POINTS:
        y=top(x,z)
        if soil[z][x][2] is not None or (x,z) in paths and paths[x,z][0]<2:
            raise ValueError(('Resource on wet/travel lane',key,x,z))
        put(x,y if m=='clay' else y+1,z,m)
    geo=dungeon(put,top) if dungeon else {}
    d=dict(base,depth=DEPTH,title='Stormlee Sanctuary & Reedlock Fen',terrain=soil,
           blocks=[*base['blocks'],*[[x,y,z,m] for (x,y,z),m in sorted(cells.items())]],
           sites={**base['sites'],**SITES},
           routes={**base['routes'],**{k:[[x,z,y] for (x,z),y in path.items()] for k,path in routes.items()}},
           reedglass_stage='authored_volume' if dungeon else 'entrance_geometry_only')
    if geo and isinstance(geo.get('anchors'),dict):
        d['reedglass_anchors']=geo['anchors']
    if geo and isinstance(geo.get('sites'),dict):
        for k,v in geo['sites'].items():
            if k in d['sites']:raise ValueError(('Existing site overwrite',k))
            d['sites'][k]=v
    reached=walk(d)
    d['zapdos_fen']=manifest(d,reached,paths,sorted(set(crossed)))
    d['fen_cameras']=[
        dict(label='Tollreed Outbound',feet=[249,76,248],toward=[254,79,288]),
        dict(label='Towline Shed',feet=[257,76,286],toward=[250,77,302]),
        dict(label='Reedfan Bank',feet=[239,74,307],toward=[226,70,313]),
        dict(label='Reedglass Sluice - Approach',feet=[224,73,357],toward=[215.5,75,365.5]),
        dict(label='Reedglass Inlet',feet=list(INLET),toward=[203,75,365.5]),
    ]
    return d

def read(d):
    cache={(x,y,z):m for x,y,z,m in d['blocks']}
    def at(x,y,z):
        if not(0<=x<d['width'] and 0<=z<d['depth'] and y>=d['base_y']):return 'air'
        if (x,y,z) in cache:return cache[x,y,z]
        h,m,w=d['terrain'][z][x]
        if y<h:return 'stone'
        if y==h:return m
        return 'water' if w is not None and y<=w else 'air'
    return at

def walk(d):
    at=read(d)
    def valid(x,y,z):
        return at(x,y-1,z) not in AIRLIKE|{'water','lily_pad','spruce_fence','oak_fence'} and all(at(x,y+i,z) in AIRLIKE for i in (0,1))
    if not valid(*SPAWN):raise ValueError('No dry Stormlee sandbox spawn')
    nodes={SPAWN:0};q=deque([SPAWN])
    while q:
        x,y,z=q.popleft()
        for a,b in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            if not(0<=a<d['width'] and 0<=b<d['depth']):continue
            for h in (y,y+1,y-1):
                p=a,h,b
                if p in nodes or not valid(*p):continue
                if h>y and at(x,h+1,z) not in AIRLIKE:continue
                if h<y and at(a,y+1,b) not in AIRLIKE:continue
                nodes[p]=nodes[x,y,z]+1;q.append(p)
    return nodes

def manifest(d,reached,paths,crossings):
    at=read(d)
    wet=d['terrain']
    def player_foot(x,z):return wet[z][x][0]+1
    nodes=[]
    for i,x,z,m,name in POINTS:
        y=player_foot(x,z)
        block=(x,y-1 if m=='clay' else y,z)
        if at(*block)!=m:raise ValueError(('Missing exact source material',i,block,at(*block)))
        use=[(u,player_foot(u,v),v) for u,v in ((x-1,z),(x+1,z),(x,z-1),(x,z+1))
             if (u,player_foot(u,v),v) in reached and abs(y-player_foot(u,v))<=1]
        if not use:raise ValueError(('No dry node player position',i,x,z))
        nodes.append(dict(id=i,block=list(block),material=m,use_from=list(use[0]),output_candidate=name,
                          status='geometry_only_no_harvest'))
    hunts=[]
    for key,b in [('reedfan_bank',(230,300,244,315)),('claywater_bend',(232,321,246,334))]:
        x0,z0,X,Z=b
        result=[[x,player_foot(x,z),z] for z in range(z0,Z+1) for x in range(x0,X+1)
                if (x+2*z)%3==0 and (x,player_foot(x,z),z) in reached and
                not any((p:=paths.get((x+u,z+v))) is not None and p[0]<2 for u in (-1,0,1) for v in (-1,0,1))]
        if len(result)<6:raise ValueError(('Hunt area disconnected',key,len(result)))
        hunts.append(dict(id=key,label=SITES[key]['name'],bounds=b,cells=result,status='geometry_ready_no_spawns'))
    return dict(name='Reedlock Fen',levels=[1,2,3],coordinate_space='local_sandbox',bounds=[0,SEAM,WIDTH-1,DEPTH-1],
        realm_status='planned_only_unplaced',bridged_wet_cells=crossings,resources=nodes,hunts=hunts,
        entrance=dict(name='Reedglass Sluice',feet=list(INLET),next=[214,73,365],inward='west',status=d['reedglass_stage']),
        outlet=dict(name='Blind Forebay',feet=list(OUTLET),status='inspection_only'),
        reachable_count=len(reached))

def load_dungeon(path):
    if path is None:return None
    s=importlib.util.spec_from_file_location('reedglass_sluice',path)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
    return m.architecture

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stormlee',type=Path,required=True);p.add_argument('--dungeon',type=Path)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--manifest',type=Path)
    a=p.parse_args();raw=a.stormlee.read_bytes()
    d=generate(json.loads(raw),load_dungeon(a.dungeon))
    d['zapdos_fen']['input_sha256']=sha256(raw).hexdigest()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    if a.manifest:a.manifest.write_text(json.dumps(d['zapdos_fen'],ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(d['title'],d['reedglass_stage'],d['zapdos_fen']['reachable_count'])

if __name__=='__main__':main()
