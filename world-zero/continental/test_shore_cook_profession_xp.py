from pathlib import Path
from tempfile import NamedTemporaryFile
from unittest.mock import patch
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo
import os
import re
import unittest

import shore_cook_practice as practice
import shore_pith_trial as shore
import shore_cook_profession_xp as c


def fixture():
    """Existing authored order emitter, deliberately not a geometrically qualified input."""
    x,y,z=shore.REALMS['articuno'][4]
    shore_raw=shore.emit(dict(wet={
      'tuff_cells_to_replace_in_a_separate_approved_hydrology_pass':sorted(shore.BOWL),
      'stone_floor_keep':[], 'same_height_tuff_rim_keep':[]},
      court={'anchor':[x,y,z],'pad':[[x+dx,y,z+dz] for dx in (-1,0,1) for dz in (-1,0,1)]}))
    with patch.object(practice,'BASELINE',c.digest(shore_raw)):
        base=practice.replace(shore_raw)
    return base,c.read(base)


def interpret(local, *, paid=2, stock=2, capacity=True, armed=True, rank=0, old_xp=0,
              marker=0, living=True, eligible=True, request=True):
    # Executes the candidate's own after-payment commands with explicit
    # authored outcome facts. Native recipe/click/score dispatch is separate.
    order=local[c.P+'cook/order.mcfunction'].decode().splitlines()
    award=local[c.P+c.PREFIX+'award.mcfunction'].decode().splitlines()
    derive=local[c.P+c.PREFIX+'derive.mcfunction'].decode().splitlines()
    scores={c.XP:old_xp,c.FIRST:marker,'owxsh_pract':rank,'owxsh_paid':paid,'owxsh_slot':7 if capacity else 0,
            'owxsh_ok':int(capacity),'owxsh_order':int(request),('#armed',c.cpx.G):int(armed),
            ('#armed','owca_gate'):1,('#armed','owpa_gate'):1}
    def in_range(v,x):
        if '..' not in x:return v==int(x)
        lo,hi=x.split('..')
        return (not lo or v>=int(lo)) and (not hi or v<=int(hi))
    def execute(block):
        for line in block:
            if not living and 'Health:0.0f' in line:return
            if not eligible and ':cook/eligible' in line:return
            if m:=re.fullmatch(r'execute unless score (\S+) (\S+) matches (\S+) run return 0',line):
                who,k,r=m.groups()
                if not in_range(scores.get(k if who=='@s' else (who,k),-1),r):return
            if m:=re.fullmatch(r'execute if score @s (\S+) matches (\S+) run (scoreboard .+)',line):
                k,r,cmd=m.groups()
                if not in_range(scores.get(k,-1),r):continue
                line=cmd
            if m:=re.fullmatch(r'scoreboard players (set|add) @s (\S+) (-?\d+)',line):
                op,k,v=m.groups()
                scores[k]=(scores.get(k,0) if op=='add' else 0)+int(v)
            if m:=re.fullmatch(r'scoreboard players operation @s (\S+) (\+=|=) @s (\S+)',line):
                k,op,v=m.groups()
                scores[k]=(scores.get(k,0) if op=='+=' else 0)+scores[v]
            if line==f'scoreboard players reset @s {c.REQ}':
                scores.pop(c.REQ,None)
            if line==c.call('derive'):
                execute(derive)
    for line in order:
        if not eligible and ':cook/eligible' in line:break
        if not request and 'owxsh_order matches 1' in line:break
        if stock<2 and 'owxsh_count matches 2..' in line:break
        if not capacity and 'owxsh_slot matches 1..36' in line:break
        if paid!=2 and 'owxsh_paid matches 2' in line:break
        if 'owxsh_pract matches 0..2' in line:
            execute([line])
        if line==f'scoreboard players set @s {c.REQ} 61':
            execute([line])
        if line==c.call('award'):
            execute(award)
            execute(award)  # artificial second call, no fresh paid capability
    return scores[c.XP],scores.get(c.LV,1),scores[c.FIRST],scores['owxsh_pract']


class CookXp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw=os.environ.get('ORIGINS_WORKSHOP_CRAFT_XP')
        if raw:
            cls.companion=Path(raw).read_bytes()
            if c.digest(cls.companion)!=c.COMPANION:raise ValueError('wrong exact Workshop Craft XP fixture')
        else:
            cls.companion=None
        cls.raw,cls.files=fixture()
        cls.ext=c._extend(cls.files,c.read(cls.companion) if cls.companion else {},'parser-fixture-not-qualified')

    def test_pure_fixture_cannot_be_externally_qualified(self):
        with self.assertRaisesRegex(ValueError,'exact reviewed'):
            c.build(self.raw,b'')
        self.assertEqual(set(k for k,v in self.files.items() if v!=self.ext[k]),
                         {c.P+'cook/order.mcfunction',c.P+'load.mcfunction'})

    def test_exact_first_repeats_curve_cap_and_replay(self):
        self.assertEqual(interpret(self.ext),(16,2,1,1))
        self.assertEqual(interpret(self.ext,rank=3,old_xp=16,marker=1),(24,2,1,3))
        self.assertEqual(interpret(self.ext,rank=3,old_xp=32,marker=1),(40,3,1,3))
        self.assertEqual(interpret(self.ext,rank=3,old_xp=575,marker=1),(576,10,1,3))

    def test_no_failure_or_scope_can_increment_xp(self):
        for flags in ({'stock':0},{'stock':1},{'capacity':False},{'paid':1},{'paid':0},
                      {'eligible':False},{'request':False},{'armed':False},{'living':False}):
            with self.subTest(flags=flags):
                self.assertEqual(interpret(self.ext,**flags)[:3],(0,1,0))
        self.assertEqual(interpret(self.ext,marker=2)[:3],(0,1,2))
        self.assertEqual(interpret(self.ext,old_xp=577)[:3],(577,1,0))

    def test_structural_drift_refuses_payment_placement_or_owner_conflict(self):
        order=c.P+'cook/order.mcfunction'
        for key,old,new in ((order,b'owxsh_paid matches 2',b'owxsh_paid matches 1'),
                            (order,b'owxsh_pract matches 0..2',b'owxsh_pract matches 0..1'),
                            (c.P+'cook/place/2.mcfunction',b'custom_model_data=423245',b'custom_model_data=423246')):
            f=dict(self.files);f[key]=f[key].replace(old,new)
            with self.assertRaises(ValueError):
                c._extend(f,{},'invalid')
        with self.assertRaisesRegex(ValueError,'already owns'):
            c._extend(self.files,{'data/fixture/function/load.mcfunction':b'scoreboard objectives add owcpx_cook_xp dummy'},'invalid')

    def test_no_new_payment_recipe_rank_or_catch(self):
        commands='\n'.join(v.decode() for k,v in self.ext.items() if k.startswith(c.P+c.PREFIX))
        self.assertIn('score #armed owcpx_gate matches 1',commands)
        self.assertIn('score @s owxsh_paid matches 2',commands)
        for term in ('clear @s','item replace','give @s','owrfish','experience add','owrp_rank','owxsh_pract 1'):
            self.assertNotIn(term,commands)
        load=self.ext[c.P+'load.mcfunction'].decode()
        self.assertIn('set #armed owxsh_cook 0',load)
        self.assertNotIn('players reset * '+c.XP,load)

    @unittest.skipUnless(os.environ.get('ORIGINS_HISTORICAL_SHORE_COOK'),'exact qualified lineage not supplied')
    def test_exact_native_predecessor_two_identical_builds_only_named_members_change(self):
        raw=Path(os.environ['ORIGINS_HISTORICAL_SHORE_COOK']).read_bytes()
        self.assertIsNotNone(self.companion)
        a=c.bundle(raw,self.companion)
        self.assertEqual(a,c.bundle(raw,self.companion))
        orig=c.read(raw); nxt=c.read(a)
        self.assertEqual({k for k,v in orig.items() if v!=nxt[k]},
                         {c.P+'load.mcfunction',c.P+'cook/order.mcfunction'})
        self.assertEqual(interpret(nxt),(16,2,1,1))
        with self.assertRaises(ValueError):c.build(raw[:-1],self.companion)
        with self.assertRaises(ValueError):c.build(raw,self.companion[:-1])


if __name__=='__main__':
    unittest.main()
