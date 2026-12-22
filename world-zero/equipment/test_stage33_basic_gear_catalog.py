import os,unittest
from pathlib import Path
from uuid import UUID
from dataclasses import replace
import json
from stage33_basic_gear_catalog import build,WORLD,CAP,Q_ROLL,native_index
from stage33_basic_craft_index import export
from stage33_basic_gear_stats import quality_roll,index,project
class BasicTest(unittest.TestCase):
    def setUp(self):
        p=Path(os.environ.get('ORIGINS_CANONICAL_CATALOG','/nonexistent'))
        if not p.is_file():self.skipTest('exact catalog not supplied')
        self.inputs=(p.read_bytes(),(WORLD/'profession_chains.json').read_bytes(),(WORLD/'wildlife/renewable_population/seventy_two_slots_candidate.json').read_bytes())
        self.c=build(*self.inputs)
        self.book=index(self.c);self.owner=UUID(int=100);self.key=b'q'*32
    def test_roster_parity_and_quality(self):
        self.assertEqual(self.c['itemCount'],126)
        self.assertEqual(set(self.c['realmTierCounts'].values()),{14})
        self.assertTrue(self.c['allOrdinaryGearNoRareRequired'])
        self.assertEqual(native_index((json.dumps(self.c,indent=2,ensure_ascii=False)+'\n').encode()),(WORLD/'equipment/stage33_basic_native_index.json').read_bytes())
        self.assertEqual(export(*self.inputs),(WORLD/'equipment/stage33_basic_craft_native_index.json').read_bytes())
        for i,d in enumerate(self.c['rows'],1):
            for q in (1,2,3):
                r=quality_roll(self.owner,UUID(int=1000+i),d,q,self.key)
                self.assertTrue(Q_ROLL[q][0]<=r.quality_percent<=Q_ROLL[q][1])
                self.assertEqual(r,quality_roll(self.owner,r.serial,d,q,self.key))
                self.assertEqual(r.quality_percent,quality_roll(UUID(int=99),r.serial,d,q,self.key).quality_percent)
    def test_rings_nonstacking_class_and_level(self):
        a=self.book['origins_equipment:articuno/frostpine_inset_band'];b=self.book['origins_equipment:moltres/ashford_copper_clasp']
        r=quality_roll(self.owner,UUID(int=201),a,2,self.key);s=quality_roll(self.owner,UUID(int=202),b,3,self.key)
        both=project(self.book,self.owner,'Hunter',1,{'ring_1':r,'ring_2':s},self.key)
        self.assertEqual(sum(both.values()),max(sum(project(self.book,self.owner,'Hunter',1,{'ring_1':r},self.key).values()),sum(project(self.book,self.owner,'Hunter',1,{'ring_2':s},self.key).values())))
        with self.assertRaises(ValueError):project(self.book,self.owner,'Hunter',1,{'ring_1':r,'ring_2':r},self.key)
        staff=self.book['origins_equipment:articuno/frostpine_runewood_staff'];t=quality_roll(self.owner,UUID(int=203),staff,2,self.key)
        with self.assertRaises(ValueError):project(self.book,self.owner,'Hunter',1,{'weapon':t},self.key)
        self.assertGreater(project(self.book,self.owner,'Mage',1,{'weapon':t},self.key)['power'],0)
        with self.assertRaises(ValueError):project(self.book,self.owner,'Mage',1,{'weapon':replace(t,quality_percent=99)},self.key)
        late=next(x for x in self.c['rows'] if x['tier']==3 and x['slot']=='head')
        with self.assertRaises(ValueError):project(self.book,self.owner,'Mage',1,{'head':quality_roll(self.owner,UUID(int=204),late,3,self.key)},self.key)
    def test_full_mixed_profile_caps(self):
        bindings={};slots=['head','chest','legs','feet','necklace','ring_1','ring_2','relic','shield','weapon']
        for i,slot in enumerate(slots):
            s='ring' if slot.startswith('ring_') else slot
            choices=[r for r in self.c['rows'] if r['slot']==s and r['tier']==3 and 'Warrior' in r['allowedRoles']]
            d=choices[i%len(choices)];bindings[slot]=quality_roll(self.owner,UUID(int=1000+i),d,3,self.key)
        actual=project(self.book,self.owner,'Warrior',10,bindings,self.key)
        self.assertTrue(all(0<=v<=CAP[k] for k,v in actual.items()))
        self.assertGreater(sum(actual.values()),0)
if __name__=='__main__':unittest.main()
