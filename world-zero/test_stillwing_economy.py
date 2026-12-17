"""Compiler contract and two-player policy model; not live Minecraft tests."""
from copy import deepcopy
import unittest

from stillwing_economy import build, NODE, give


class NodePolicy:
    def __init__(self):
        self.owner=None; self.lock=0; self.due=0; self.hits=0
        self.last=0; self.quality=1

    def hit(self, player, tick, inventory):
        if self.due > tick:
            return 'exhausted'
        if self.lock <= tick:
            self.owner=None; self.hits=0; self.quality=1
        if self.owner not in (None,player):
            return 'reserved'
        if self.hits == 2 and not inventory:
            return 'full'
        self.owner=player; self.lock=tick+100
        if self.hits and 8<=tick-self.last<=14: self.quality+=1
        self.hits+=1; self.last=tick
        if self.hits<3:return 'working'
        self.due=tick+600
        self.owner=None; self.hits=0; self.lock=0
        return self.quality


class EconomyTests(unittest.TestCase):
    def setUp(self):
        self.functions=deepcopy(build([(100,73,270),(110,74,278),(115,75,290)]))

    def test_shared_first_hit_and_expiry_multiplayer_policy(self):
        node=NodePolicy()
        self.assertEqual(node.hit('A',1,True),'working')
        self.assertEqual(node.hit('B',9,True),'reserved')
        self.assertEqual(node.hit('A',10,True),'working')
        self.assertEqual(node.hit('A',19,False),'full')
        self.assertEqual(node.hit('A',20,True),3)
        saved=deepcopy(node)
        self.assertEqual(saved.hit('B',619,True),'exhausted')
        self.assertEqual(saved.hit('B',620,True),'working')
        self.assertEqual(saved.hit('A',629,True),'reserved')
        self.assertEqual(saved.hit('A',720,True),'working')

    def test_names_use_native_unicode_and_valid_snbt_escapes(self):
        self.assertIn('Frostpine Timber · Q1',self.functions['harvest'])
        self.assertNotIn(chr(92)+'u00b7',self.functions['harvest'])
        command=give('stick',423211,'timber:1b',"Keeper's · "+chr(92)+' branch')
        self.assertIn("Keeper"+chr(92)+"'s · "+chr(92)*4+" branch",command)

    def test_commands_preserve_invariants(self):
        f=self.functions
        h=f['hit']
        self.assertLess(h.index('Frostpine is reserved'),h.index('remove @s owze_dur 1'))
        self.assertLess(h.index('Make room for timber'),h.index('remove @s owze_dur 1'))
        self.assertIn('owze_delta matches 8..14', h)
        self.assertIn('on attacker',f['node_tick'])
        self.assertIn('owze_lock <= #global owze_now',f['node_tick'])
        self.assertIn(f'add {NODE} owze_due 600',f['harvest'])
        self.assertIn('quality:3',f['fine_kit'])
        self.assertIn('owze_dur 9',f['repair'])
        self.assertIn('owze_dur 12',f['repair'])
        self.assertIn('x=151.5,y=112,z=106.5,distance=..4',f['player_tick'])
        self.assertNotIn('setblock','\n'.join(f.values()))
        self.assertEqual(f,build([(100,73,270),(110,74,278),(115,75,290)]))

if __name__=='__main__':unittest.main()
