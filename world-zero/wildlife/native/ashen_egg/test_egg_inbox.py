"""Ashen exact two signed contact receipts -> independent fixture egg -> return."""
from dataclasses import replace
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from unittest import TestCase,main
from encounters.scheduler import Scheduler,Participant,Proof,PHASES,SOURCES,catalog
from encounters.shared_faction_authority import SharedRealmAuthority,POLICY as GROUP_POLICY,FORMAT as GROUP_FORMAT
from wildlife.native.guardian_inbox import Inbox
from wildlife.native.ashen_egg.egg_inbox import Binding,EggInbox,POLICY,PADS,DAIS,WORLD
from wildlife.native.capstone_return.return_inbox import CapstoneInbox,Binding as ReturnBinding
from wildlife.native.capstone_return.test_return_inbox import seed,packet as return_packet,KEY as RETURN_KEY
from wildlife.native.l6_return.test_return_inbox import u,signed,GUARD_KEY,A,B,ENTITY,MON,BATTLE,DEPLOY,SAVED,prepare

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

    def test_shared_original_faction_enforced_across_egg_return_and_boon(self):
        with TemporaryDirectory() as d:
            s=Scheduler(Path(d)/'fixture.sqlite',catalog(),fixture=True)
            members=(A,B);party=[Participant(x,10,'moltres') for x in members]
            for at,site in ((0,'cinderline'),(10,'blackglass')):
                previous=prepare(s,site,party,at)
                self.assertTrue(s.bind_native_entity(previous,previous+'-e',WORLD,at+3))
                self.assertEqual(s.record(Proof(previous+'-v',previous,A,'guardian','native-victory',at+4,
                                                 previous+'-e',members),WORLD,at+4),'advanced')
                for i,p in enumerate(members):
                    self.assertEqual(s.record(Proof(previous+p,previous,p,'return','server-spatial',at+5+i),WORLD,at+5+i),
                                     'return-witnessed' if i==0 else 'complete')
            group_key=b'F'*32
            faction=SharedRealmAuthority(s,group_key,{(WORLD,'moltres'):DEPLOY},fixture=True)
            self.assertTrue(faction.register_scope(WORLD,'moltres'))
            run=s.open('ashencrown',WORLD,party,30,130,GROUP_POLICY)
            membership=signed([GROUP_FORMAT,DEPLOY,WORLD,'moltres',run,FACTION,','.join(members),
                               '30',u(80),GROUP_POLICY],group_key)
            self.assertEqual(faction.bind_original(*membership,30),'fixture-bound')
            for i in range(3):
                self.assertEqual(s.record(Proof(run+str(i),run,A,PHASES[i],SOURCES[i],30+i),WORLD,30+i),'advanced')
            self.assertTrue(s.bind_native_entity(run,ENTITY,WORLD,33))
            g=Inbox(s.db,GUARD_KEY,catalog(),fixture=True)
            self.assertTrue(g.bind(run,WORLD,ENTITY,MON,33))
            gp=signed(['ORIGINS-GUARDIAN-1',run,WORLD,ENTITY,MON,'cobblemon:'+BATTLE,'34',A,','.join(members)],GUARD_KEY)
            self.assertEqual(g.ingest(*gp,34),'fixture-staged')
            self.assertEqual(g.apply_fixture(s,run,WORLD,34),'fixture-applied')
            b=Binding(run,DEPLOY,FACTION,100,101,members,34,SAVED+14,SAVED+100)
            wrong=replace(b,faction=u(92));approved=APPROVED|{(DEPLOY,u(92),POLICY)}
            self.assertFalse(EggInbox(s,g,KEY,approved,fixture=True).bind_fixture(b,34))
            box=EggInbox(s,g,KEY,approved,fixture=True,faction_authority=faction)
            self.assertFalse(box.bind_fixture(wrong,34))
            self.assertTrue(box.bind_fixture(b,34))
            self.assertEqual(box.ingest(*packet(b,1),35),'contact-recorded')
            self.assertEqual(box.ingest(*packet(b,2),36),'fixture-egg-applied')
            seal=box.settled(run)
            rb=ReturnBinding(run,DEPLOY,'ashencrown',FACTION,seal.event,100,101,members,seal.actor,members,
                             34,seal.epoch,b.victory_tick,seal.saved_seal,SAVED+500)
            self.assertFalse(CapstoneInbox(s,g,RETURN_KEY,fixture=True).bind_fixture(rb,36))
            exits=CapstoneInbox(s,g,RETURN_KEY,fixture=True,faction_authority=faction)
            self.assertFalse(exits.bind_fixture(replace(rb,faction=u(92)),36))
            self.assertTrue(exits.bind_fixture(rb,36))
            self.assertEqual(exits.ingest(*return_packet(rb,1,40),40),'return-witnessed')
            self.assertIsNone(faction.review_first(WORLD,'moltres',40))
            self.assertEqual(exits.ingest(*return_packet(rb,2,41),41),'complete')
            value=faction.review_first(WORLD,'moltres',41)
            self.assertEqual((value.run,value.faction,value.members),(run,FACTION,members))
            self.assertIsNone(faction.entitlement(WORLD,'moltres',u(92),41))
            self.assertIsNone(s.claim(41,50))
            s.close()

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
