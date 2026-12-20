"""Run the actual generated precondition against a bounded independent debit audit."""
from itertools import product
import os
from pathlib import Path
import unittest

import moltres_rivet_repair_reserve as m
from test_stormfern_usable_repair_reserve import Commands


class Inventory(Commands):
    def __init__(self, files, wear, copper, fittings, issued, pick=True):
        super().__init__(files,0,(0,0,0),(0,0,0),False,issued)
        self.values['@s',m.WEAR]=wear
        self.stock={m.PICK:int(pick),**{m.COPPER[q]:copper[q-1] for q in (1,2,3)},
                    **{m.FITTING[q]:fittings[q-1] for q in (1,2,3)}}

    def guard(self, cond):
        if cond=='entity @s[tag=owrh.issued3]':return self.issued
        return super().guard(cond)


@unittest.skipUnless(os.getenv('ORIGINS_RIVET_RESERVE_PACKS'), 'exact V7 inputs required')
class Rivet(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base=Path(os.environ['ORIGINS_RIVET_RESERVE_PACKS'])
        cls.raw=tuple((base/name).read_bytes() for name in (
            'ORIGINS-Canonical-Workshops-OFF.zip','ORIGINS-Canonical-Blackglass-Copper-OFF.zip',
            'Shore-Field-Cook-Scoped-XP-OFF.zip'))
        cls.old=m.read(cls.raw[0],m.WORKSHOP)
        cls.outputs=m.build(*cls.raw)
        cls.after=m.read(cls.outputs[0],m.sha(cls.outputs[0]))

    def test_exact_two_copper_trap_and_legitimate_wear_zero_alternative(self):
        old=self.old[m.P+'craft/blackglass_rivet/1.mcfunction'].decode()
        self.assertIn('score @s owrp_count matches 2..',old)
        self.assertEqual(old.count(f'run clear @s {m.COPPER[1]} 1'),2)
        self.assertNotIn(m.GUARD,old)
        # The stock is exactly what original preconditions require (space
        # assumed). It leaves zero Copper, and actual ore denies zero wear.
        for fits,wants in (((0,0,0),False),((0,1,0),True),((0,0,1),True)):
            inv=Inventory(self.after,0,(2,0,0),fits,True)
            self.assertIs(inv.run(m.GUARD.split(':')[1]),wants)
            self.assertEqual(inv.stock[m.COPPER[1]],2)
        self.assertFalse(Inventory(self.after,2,(2,0,0),(0,0,1),True).run(m.GUARD.split(':')[1]))
        self.assertFalse(Inventory(self.after,0,(2,0,0),(1,0,0),False).run(m.GUARD.split(':')[1]))
        self.assertFalse(Inventory(self.after,0,(2,0,0),(1,0,0),True,False).run(m.GUARD.split(':')[1]))

    def test_emitted_guard_preserves_grade_agnostic_reagent_through_exact_debit(self):
        for wear,copper,fits,issued,pick in product((0,1,2,3,10,12,13),product(range(4),repeat=3),
                                              product(range(2),repeat=3),(False,True),(False,True)):
            inv=Inventory(self.after,wear,copper,fits,issued,pick);before=inv.stock.copy()
            permitted=inv.run(m.GUARD.split(':')[1])
            self.assertEqual(before,inv.stock)
            for grade in (1,2,3):
                eligible=[q for q in (1,2,3) for _ in range(copper[q-1]) if q>=grade]
                if len(eligible)<2:continue
                remaining=list(copper)
                for q in eligible[:2]:remaining[q-1]-=1
                fit=issued and pick and 0<=wear<=12 and (fits[0] or wear==0 and (fits[1] or fits[2]))
                self.assertEqual(permitted,bool(sum(remaining) or fit),(wear,copper,fits,issued,grade))

    def test_only_six_paid_inspection_hooks_and_peer_metadata_change(self):
        expected={m.P+'load.mcfunction'}|{m.P+f'{prefix}/blackglass_rivet/{q}.mcfunction'
                         for prefix in ('craft','craft/check') for q in (1,2,3)}
        self.assertEqual(expected,{k for k in self.old if self.old[k]!=self.after[k]})
        for k in expected-{m.P+'load.mcfunction'}:
            rows=self.after[k].decode().splitlines(keepends=True)
            new=[x for x in rows if m.GUARD in x]
            self.assertEqual(len(new),1)
            self.assertEqual(''.join(x for x in rows if x not in new).encode(),self.old[k])
        old=m.read(self.raw[2],m.SHORE)
        new=m.read(self.outputs[1],m.sha(self.outputs[1]))
        self.assertEqual({k for k in old if old[k]!=new[k]},{
                         'origins-shore-cook-paid-delivery.json','origins-shore-cook-profession-xp.json'})
        self.assertEqual(self.outputs,m.build(*self.raw))
        for i in range(3):
            changed=list(self.raw);changed[i]+=b' '
            with self.assertRaises(ValueError):m.build(*changed)


if __name__=='__main__':unittest.main()
