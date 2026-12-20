from dataclasses import replace
from hashlib import sha256
import json
import os
from pathlib import Path
from threading import Barrier,Thread
import unittest
from uuid import UUID

from canonical_drop_redemption import Intent, PreparedDrop
from drop_item_registry import Registry
from rehearse_native_drop_persistence import (
    Fixture, Refusal, SimulatedLoss, SyntheticCommit, SEAL,
    _read, _write, compound, exact_item, list_tag, nbtuuid,
    nbtstr, nbtint, inventory_bytes, read_compound, stock, item_key,
)

class Persistence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        paths=[os.environ.get(k) for k in ('ORIGINS_STAGE_II_CATALOG','ORIGINS_CURRENT_RUNTIME_ZIP')]
        if paths==[None,None]:raise unittest.SkipTest('supply exact catalog and runtime fixture')
        if None in paths:raise ValueError('both exact fixtures required')
        cls.registry=Registry(*(Path(p).read_bytes() for p in paths))
        cls.first,cls.second=tuple(x for x in cls.registry.items.values() if x.origin=='canonical')[:2]
        owner,world=UUID(int=5),UUID(int=8)
        claim,entitlement='a'*64,'d'*64
        key=sha256(json.dumps(['origins/native-redemption/v1',world.hex,claim,entitlement],separators=(',',':')).encode()).hexdigest()
        cls.intent=Intent(key,claim,owner,world,entitlement)
        cls.prepared=PreparedDrop(cls.intent,((cls.first.identity,1),(cls.second.identity,1)))

    def fit(self):
        main=tuple(stock(n) for n in range(36) if n not in (7,35))
        return Fixture(self.registry,self.prepared,(*main,exact_item(7,self.first,63),
            stock(100,'minecraft:iron_boots',1),stock(-106,'minecraft:shield',1)))

    def plan(self,f):
        result=f.plan(self.intent.owner,self.intent.world)
        self.assertIsNotNone(result)
        return result

    def test_preserve_whole_saved_profile_and_only_exact_main_targets(self):
        with self.fit() as f:
            old=f._file.read_bytes();previous=_read(old);items=inventory_bytes(previous)
            plan=self.plan(f)
            self.assertEqual([(7,64),(35,1)],[(x.slot,x.count) for x in plan.placements])
            outcome=f.apply(plan)
            self.assertIs(type(outcome),SyntheticCommit)
            self.assertFalse(outcome.authenticated_native_delivery)
            result=f._file.read_bytes();current=_read(result);now=inventory_bytes(current)
            self.assertEqual(outcome.candidate_generation_sha,sha256(result).hexdigest())
            self.assertEqual(set(current),set(previous)|{SEAL})
            self.assertEqual({k:v.exact for k,v in previous.items() if k!='Inventory'},
                             {k:v.exact for k,v in current.items() if k not in ('Inventory',SEAL)})
            self.assertEqual({k:v[0] for k,v in items.items() if k!=7},{k:v[0] for k,v in now.items() if k not in (7,35)})
            self.assertEqual((64,1),(now[7][1]['count'].value,now[35][1]['count'].value))
            self.assertEqual(item_key(read_compound(exact_item(7,self.first))),item_key(now[7][1]))
            self.assertEqual(item_key(read_compound(exact_item(35,self.second))),item_key(now[35][1]))
            replay=f.apply(plan)
            self.assertEqual('already_committed',replay.disposition)
            self.assertEqual(outcome.candidate_generation_sha,replay.candidate_generation_sha)
            self.assertEqual(result,f._file.read_bytes())
            with self.assertRaises(Refusal):f.apply(replace(plan,placements=()))
            with self.assertRaises(Refusal):self.plan(f)
            bad_payload=_write(nbtint('XpLevel',8) if k=='XpLevel' else x.exact for k,x in current.items())
            f._file.write_bytes(bad_payload)
            with self.assertRaises(Refusal):f.apply(plan)
            self.assertEqual(bad_payload,f._file.read_bytes())

    def test_full_main_never_uses_offhand_or_armor_and_never_partially_writes(self):
        # All slots occupied, only the first grant could merge; second has no free main slot.
        inv=tuple(stock(k) for k in range(36) if k!=7)+(exact_item(7,self.first,63),)
        with Fixture(self.registry,self.prepared,inv) as f:
            old=f._file.read_bytes()
            self.assertIsNone(f.plan(self.intent.owner,self.intent.world))
            self.assertEqual(old,f._file.read_bytes())

    def test_stale_slot_and_foreign_scope_cannot_write(self):
        with self.fit() as f:
            plan=self.plan(f)
            old=f._file.read_bytes()
            with self.assertRaises(Refusal):f.plan(UUID(int=99),self.intent.world)
            with self.assertRaises(Refusal):f.apply(replace(plan,owner=UUID(int=99)))
            with self.assertRaises(Refusal):f.apply(replace(plan,world=UUID(int=99)))
            self.assertEqual(old,f._file.read_bytes())
            fields=_read(old);items=inventory_bytes(fields)
            items[7]=(stock(7,'minecraft:stone',42),None)
            replacement=list_tag('Inventory',10,tuple(v[0] for v in items.values()))
            stale=_write(replacement if k=='Inventory' else x.exact for k,x in fields.items())
            f._file.write_bytes(stale)
            with self.assertRaises(Refusal):f.apply(plan)
            self.assertEqual(stale,f._file.read_bytes())
            wrong=_write(nbtuuid('UUID',UUID(int=99)) if k=='UUID' else x.exact for k,x in fields.items())
            f._file.write_bytes(wrong)
            with self.assertRaises(Refusal):self.plan(f)
            self.assertEqual(wrong,f._file.read_bytes())

    def test_callback_loss_before_replace_and_after_fsync(self):
        with self.fit() as f:
            old=f._file.read_bytes();plan=self.plan(f)
            with self.assertRaises(SimulatedLoss):f.apply(plan,fault='pre_replace')
            self.assertEqual(old,f._file.read_bytes())
            self.assertEqual({'synthetic-player.dat','synthetic.lock'},{p.name for p in f._dir.iterdir()})
            with self.assertRaises(SimulatedLoss):f.apply(plan,fault='lost_ack_after_fsync')
            committed=f._file.read_bytes()
            self.assertNotEqual(old,committed)
            self.assertEqual('already_committed',f.apply(plan).disposition)
            self.assertEqual(committed,f._file.read_bytes())

    def test_simultaneous_same_plan_and_wrong_proposal(self):
        with self.fit() as f:
            plan=self.plan(f);barrier=Barrier(3);states=[];fail=[]
            def worker():
                try:
                    barrier.wait()
                    states.append(f.apply(plan).disposition)
                except Exception as e:fail.append(e)
            a,b=Thread(target=worker),Thread(target=worker)
            a.start();b.start();barrier.wait();a.join();b.join()
            self.assertFalse(fail)
            self.assertEqual(['already_committed','committed'],sorted(states))
            self.assertEqual((64,1),tuple(inventory_bytes(_read(f._file.read_bytes()))[s][1]['count'].value for s in (7,35)))
        draft=next(x for x in self.registry.items.values() if x.origin=='proposal_only')
        with self.assertRaises(Refusal):Fixture(self.registry,PreparedDrop(self.intent,((draft.identity,1),)),())

    def test_duplicate_slot_and_truncated_or_foreign_marker_refused(self):
        with self.assertRaises(Refusal):Fixture(self.registry,self.prepared,(stock(0),stock(0)))
        with self.fit() as f:
            plan=self.plan(f)
            altered=f._file.read_bytes()[:-3]
            f._file.write_bytes(altered)
            with self.assertRaises(Refusal):f.apply(plan)
            self.assertEqual(altered,f._file.read_bytes())

if __name__=='__main__':
    unittest.main()
