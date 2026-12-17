"""Whiteout Roost: authored relative voxel geometry for Articuno level 10."""
ROOST='Whiteout Roost'
ENTRY=(95,122,744)
FACE='west'
GUARDIAN={'name':'Rimeclaw','species':'Sneasel','family':'F022','status':'candidate_not_spawned'}
ACTORS={'holder':(-12,1,25),'carrier':(12,1,25),'guardian':(0,1,34),'egg':(0,3,43)}
RETURN=(0,0,0)
# A different lee pocket for each exposed side of the route.
POCKETS=((-9,1,30),(9,1,33),(-7,1,37))

def worldpoint(entry,face,local):
    x,y,z=entry;u,v,d=local
    a,b={'south':(u,d),'north':(-u,-d),'east':(d,-u),'west':(-d,u)}[face]
    return x+a,y+v,z+b

def architecture(put,top,entry=ENTRY,face=FACE):
    def block(u,v,d,m):
        put(*worldpoint(entry,face,(u,v,d)),m)
    def volume(x0,x1,z0,z1,y,h,roof=True):
        for u in range(x0,x1+1):
            for d in range(z0,z1+1):
                block(u,y-1,d,'tuff' if (u+d)%5 else 'packed_ice')
                for v in range(y,y+h): block(u,v,d,'air')
                if roof:block(u,y+h,d,'deepslate')
    volume(-2,2,1,7,0,4)
    volume(-2,2,8,8,1,4)
    volume(-8,8,9,19,1,5)
    volume(-16,16,20,39,1,7,False)
    volume(-5,5,40,40,2,4)
    volume(-5,5,41,45,3,6)
    # The lookout is a narrow sheltered perimeter, not an arena bypass gate.
    for d in range(20,39):
        if d in (24,25,29,30):continue
        for v in (1,2):
            block(14,v,d,'polished_deepslate')
    for a,_,d in POCKETS:
        side=1 if a<0 else -1
        for x in range(a-1,a+2):
            for v in (1,2,3):block(x,v,d+2,'deepslate')
        for v in (1,2):
            block(a+2*side,v,d+1,'deepslate')
        block(a,0,d,'polished_andesite')
    for n,(u,v,d) in ACTORS.items():
        block(u,v-1,d,'oxidized_copper' if n=='egg' else 'polished_andesite')
    return {'anchors':{n:worldpoint(entry,face,p) for n,p in ACTORS.items()},
            'pockets':[worldpoint(entry,face,p) for p in POCKETS]}

class Trial:
    """Reference model: active seat, phase and personal confirmation, no faction award."""
    def __init__(self):
        self.holder=self.carrier=None
        self.stage=0
        self.cleared=set()
    def join(self,player,role):
        if role not in ('holder','carrier') or player in (self.holder,self.carrier) or getattr(self,role):
            return False
        setattr(self,role,player)
        return True
    def leave(self,player):
        if player in (self.holder,self.carrier):
            if self.holder==player:self.holder=None
            if self.carrier==player:self.carrier=None
            self.stage=0
        return 'walk-out'
    def act(self,player,action,holder_at_support):
        if (not self.holder or not self.carrier or player!=self.carrier or not holder_at_support
                or self.stage!=action):return False
        if action<4:
            self.stage+=1
        else:
            self.cleared.update((self.holder,self.carrier))
            self.holder=self.carrier=None
            self.stage=0
        return True
