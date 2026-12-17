import os
from pathlib import Path
import unittest
from canonical_tool_issue import build, inputs, REALMS, SLOTS, TAGS


def fake():
    out={}
    for realm,(code,_,_,_,(x,y,z),_) in REALMS.items():
        out[realm]={'anchor':(x,y,z),'code':code,'pad':[(x+i,y-1,z+j,'andesite')
                  for i in (-1,0,1) for j in (-1,0,1)]}
    return out


class StarterIssueTests(unittest.TestCase):
    def test_inert_by_default(self):
        f=build()
        self.assertEqual(f['tick'],'return 0\n')
        self.assertNotIn('owze_dur',f['load'])
        self.assertNotIn('owrh_uses',f['load'])

    def test_existing_item_markers_scope_and_once(self):
        f=build(fake())
        self.assertIn('function origins_canonical_class:eligible/starter_slot_1',f['scope'])
        self.assertIn('dimension minecraft:overworld',f['scope'])
        self.assertIn('DeathTime:0s',f['scope'])
        for realm,model,tagdata,wear in (
            ('articuno',423210,'stillwing:{tool:1b}','owze_dur'),
            ('zapdos',423230,'origins_realm_harvest:{realm:2,tier:1,tool:1b}','owrh_uses2'),
            ('moltres',423232,'origins_realm_harvest:{realm:3,tier:1,tool:1b}','owrh_uses3'),
        ):
            issue=f['issue/'+realm]
            route=f['court/'+realm]
            self.assertIn('owz_realm matches '+str(REALMS[realm][0]),route)
            self.assertIn(f'origins_canonical_arrival:pad/{realm}',route)
            self.assertIn('minecraft:andesite',route)
            self.assertIn(f'set @s {wear} 12',f['init/'+realm])
            slots=[l for l in issue.splitlines() if 'item replace' in l]
            self.assertEqual(len(slots),36)
            for slot,line in zip(SLOTS,slots):
                self.assertIn('owxt_placed matches 0',line)
                self.assertIn(f'unless items entity @s {slot} *',line)
                self.assertIn(f'run item replace entity @s {slot} with ',line)
                self.assertIn(f'custom_model_data={model}',line)
                self.assertIn(tagdata,line)
            self.assertLess(issue.index('tag=!owxt.issued'),issue.index('item replace'))
            self.assertLess(issue.index('owxt_placed matches 1'),issue.index('tag @s add owxt.issued'))
            for tag in TAGS.values():self.assertIn(f'tag=!{tag}',issue)
            self.assertIn(f'tag @s add {TAGS[realm]}',issue)
        self.assertNotRegex('\n'.join(f.values()),r'\b(?:give|loot|summon|owzp_xp|owzc_xp)\b')

    def test_account_local_scan_handles_full_then_retry_and_two_players(self):
        issue=build(fake())['issue/articuno']
        commands=[line for line in issue.splitlines() if 'item replace' in line]
        # Replay the emitted ordered slot mutations with separate owners.
        def scan(inventory,issued):
            if issued:return False
            placed=False
            for line in commands:
                slot=line.split('unless items entity @s ')[1].split()[0]
                if not placed and slot not in inventory:
                    inventory[slot]='issued tool'
                    placed=True
            return placed
        a={key:'stock' for key in SLOTS}; b={'hotbar.0':'stock'}
        self.assertFalse(scan(a,False))
        self.assertEqual(set(a.values()),{'stock'})
        a.pop('inventory.26')
        self.assertTrue(scan(b,False))
        self.assertTrue(scan(a,False))
        self.assertEqual(a['inventory.26'],'issued tool')
        self.assertEqual(b['hotbar.1'],'issued tool')
        b.pop('hotbar.1')
        self.assertFalse(scan(b,True))
        self.assertNotIn('issued tool',b.values())

    @unittest.skipUnless(os.getenv('ORIGINS_CANONICAL_ROOT'),'Need exact canonical evidence')
    def test_court_receipts(self):
        p=Path(os.environ['ORIGINS_CANONICAL_ROOT'])
        site=inputs(p/'landmarks',p/'neutral')[0]
        f=build(site)
        for realm, info in site.items():
            x,y,z=info['anchor']
            p0=next(p for p in info['pad'] if tuple(p[:3])==(x,y-1,z))
            self.assertIn(f'block {x} {y-1} {z} minecraft:{p0[3]}',f['court/'+realm])


if __name__=='__main__':
    unittest.main()
