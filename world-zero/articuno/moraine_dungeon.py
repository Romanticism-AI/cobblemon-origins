"""Moraine Intake: hand-authored level-3 interior and portable encounter core."""
from dataclasses import dataclass

ENTRY = (145, 73, 385)
INTRO = (145, 73, 393)
TEST = (135, 70, 405)
BOSS = (147, 68, 421)
RETURN = (152, 68, 425)
BOUNDS = (123, 167, 58, 77, 386, 430)

def architecture(put, top):
    """Overlay on MMO's contiguous sector. Air values intentionally excavate."""
    def room(x0,x1,z0,z1,y,h):
        for z in range(z0,z1+1):
            for x in range(x0,x1+1):
                put(x,y,z,'andesite' if (x+z)%5 else 'stone_bricks')
                for dy in range(1,h+1):
                    put(x,y+dy,z,'air')
                put(x,y+h+1,z,'stone')
    room(143,147,386,391,72,4)
    room(140,151,392,399,72,4)
    for i in range(3):
        room(141-i*2,143-i*2,400+i,400+i,71-i,4)
    room(128,139,403,410,69,5)
    room(133,139,411,411,68,4)
    room(134,145,412,412,67,4)
    room(139,152,413,428,67,6)
    room(138,153,415,425,67,6)
    # Unsealed lane back to entrance remains available on every phase.
    # Marker accents sit on optional margins, not in clear travel lanes.
    for x,z,y in [(140,394,73),(151,397,73),(128,405,70),
                  (139,407,70),(139,417,68),(152,418,68),(153,425,68)]:
        put(x,y,z,'copper_block')
    for x0, x1 in ((143,145),(149,151)):
        for x in range(x0,x1+1):
            for z in range(419,424):
                put(x,68,z,'andesite')
    for x in (144,149):
        for z in (416,424):
            put(x,67,z,'packed_ice')

@dataclass
class Run:
    phase: str = 'intro'
    boss_hp: int = 3
    pulse_tick: int = 0
    cooldown: int = 0
    rewarded: bool = False

    def interact(self, point, tick):
        if point == 'exit':
            return 'walk-out'
        if point == 'drain' and self.phase == 'intro':
            self.phase = 'test'
            return 'watch-the-waterline'
        if point == 'gauge' and self.phase == 'test':
            self.phase = 'boss'
            self.pulse_tick = tick
            return 'frostline-awake'
        if point == 'return' and self.phase == 'complete':
            return 'return-to-mouth'
        return 'no-change'

    def tell(self,tick):
        if self.phase != 'boss' or tick < self.pulse_tick:
            return 'idle'
        elapsed = (tick-self.pulse_tick)%100
        return 'charge' if elapsed<30 else 'surge' if elapsed<45 else 'exposed'

    def strike(self,tick,safe_ledge):
        if (not safe_ledge or self.tell(tick)!='exposed'
                or tick<self.cooldown):
            return False
        self.cooldown = self.pulse_tick + (1+(tick-self.pulse_tick)//100)*100
        self.boss_hp -= 1
        if not self.boss_hp:
            self.phase = 'complete'
            self.rewarded = True
        return True
