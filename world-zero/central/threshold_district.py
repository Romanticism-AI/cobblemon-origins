"""A 192×176 local neutral district, dormant until a world composer stitches its edges."""
import argparse
from collections import deque
import json,math
from pathlib import Path
from threshold_archive import NAME, SAGE, SOCKETS, design

BOUNDS=(-96,95,-83,92)
FLOOR=80
# (x, z, support height), manually graded in blocks. All local endpoints meet
# the archive module's sockets at exactly its floor; orientation is not lore.
ROUTES={
 'west':[(-96,-35,73),(-83,-35,73),(-74,-35,74),(-63,-35,75),(-63,-24,76),
         (-56,-24,77),(-56,-16,77),(-42,-16,78),(-42,-10,79),(-31,-10,80),
         (-31,-8,80),(-23,-8,80)],
 'east':[(95,-18,76),(79,-18,76),(69,-18,76),(69,-11,77),(57,-11,78),
         (57,0,78),(43,0,79),(43,-3,80),(24,-3,80)],
 'south':[(17,92,72),(17,78,72),(10,78,73),(10,63,75),(4,63,75),
          (4,52,76),(-3,52,77),(-3,40,78),(2,40,79),(2,22,80)],
}
NORMAL={'west':(-1,0,0),'east':(1,0,0),'south':(0,0,1)}
REVEAL=[(2,23,80),(2,19,80),(6,19,80),(10,19,80),(10,18,80)]
MOUTHS={
    'west':{'mark':(-78,78,-38),'material':'oxidized_copper','name':'High Aqueduct'},
    'east':{'mark':(74,80,-21),'material':'weathered_cut_copper','name':'Freight Shelf'},
    'south':{'mark':(20,78,75),'material':'cut_copper','name':'Silt Stair'},
}
WATER=69

def clamp(v,min_,max_):return min(max_,max(min_,v))

def smoothstep(x):
    t=clamp(x,0,1)
    return t*t*(3-2*t)

def height(x,z):
    # Cross-sections for a low fan, a northern broken escarpment, and a
    # west feeder shelf. Noise-free weathering: folded stratum + carved gullies.
    north=smoothstep((-z-17)/57)
    west=smoothstep((-x-19)/60)
    east=smoothstep((x-18)/56)
    south=smoothstep((z-18)/67)
    feeder=math.exp(-((z-(-.24*(-x)-10))/6.2)**2)*west
    bowl=math.exp(-((x-31)/27)**2-((z-53)/29)**2)*south
    terrace=round((13*north+9*west)/3)*3
    base=79+terrace-6*east-10*south-4.8*feeder-8.6*bowl
    detail=(math.sin((x+z*.48)/13)*2+math.cos((z-x*.19)/9)*1.45)
    edge=max(smoothstep((abs(x)-23)/12),smoothstep((abs(z)-21)/12))
    return round((1-edge)*79+edge*(base+detail))

def line(nodes):
    path=[]
    for (x,z,h),(a,b,k) in zip(nodes,nodes[1:]):
        assert (x==a) != (z==b)
        L=abs(a-x)+abs(b-z)
        sign=lambda n:(n>0)-(n<0)
        path.extend((x+i*sign(a-x),z+i*sign(b-z),round(h+(k-h)*i/L)) for i in range(L))
    return path+[nodes[-1]]

def road_profile(path, widths):
    # Nearest centerline controls shoulder grade, including deliberate curves.
    # Never allow shoulders to override centerline or create a two-block jump.
    grade={}
    for index,(x,z,h) in enumerate(path):
        w=widths(x,z)
        for dx in range(-w,w+1):
            for dz in range(-w,w+1):
                d=abs(dx)+abs(dz)
                if d>w: continue
                key=(x+dx,z+dz)
                if not(BOUNDS[0]<=key[0]<=BOUNDS[1] and BOUNDS[2]<=key[1]<=BOUNDS[3]):continue
                new=(d,index,h)
                if key not in grade or new<grade[key]:grade[key]=new
    return grade

class District:
    def __init__(self):
        self.solid={}
        self.terrain={(x,z):height(x,z) for x in range(BOUNDS[0],BOUNDS[1]+1)
                                     for z in range(BOUNDS[2],BOUNDS[3]+1)}
        self.wall={}
        self.route={key:line(nodes) for key,nodes in ROUTES.items()}
        self.reveal=line(REVEAL)
        self.roads=set()
        self.way_looks={}
        def put(x,y,z,m): self.solid[x,y,z]=m
        def mass(x0,x1,y0,y1,z0,z1,m):
            for z in range(z0,z1+1):
                for x in range(x0,x1+1):
                    for y in range(y0,y1+1):put(x,y,z,m)
        # Three layer cuts: mature pavement near Archive, broken raised stone
        # to the west, parallel teamster wheel guides to the east.
        mats={'west':'tuff_bricks','east':'andesite','south':'polished_tuff'}
        widths={'east':lambda x,z:5 if 42<x<82 else 3,
                'west':lambda x,z:3,'south':lambda x,z:3}
        for name,path in (*self.route.items(),('reveal',self.reveal)):
            profile=road_profile(path,widths.get(name,lambda x,z:1))
            for (x,z),(distance,index,y) in profile.items():
                # The base archive is responsible for its own circulation.
                if -23<=x<=24 and -21<=z<=22 and name!='reveal':continue
                nat=self.terrain[x,z]
                self.terrain[x,z]=y-1
                self.roads.add((x,z))
                p=mats.get(name,'tuff_bricks')
                if name=='east' and distance in (2,3):p='polished_tuff'
                if name=='west' and distance>=2:p='andesite'
                if name=='south' and distance==3:p='tuff'
                put(x,y,z,p)
                if nat < y:
                    for yy in range(max(nat,y-8),y):put(x,yy,z,'tuff')
                for yy in (y+1,y+2,y+3):put(x,yy,z,'air')

        # Feather high excavated faces into scored bedding. Purely subtractive,
        # outside paving: a ledge 4–5 blocks out, then a steeper inner bench.
        for name,radius in (('west',12),('east',8),('south',7)):
            for (x,z),(d,index,h) in road_profile(self.route[name],lambda *_:radius).items():
                if (x,z) in self.roads or abs(x)<=25 and -24<=z<=25:continue
                if d<4:continue
                y=h+1+max(0,d-4)//2+max(0,d-8)
                self.terrain[x,z]=min(self.terrain[x,z],y)

        # The terrain cap of the ruin is paved support or a cut foundation,
        # never earth through the windows and functional inspection basin.
        for x in range(-23,25):
            for z in range(-21,23):
                self.terrain[x,z]=min(FLOOR-1,self.terrain[x,z])
        for x in range(6,13):
            for z in range(9,17):self.terrain[x,z]=FLOOR-5
        b,_=design()
        for (x,y,z),m in b.items():put(x,y+FLOOR,z,m)

        # West crown: elevated feeder disappears into a real high bank, then
        # ruptured ends step down to the archive aqueduct. It is not walkable.
        for lo,hi,z,h in [(-92,-89,-39,74),(-88,-86,-39,75),(-85,-81,-39,76),
                          (-80,-75,-39,77),(-74,-71,-39,77),(-70,-67,-38,78),
                          (-66,-63,-38,78),(-62,-62,-36,80),(-59,-58,-32,81),
                          (-58,-56,-28,81),(-54,-52,-22,81),(-51,-49,-21,81),
                          (-47,-45,-20,82),(-42,-40,-15,82),(-37,-34,-15,80),
                          (-30,-27,-13,81),(-24,-21,-12,82)]:
            for x in range(lo,hi+1):
                if (x,z) in self.roads: continue
                nat=self.terrain[x,z]
                self.terrain[x,z]=min(nat,h-2)
                mass(x,x,min(nat,h-2),h,z,z,'tuff_bricks')
                if (x,z) in [(-91,-39),(-78,-39),(-63,-38),(-49,-21),(-27,-13)]:
                    put(x,h+1,z,'oxidized_copper')
        # High Aqueduct fragment framed by rubble; intake lip is set behind the path.
        self.landmark((-78,78,-38),'oxidized_copper',width=5,rise=3,facing='negative_z')
        # Freight fan guardwalls leave wheel corridors empty; remnants of unloading bays.
        for x,z,h,w in [(80,-23,78,7),(68,-23,77,4),(64,-19,79,3),
                        (63,-6,80,6),(52,-6,80,4),(48,5,80,5),(38,4,80,3)]:
            for i in range(w):
                if (x-i,z) not in self.roads:
                    mass(x-i,x-i,min(h-4,self.terrain[x-i,z]),h-(i==w-1),z,z,'tuff_bricks')
        self.landmark((74,80,-21),'weathered_cut_copper',width=5,rise=3,facing='negative_x')
        # Constructed flood gauge is seen from the south outer socket; the
        # lower creek basin touches no mandatory travel. The close cistern has a
        # separate shoulder, from which the blue inspection bed is visible.
        self.landmark((20,78,75),'cut_copper',width=4,rise=5,facing='negative_z')
        for x,z,h in [(24,79,74),(25,78,73),(25,77,73),(23,76,74),(22,76,75),
                      (21,76,76),(21,73,75),(19,72,74),(17,72,74),(15,71,73)]:
            if (x,z) not in self.roads:
                mass(x,x,min(self.terrain[x,z],h-3),h,z,z,'tuff_bricks')
        # Trail at the close cistern does not breach the south wall.
        # Two terraced retaining clumps intentionally pull the neighboring height
        # field into the form rather than leaving the alluvial roads isolated.
        for x,z,h,w in [(-36,-22,84,6),(-32,-19,82,5),(-25,-17,82,5),(-29,10,82,6),
                        (-24,11,81,4),(25,15,80,5),(28,13,79,5),(27,-14,80,5)]:
            for i in range(w):
                p=(x+i,z)
                if p in self.roads:continue
                mass(x+i,x+i,min(self.terrain[p],h-2),h-(i>2),z,z,'tuff' if i%2 else 'tuff_bricks')

    def landmark(self, mark, material, width, rise, facing):
        x,y,z=mark
        cap=lambda i:(x-i,z) if facing=='negative_x' else (x,z-i if facing=='negative_z' else z+i)
        for i in range(width):
            a,b=cap(i)
            base=min(self.terrain[a,b],y-rise)
            high=y if i in (0,width-2) else y-1-(i==width-1)
            self.terrain[a,b]=min(base,self.terrain[a,b])
            for h in range(base,high+1): self.solid[a,h,b]='tuff_bricks'
        self.solid[x,y,z]=material

    def get(self,x,y,z):
        if not (BOUNDS[0]<=x<=BOUNDS[1] and BOUNDS[2]<=z<=BOUNDS[3]):return 'void'
        if (x,y,z) in self.solid:return self.solid[x,y,z]
        h=self.terrain[x,z]
        if y>h:
            if y<=WATER and x>=18 and z>=24:return 'water'
            return 'air'
        if y==h:
            if h>=90:return 'andesite'
            if h<=WATER+1 and z>=24:return 'gravel'
            return 'coarse_dirt' if x<0 or z<=19 else 'andesite'
        return 'stone' if y>=h-5 else 'deepslate'

    def export(self,put,origin):
        """Write from underfloor y=FLOOR−20 through local skyline; no realm config.

        origin is the world offset for local (0,FLOOR,0). Large writes are
        intentional: caller must reserve the complete translated bounds. Handoffs
        end at the domain edge; they do not authorize future cross-realm travel.
        """
        ox,oy,oz=origin
        for (x,z),h in self.terrain.items():
            for y in range(FLOOR-20,max(h,WATER)+1):
                put(x+ox,y+oy-FLOOR,z+oz,self.get(x,y,z))
        for (x,y,z),m in sorted(self.solid.items()):
            if y>max(self.terrain[x,z],WATER):
                put(x+ox,y+oy-FLOOR,z+oz,m)
        return self.metadata(origin)

    def metadata(self,origin=(0,FLOOR,0)):
        ox,oy,oz=origin
        def trans(x,y,z):return [x+ox,y+oy-FLOOR,z+oz]
        return dict(name=NAME,status='dormant',sage=trans(SAGE[0],SAGE[1]+FLOOR,SAGE[2]),
                    local_bounds=list(BOUNDS),
                    sockets={n:dict(feet=trans(x,y+1,z),normal=list(NORMAL[n]),look_at=trans(*MOUTHS[n]['mark']))
                             for n,[(x,z,y),*_more] in self.route.items()})

    def sight(self,eye,target):
        pts=[]
        for i in range(1,600):
            t=i/600
            p=tuple(math.floor(a+(b-a)*t) for a,b in zip(eye,target))
            if not pts or p!=pts[-1]:
                pts.append(p)
                v=self.get(*p)
                if v not in ('air','water'):return p,v
        return None,None

    def verify(self):
        def safe(x,y,z):
            return self.get(x,y-1,z) not in ('air','water','void') and all(self.get(x,y+i,z)=='air' for i in (0,1))
        sage=(SAGE[0],SAGE[1]+FLOOR,SAGE[2])
        visited={sage};queue=deque([sage]);assert safe(*sage)
        while queue:
            x,y,z=queue.popleft()
            for dx,dz in ((1,0),(0,1),(-1,0),(0,-1)):
                for dy in (0,1,-1):
                    q=(x+dx,y+dy,z+dz)
                    if q not in visited and safe(*q) and (dy!=1 or self.get(x,y+2,z)=='air') and (dy!=-1 or self.get(q[0],y+1,q[2])=='air'):
                        visited.add(q);queue.append(q)
        sights={}
        for k,steps in self.route.items():
            assert all(abs(h1-h0)<=1 for (_,_,h0),(_,_,h1) in zip(steps,steps[1:])),k
            for (x,z,y) in steps:
                assert safe(x,y+1,z),(k,x,y,z,self.get(x,y,z),self.get(x,y+1,z))
                assert (x,y+1,z) in visited,(k,x,y,z)
            x,z,y=steps[0]
            for a in (-1,0,1):
                assert safe(x+(a if k=='south' else 0),y+1,z+(a if k!='south' else 0)),k
            mark=MOUTHS[k]['mark']
            eye=(x+.5,y+2.62,z+.5);end=tuple(v+.5 for v in mark)
            p,m=self.sight(eye,end)
            assert p==mark and m==MOUTHS[k]['material'],(k,p,m,mark)
            sights[k]=[list(p),m]
        for x,z,y in self.reveal:
            assert safe(x,y+1,z) and (x,y+1,z) in visited,('cistern',x,y,z)
        face=(8,FLOOR-3,13)
        p,m=self.sight((10.5,FLOOR+2.62,18.5),tuple(v+.5 for v in face))
        assert m=='blue_stained_glass',('blocked cistern reveal',p,m)
        return dict(route_cells=sum(map(len,self.route.values())),reveal_cells=len(self.reveal),
                    connected_safe_states=len(visited),recognizable_sightlines=sights,
                    visible_cistern=list(p))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report',type=Path)
    args=parser.parse_args()
    s=District()
    report=s.metadata()|s.verify()
    raw=json.dumps(report,indent=2)
    if args.report:
        args.report.parent.mkdir(parents=True,exist_ok=True)
        args.report.write_text(raw+'\n')
    print(raw)
