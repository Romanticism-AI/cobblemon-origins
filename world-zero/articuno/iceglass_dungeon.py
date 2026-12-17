"""Iceglass Relay, Articuno milestone 6. Local south-facing-depth coordinates."""
from dataclasses import dataclass, field

# Three spatially distinct circuits: train balance, then transfer it under load.
# Four numbered wheels: left=1, right=2, feed=4, bypass=8.
PATTERNS=(1,5,10)
WHEELS=((0,2,13),(-9,0,25),(9,0,25),(0,-1,33))
SUBMIT=(0,-1,36)
EXIT=(0,0,0)
ENTRY=(214,79,553)
RETURN=(3,-1,36)

def architecture(put,top,entry=ENTRY,face='south'):
    """Entry is feet position. Preserve depth zero owned by exterior."""
    x,y,z=entry
    transforms={'south':lambda u,d:(x+u,z+d),'north':lambda u,d:(x-u,z-d),
        'east':lambda u,d:(x+d,z-u),'west':lambda u,d:(x-d,z+u)}
    orient=transforms[face]
    def block(u,v,d,m):
        a,b=orient(u,d);put(a,y+v,b,m)
    def room(a,b,c,d,v,h):
        for u in range(a,b+1):
            for i in range(c,d+1):
                block(u,v-1,i,'stone_bricks' if (u+i)%4 else 'polished_deepslate')
                for j in range(v,v+h):block(u,j,i,'air')
                block(u,v+h,i,'deepslate')
    room(-2,2,1,6,0,4)
    room(-2,2,7,7,1,4)
    room(-5,5,8,16,2,4)
    room(-2,2,17,17,1,4)
    room(-2,2,18,19,0,4)
    room(-10,10,20,28,0,6)
    room(-2,2,29,29,-1,4)
    room(-7,7,30,39,-1,6)
    # Glass-lined pressure channels and brass bearings, placed outside treads.
    for u in (-6,6):
        for d in range(20,29):block(u,-1,d,'light_blue_stained_glass')
    for u,v,d in WHEELS:
        block(u,v-1,d,'cut_copper')
    block(0,-2,36,'oxidized_copper')
    def position(u,v,d):
        a,b=orient(u,d)
        return [a,y+v,b]
    return {key:[position(u,v,d) for u,v,d in coords] for key,coords in
        [('wheels',WHEELS),('submit',(SUBMIT,)),('return',(RETURN,))]}

@dataclass
class RelayState:
    stage: int=0
    mask: int=0
    paid: bool=False
    def wheel(self,index):
        if self.stage>=len(PATTERNS) or not 0<=index<4:return False
        self.mask ^= 1<<index
        return True
    def submit(self):
        if self.stage>=len(PATTERNS):return 'complete'
        if self.mask!=PATTERNS[self.stage]:return 'unbalanced'
        self.stage+=1
        self.mask=0
        if self.stage==len(PATTERNS):
            if self.paid:return 'complete'
            self.paid=True
            return 'first-clear'
        return 'balanced'
    def exit(self):
        return 'walk-out'
