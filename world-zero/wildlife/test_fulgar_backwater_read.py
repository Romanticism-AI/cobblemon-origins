import unittest

from fulgar_backwater_read import CTL,EXIT,HIGH,LOW,NS,STAGE,TRIGGER,build


class TrainingScope(unittest.TestCase):
    def setUp(self):
        self.f=build(dict(readings=[dict(stance=n,target=p,material=m,floor='tuff') for n,p,m in (LOW,HIGH)],
                          exit=EXIT,exitFloor='basalt'))
    def fn(self,k):
        return self.f[f'data/{NS}/function/{k}.mcfunction']

    def test_no_economy_or_progression_namespace(self):
        for cmd in self.f.values():
            for bad in ('setblock ','fill ','give ','summon ','item replace','experience add','damage ','tp ',
                        'weather ','forceload ','scoreboard players set @s owrh_rank',
                        'scoreboard players set @s owzp_lv','scoreboard players set #armed owca_gate'):
                self.assertNotIn(bad,cmd)
        self.assertIn(f'function {NS}:operator/disarm',self.fn('load'))
        self.assertIn(f'scoreboard players set #armed {CTL} 0',self.fn('operator/disarm'))
        self.assertIn('owxw_r2=4,owzp_lv=4..6',self.fn('operator/arm'))
        self.assertIn('unless score #seats owbw_ctl matches 1',self.fn('tick'))
        self.assertIn('unless score #session owbw_ctl matches 1',self.fn('tick'))

    def test_signed_read_then_upper_read_then_east_retreat(self):
        for i in range(3):
            r=self.fn(f'read/{i}')
            self.assertIn(f'unless score @s {STAGE} matches {i}',r)
            self.assertIn(f'unless score @s {TRIGGER} matches 1',r)
            self.assertIn('unless dimension minecraft:overworld',r)
            if i<2:
                self.assertIn('anchored eyes positioned ^ ^ ^ anchored feet',r)
                self.assertIn(f'unless score #hit {CTL} matches 1',r)
                q=self.fn(f'ray/{i}')
                self.assertIn(f'if predicate {NS}:target_{i}',q)
                self.assertIn('unless block ~ ~ ~ minecraft:air',q)
                self.assertIn(f'score #steps {CTL} matches 85..',q)
            else:
                self.assertIn(f'function {NS}:operator/disarm',r)
                self.assertIn('x=1944.5,y=77,z=892.5',r)


if __name__=='__main__':unittest.main()
