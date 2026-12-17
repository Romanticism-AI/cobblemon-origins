"""Reedglass Sluice: local Zapdos L3 hand-authored floodworks overlay."""
NAME='Reedglass Sluice'
ENTRY=(215,73,365)
FACE='west'
# u=right from entry, d=inward depth; y is feet relative to entry.
POINTS={'intake':(0,0,8),'inspection':(-7,0,19),
        'relief':(8,2,29),'tailrace':(0,0,37),'outlet':(0,0,43)}
CANDIDATES={'habitat_candidate':'Lotad','family':'F045','owner':'Zapdos','status':'candidate_not_spawned'}

def map_point(entry,face,p):
    x,y,z=entry;u,v,d=p
    a,b={'south':(u,d),'north':(-u,-d),'east':(d,-u),'west':(-d,u)}[face]
    return x+a,y+v,z+b

def architecture(put,top,entry=ENTRY,face=FACE):
    def block(u,v,d,m):put(*map_point(entry,face,(u,v,d)),m)
    def room(x0,x1,z0,z1,v,h,m='mud_bricks'):
        for u in range(x0,x1+1):
            for d in range(z0,z1+1):
                block(u,v-1,d,m)
                for y in range(v,v+h):block(u,y,d,'air')
                block(u,v+h,d,'tuff')
    room(-2,2,1,5,0,4)
    room(-6,6,6,11,0,5)
    room(-10,10,12,33,0,6)
    room(-7,7,34,41,0,5)
    room(-2,2,42,46,0,4)
    room(-1,1,47,47,0,4)
    # Permanent diversion canal. Sides are separate walkable lanes (no swim).
    for d in range(13,34):
        for u in (-3,-2,-1,0,1):
            block(u,-2,d,'mud_bricks')
            block(u,-1,d,'water')
        block(-4,-1,d,'tuff_bricks')
        block(2,-1,d,'tuff_bricks')
    for d in (12,33):
        for u in range(-4,3):block(u,-1,d,'cut_copper')
    # Short western inspection crawl and raised eastern relief shelf.
    for d in range(15,22):
        block(-9,3,d,'deepslate')
        block(-8,3,d,'deepslate')
    for d in range(24,32):
        for u in range(7,11):
            for y in range(0,1+(d>=25)):block(u,y,d,'tuff_bricks')
    for d in (32,):
        for u in range(7,11):block(u,0,d,'tuff_bricks')
    for u,v,d in POINTS.values():block(u,v-1,d,'cut_copper')
    for u,v,d in [(-6,3,8),(6,3,8),(-9,3,19),(10,4,29),(5,3,37)]:
        block(u,v,d,'lantern')
    return {'anchors':{k:map_point(entry,face,p) for k,p in POINTS.items()}}

class Diversion:
    """Reference replay independent of pack and any concurrent players."""
    def __init__(self):
        self.stage=0
    def event(self,name):
        if name=='outlet':return 'walk-out'
        ordered=('intake','inspection','relief','tailrace')
        if self.stage==len(ordered):return 'complete'
        if ordered[self.stage]!=name:return 'no-change'
        self.stage+=1
        return 'complete' if self.stage==len(ordered) else 'advanced'
