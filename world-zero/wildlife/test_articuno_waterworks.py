import json
import unittest

from articuno_waterworks import NS, SITES, build


def sample():
    observations=[dict(site=n,stand=s,target=t,material=m,floor='stone',note=u) for n,_,s,t,m,u in SITES]
    return build(dict(observations=observations))


class Waterworks(unittest.TestCase):
    def test_private_state(self):
        f=sample()
        def fn(k):return f[f'data/{NS}/function/{k}.mcfunction']
        for k in ('load','tick'):
            self.assertEqual(json.loads(f[f'data/minecraft/tags/function/{k}.json'])['values'],[f'{NS}:{k}'])
        self.assertIn(f'function {NS}:operator/disarm',fn('load'))
        self.assertIn('scoreboard players set #armed owaw_ctl 0',fn('operator/disarm'))
        self.assertIn('unless score #count owaw_ctl matches 1',fn('tick'))
        self.assertIn('unless score #session owaw_ctl matches 1',fn('tick'))
        self.assertIn('owze_id = #profile owaw_ctl',fn('tick'))
        self.assertIn('entry_safe=..0',fn('operator/arm'))
        self.assertNotIn('run scoreboard players set #armed owca_gate',fn('tick'))
        self.assertNotIn('scoreboard players set #armed owca_gate', '\n'.join(f.values()))
        self.assertIn('scoreboard players reset @s owaw_read',fn('player'))
        self.assertIn('scoreboard players reset @a[scores={owaw_read=1..}]',fn('tick'))

    def test_only_exact_sequenced_evidence_updates(self):
        f=sample()
        for i,(_,_,_,target,material,_) in enumerate(SITES):
            pre=f[f'data/{NS}/function/inspect/{i}.mcfunction']
            ray=f[f'data/{NS}/function/cast/{i}.mcfunction']
            self.assertIn(f'unless score @s owaw_stage matches {i}',pre)
            self.assertIn('anchored eyes positioned ^ ^ ^ anchored feet',pre)
            self.assertIn('unless score #hit owaw_ctl matches 1',pre)
            self.assertIn('scoreboard players set #hit owaw_ctl 0',pre)
            self.assertIn('if predicate '+NS+f':target_{i}',ray)
            self.assertIn('unless block ~ ~ ~ minecraft:air run return 0',ray)
            self.assertIn('score #ray owaw_ctl matches 130..',ray)
            self.assertIn('minecraft:'+material,ray)
            self.assertNotIn('scoreboard players set #hit',ray)
            pred=json.loads(f[f'data/{NS}/predicate/target_{i}.json'])
            for ax,n in zip('xyz',target):
                self.assertEqual(pred['predicate']['position'][ax],dict(min=n,max=n+1))
        raw='\n'.join(f.values())
        for no in ('summon ','xp add','experience add','give @','teleport ','forceload ','setblock ','damage '):
            self.assertNotIn(no,raw)


if __name__=='__main__':unittest.main()
