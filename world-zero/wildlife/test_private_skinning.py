from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from uuid import UUID

from canonical_drop_evidence_gate import End, Start
from canonical_drop_outbox import Conflict, Plan
from canonical_drop_tables import claim_identity
from private_skinning import ConfirmedDefeat, HIDE, SINK, SINK_CMD, SOURCE, _Skinning, open_skinning


class Witness:
    def __init__(self, end, owner, tweak=lambda x: x):
        self.end, self.owner, self.tweak = end, owner, tweak
        self.lookups = 0

    def confirmed(self, query):
        self.lookups += 1
        return self.tweak(ConfirmedDefeat(query, self.end, self.owner, 'a' * 64))


class SkinningTest(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'deterministic.sqlite'
        self.q = self.open()
        self.owner = UUID(int=3)

    def open(self, world='private-world'):
        db = _Skinning(self.path, world)
        self.addCleanup(db.close)
        return db

    def battle(self, n=1, *, staged=True, items=(('origins:existing_right',1),), source=SOURCE):
        owner = self.owner
        binding = self.q.assign(UUID(int=n), 'private-world', 'Articuno', source, base_wild_original=True)
        start = Start(UUID(int=n+1), owner, binding, True)
        end = End(start.battle, owner, binding.specimen, 1, 1, 'VICTORY', True, True, True, True)
        plan = Plan(claim_identity(start.battle,binding.specimen), owner, 'b'*64, items)
        self.q.reserve(start)
        if staged:
            self.q.consume(start,end,source,plan,won_in_current_instance=True)
        return plan.claim, end

    def loot(self):
        return self.q.db.execute('SELECT * FROM claims ORDER BY claim').fetchall()

    def test_disabled_entry_does_not_create_file(self):
        other = self.path.with_name('disallowed.sqlite')
        with self.assertRaises(PermissionError):
            open_skinning(other)
        self.assertFalse(other.exists())

    def test_exact_existing_dormant_sink(self):
        d = json.loads((Path(__file__).resolve().parents[1]/'profession_chains.json').read_text())
        recipe = next(r for r in d['recipes'] if r['id']==SINK)
        self.assertEqual(recipe['inputs'], {'cured_hide':1, 'frostpine_timber':1})
        self.assertEqual((recipe['dormant_source'],recipe['requires']), (True,'skinning'))
        self.assertEqual(d['items'][SINK]['cmd'],SINK_CMD)
        self.assertEqual(d['items']['cured_hide']['external'],HIDE)

    def test_exact_once_after_reopen_and_unchanged_loot(self):
        cid, end = self.battle()
        status = self.loot()
        w = Witness(end, self.owner)
        intent = self.q.prepare(cid,self.owner,w)
        self.assertEqual((intent.owner,intent.claim,intent.units,intent.hide_tag),(self.owner,cid,1,HIDE))
        with self.assertRaises(Conflict):
            self.open().prepare(cid,self.owner,w)
        self.assertEqual(w.lookups,1)
        self.assertEqual(self.loot(),status)
        self.assertIsNotNone(self.q.lease(1))  # existing right remains deliverable

    def test_wrong_owner_world_species_or_unstaged_never_asks_native(self):
        c,e = self.battle()
        w = Witness(e,self.owner)
        c2,_ = self.battle(10,staged=False)
        c3,_ = self.battle(20,source=replace(SOURCE, native_id='cobblemon:seel'))
        for q,cid,owner in [(self.q,c,UUID(int=7)),(self.open('other'),c,self.owner),
                            (self.q,c2,self.owner),(self.q,c3,self.owner)]:
            with self.assertRaises(PermissionError):
                q.prepare(cid,owner,w)
        self.assertEqual(w.lookups,0)

    def test_failed_native_witness_keeps_empty_loot_and_eligibility(self):
        c,e = self.battle(items=())
        before = self.loot()
        invalid = [lambda p: None, lambda p: replace(p, authenticated_owner=UUID(int=8)),
                   lambda p: replace(p, commit_digest='x'*64),lambda p: replace(p,query=replace(p.query,loot_digest='d'*64))]
        for bad in invalid:
            with self.assertRaises(PermissionError):
                self.q.prepare(c,self.owner,Witness(e,self.owner,bad))
        for field,value in [('result','CAPTURE'),('exact_faint',False),('wild_unowned_original',False),
                            ('faced',False),('winner_count',2),('pvw',False),('original_specimen',UUID(int=8))]:
            with self.assertRaises(ValueError):
                self.q.prepare(c,self.owner,Witness(replace(e,**{field:value}),self.owner))
        self.assertEqual(self.q.db.execute('SELECT count(*) FROM skinning_cure_intents').fetchone(),(0,))
        self.q.prepare(c,self.owner,Witness(e,self.owner))
        self.assertEqual(self.loot(),before)
        self.assertIsNone(self.q.lease(0))

    def test_native_commit_cannot_back_second_managed_claim(self):
        c,e = self.battle()
        other,detail = self.battle(10)
        self.q.prepare(c,self.owner,Witness(e,self.owner))
        with self.assertRaises(Conflict):
            self.q.prepare(other,self.owner,Witness(detail,self.owner))
        self.assertEqual(self.q.db.execute('SELECT count(*) FROM skinning_cure_intents').fetchone(),(1,))

    def test_concurrent_native_confirmations_produce_only_one_intent(self):
        c,e = self.battle()
        barrier = Barrier(2)
        def worker():
            q = _Skinning(self.path,'private-world')
            try:
                return q.prepare(c,self.owner,Witness(e,self.owner,lambda p: (barrier.wait(timeout=3),p)[1]))
            except Conflict:
                return None
            finally:
                q.close()
        with ThreadPoolExecutor(max_workers=2) as t:
            result = list(t.map(lambda _: worker(), range(2)))
        self.assertEqual(sum(x is not None for x in result),1)

    def test_refuse_changed_managed_claim_during_native_confirmation(self):
        c,e = self.battle()
        before = self.loot()
        def change(proof):
            self.q.db.execute('UPDATE claims SET digest=? WHERE claim=?', ('c'*64,c))
            return proof
        with self.assertRaises(Conflict):
            self.q.prepare(c,self.owner,Witness(e,self.owner,change))
        self.assertEqual(self.q.db.execute('SELECT count(*) FROM skinning_cure_intents').fetchone(),(0,))
        self.q.db.execute('UPDATE claims SET digest=? WHERE claim=?',(before[0][2],c))
        self.q.prepare(c,self.owner,Witness(e,self.owner))
        self.assertEqual(self.loot(), before)

    def test_disk_failure_does_not_spend_right_or_permanently_consume_attempt(self):
        import sqlite3
        c,e = self.battle()
        before = self.loot()
        self.q.db.execute("""CREATE TRIGGER reject_skinning BEFORE INSERT ON skinning_cure_intents
                          BEGIN SELECT RAISE(ABORT,'simulated write failure'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            self.q.prepare(c,self.owner,Witness(e,self.owner))
        self.assertEqual(self.loot(),before)
        self.assertEqual(self.q.db.execute('SELECT count(*) FROM skinning_cure_intents').fetchone(),(0,))
        self.q.db.execute('DROP TRIGGER reject_skinning')
        self.open().prepare(c,self.owner,Witness(e,self.owner))
        self.assertEqual(self.loot(),before)
