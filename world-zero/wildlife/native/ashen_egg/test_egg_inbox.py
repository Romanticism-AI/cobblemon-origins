"""Ashen exact two signed contact receipts -> independent fixture egg -> return."""
from dataclasses import replace
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from unittest import TestCase,main
from encounters.scheduler import Scheduler,catalog
from wildlife.native.guardian_inbox import Inbox
from wildlife.native.ashen_egg.egg_inbox import Binding,EggInbox,POLICY,PADS,DAIS,WORLD
from wildlife.native.capstone_return.return_inbox import CapstoneInbox,Binding as ReturnBinding
from wildlife.native.capstone_return.test_return_inbox import seed,packet as return_packet,KEY as RETURN_KEY
from wildlife.native.l6_return.test_return_inbox import u,signed,GUARD_KEY,A,B,ENTITY,BATTLE,DEPLOY,SAVED

KEY=b'E'*32
FACTION=u(91)
APPROVED={(DEPLOY,FACTION,POLICY)}

def packet(b,seat=1,epoch=None,**changes):
    fields=dict(deployment=b.deployment,run=b.run,world=WORLD,site='ashencrown',battle=BATTLE,
                guardian=ENTITY,faction=b.faction,ticket=str(b.ticket),group=str(b.group),owner=b.owners[seat-1],
                role=str(seat),victory=str(b.victory_tick),expiry=str(b.expiry_tick),
                observed=str(b.victory_tick+seat),epoch=str(b.guardian_epoch+seat if epoch is None else epoch),
                pad=PADS[seat-1],dais=DAIS)
    fields.update(changes)
    return signed(['ORIGINS-ASHEN-EGG-CONTACT-1',*fields.values()],KEY)

def setup(s):
    g,old=seed(s,'ashencrown')
    b=Binding(old.run,DEPLOY,FACTION,100,101,(A,B),34,SAVED+14,SAVED+100)
    return g,b

class Tests(TestCase):
    def test_java_vectors(self):
        b=Binding('1'*32,DEPLOY,FACTION,100,101,(A,B),15,SAVED+14,SAVED+100)
        self.assertEqual(packet(b,1)[1],'ba0caafda993e463ae8309932a0f2d489e1389ba80cbb4adad97b1a2664565a5')
        self.assertEqual(packet(b,2)[1],'d3a65b05c0ec4f62fb9b7d097bd91bc52683faef3c4b618c2617e399974b6332')

    def test_both_contact_orders_restart_then_exits_and_rewards(self):
        for seats in ((1,2),(2,1)):
            with self.subTest(seats=seats),TemporaryDirectory() as d:
                path=Path(d)/'fixture.sqlite';s=Scheduler(path,catalog(),fixture=True);g,b=setup(s)
                self.assertFalse(EggInbox(s,g,KEY,(),fixture=True).bind_fixture(b,34))
                box=EggInbox(s,g,KEY,APPROVED,fixture=True)
                self.assertTrue(box.bind_fixture(b,34))
                first=packet(b,seats[0]);second=packet(b,seats[1])
                self.assertEqual(box.ingest(*first,36),'contact-recorded')
                self.assertIsNone(box.settled(b.run))
                self.assertIsNone(s.claim(36,50))
                self.assertEqual(s.db.execute('SELECT stage FROM runs WHERE id=?',(b.run,)).fetchone(),(4,))
                s.close();s=Scheduler(path,catalog(),fixture=True)
                g=Inbox(s.db,GUARD_KEY,catalog(),fixture=True);box=EggInbox(s,g,KEY,APPROVED,fixture=True)
                self.assertEqual(box.ingest(*first,36),'repeat')
                self.assertEqual(box.ingest(*second,36),'fixture-egg-applied')
                seal=box.settled(b.run)
                self.assertIsNotNone(seal)
                self.assertEqual((seal.actor,seal.epoch,seal.saved_seal),(B,36,SAVED+16))
                self.assertIsNone(s.claim(36,50))
                self.assertEqual(box.ingest(*second,37),'repeat')
                exits=CapstoneInbox(s,g,RETURN_KEY,fixture=True)
                rb=ReturnBinding(b.run,b.deployment,'ashencrown',b.faction,seal.event,b.ticket,b.group,
                                 b.owners,seal.actor,b.owners,b.guardian_epoch,seal.epoch,b.victory_tick,
                                 seal.saved_seal,SAVED+500)
                self.assertTrue(exits.bind_fixture(rb,36))
                self.assertEqual(exits.ingest(*return_packet(rb,1,40),40),'return-witnessed')
                self.assertIsNone(s.claim(40,50))
                self.assertEqual(exits.ingest(*return_packet(rb,2,41),41),'complete')
                self.assertEqual(box.settled(b.run),seal)
                self.assertEqual({s.claim(42,50).player,s.claim(42,50).player},{A,B})
                self.assertIsNone(s.claim(42,50));s.close()

    def test_reject_wrong_contact_lease_and_atomic_failure(self):
        with TemporaryDirectory() as d:
            s=Scheduler(Path(d)/'fixture.sqlite',catalog(),fixture=True);g,b=setup(s)
            box=EggInbox(s,g,KEY,APPROVED,fixture=True)
            self.assertTrue(box.bind_fixture(b,34))
            self.assertFalse(box.bind_fixture(replace(b,owners=(B,A)),34))
            first=packet(b,1)
            for wrong in (dict(owner=B),dict(role='2'),dict(pad=PADS[1]),dict(dais='204,161,2147'),
                          dict(ticket='99'),dict(faction=u(3)),dict(battle=u(99)),dict(observed=str(SAVED+100)),
                          dict(epoch='33'),dict(site='whiteout')):
                with self.subTest(wrong=wrong):self.assertEqual(box.ingest(*packet(b,**wrong),36),'rejected')
            self.assertEqual(box.ingest(*first,36),'contact-recorded')
            self.assertEqual(box.ingest(*packet(b,1,epoch=36),36),'conflict')
            # Reverse wall-clock order relative to saved observation is impossible.
            self.assertEqual(box.ingest(*packet(b,2,epoch=34),36),'rejected')
            second=packet(b,2)
            with s.db:s.db.execute(
                "CREATE TRIGGER fail_egg BEFORE INSERT ON native_ashen_contact_settlement "
                "BEGIN SELECT RAISE(ABORT,'fixture crash'); END")
            with self.assertRaises(sqlite3.IntegrityError):box.ingest(*second,36)
            self.assertEqual(s.db.execute('SELECT stage FROM runs WHERE id=?',(b.run,)).fetchone(),(4,))
            self.assertEqual(s.db.execute('SELECT count(*) FROM egg_seals').fetchone(),(0,))
            self.assertEqual(s.db.execute('SELECT count(*) FROM native_ashen_contact_receipt').fetchone(),(1,))
            with s.db:s.db.execute('DROP TRIGGER fail_egg')
            self.assertEqual(box.ingest(*second,36),'fixture-egg-applied')
            seal=box.settled(b.run)
            with s.db:s.db.execute('DELETE FROM proofs WHERE id=?',(seal.event,))
            self.assertIsNone(box.settled(b.run))
            self.assertEqual(box.ingest(*second,37),'conflict')
            self.assertIsNone(s.claim(37,50));s.close()

if __name__=='__main__':main()
