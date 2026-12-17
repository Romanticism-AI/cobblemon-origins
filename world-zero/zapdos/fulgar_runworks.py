"""Fulgar Runworks, Zapdos level 6: an insulated works under the bluff."""
ENTRY=(108,84,550)
# Labels, u(right), v(vertical), d(west), correct ground pathway.
BANKS=(
    ('intake','ridge',(('ridge',-6,0,12),('fen',6,0,12))),
    ('load','stone',(('copper',-9,1,23),('stone',9,1,23))),
    ('return','earth',(('bypass',-7,-1,34),('earth',7,-1,34))),
)
VERIFY=(0,-1,40)
HINTS=('La rama del humedal está húmeda; escoge la cresta.',
       'En mantenimiento, separa la carga del cobre y usa el aislamiento de piedra.',
       'Sin carga, conecta el retorno a tierra, no a la derivación.')

def point(u,v,d):
    return ENTRY[0]-d,ENTRY[1]+v,ENTRY[2]+u

def architecture(put,top):
    def block(u,v,d,m):put(*point(u,v,d),m)
    def room(a,b,c,d,v,h):
        for u in range(a,b+1):
            for z in range(c,d+1):
                block(u,v-1,z,'tuff_bricks' if (u+z)%7 else 'polished_basalt')
                for y in range(v,v+h):block(u,y,z,'air')
                block(u,v+h,z,'tuff')
    room(-2,2,1,6,0,4)
    room(-8,8,7,16,0,6)
    room(-2,2,17,17,1,4)
    room(-11,11,18,27,1,6)
    room(-2,2,28,28,0,4)
    room(-2,2,29,29,-1,4)
    room(-10,10,30,38,-1,6)
    room(-4,4,39,44,-1,5)
    # Material routing is visible without collision changes. Main lane is
    # pale ceramic (calcite), buried conductors cross under it.
    for d in range(7,45):
        v=0 if d<=16 or d==28 else 1 if d<=27 else -1
        for u in (-1,0,1):block(u,v-1,d,'calcite')
    for phase,correct,options in BANKS:
        for name,u,v,d in options:
            cell='waxed_copper_block' if name in ('ridge','copper','bypass') else 'oxidized_copper'
            side=-1 if u<0 else 1
            for a in range(3,abs(u)+1):block(a*side,v-1,d,cell)
            for y in range(v,v+4):block(u+side,y,d+1,'polished_basalt')
            block(u+side,v+3,d,'lightning_rod')
            block(u+side,v+3,d+2,'lantern')
            if name in ('stone','earth'):
                for z in (d-1,d,d+1):block(u,v-1,z,'calcite')
    for d in (10,11,12):
        block(7,0,d,'mud')
    # Work benches set back from the tread, warm glow never covers the walkway.
    for u,v,d in [(-5,0,8),(10,1,20),(-9,-1,37)]:
        block(u,v,d,'tuff_bricks')
        block(u,v+1,d,'waxed_copper_block')
    return {'banks':{k:point(u,v,d) for _,_,bank in BANKS for k,u,v,d in bank},
            'verify':point(*VERIFY)}

class CurrentPath:
    def __init__(self):
        self.stage=0;self.complete=False
    def choose(self,name):
        if self.stage>=len(BANKS):return False
        if name!=BANKS[self.stage][1]:return False
        self.stage+=1
        return True
    def verify(self):
        self.complete=self.stage==len(BANKS)
        return self.complete
    def exit(self):
        return 'walk-out'
