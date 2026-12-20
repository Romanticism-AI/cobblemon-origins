from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from hashlib import sha256
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from uuid import UUID

import private_barter as b
import private_barter_settlement as s

def u(n):return UUID(int=n)
WORLD=u(1000)
T=2**34+1
JOB=Path(os.environ['ORIGINS_ARCHIVE_JOB'])
GOODS={1:(b.timber,b.AXE,3),2:(b.fiber,b.SHEARS,3),3:(b.copper,b.PICK,4)}


def view(room,nonce,tick=T,accounts=(1,2),realms=(1,2)):
    people=[]; proofs=[]
    for i,(n,r) in enumerate(zip(accounts,realms,strict=True)):
        raw,tool,stock=GOODS[r]
        owner=u(n)
        p=b.Player(owner,r,7,b.STANDS[i],(b.Cell(raw(1),stock),b.Cell(tool,1))+(None,)*34,
                   3,True,True,True,True,True)
        units=tuple(sha256(repr((c.item,n,slot)).encode()).hexdigest() if c else None
                    for slot,c in enumerate(p.inventory))
        avatar=s.Avatar(p,u(n+50),100+n,f'{n+150:064x}',units,True)
        people.append(avatar)
        proofs.append(s.Approval(b.Consent(owner,u(accounts[1-i]),room,nonce,tick),avatar.session,avatar.inventory_revision))
    return s.CourtView(WORLD,room,nonce,tick,b.NEUTRAL,tuple(people),tuple(proofs))


class Host:
    def __init__(self,court):
        self.court=court
        self.tick=court.tick
        self.commit=None
    def saved_tick(self,world):return self.tick if world==WORLD else None
    def current_court(self,world,rendezvous,nonce):return self.court
    def lookup_atomic_commit(self,trade):return self.commit


def receipt(trade,tick,digest=402):
    return s.AtomicCommit(trade,WORLD,tick,f'{digest:064x}',tuple(
        s.SideCommit(x.owner,x.session,x.revision,x.revision+1,x.native_slots_sha256,
            f'{x.owner.int+400:064x}',x.before,x.after,x.units_before,x.units_after) for x in trade.legs))


def child_crash(path):
    h=Host(view(u(77),u(78)))
    d=s._BarterSettlement(path,WORLD,JOB,h)
    x=d.prepare(True,u(79),u(77),u(78))
    if d.take_handoff(True,d.handoff(True,x))!=x:
        raise AssertionError('no exact handoff to quarantine')
    os._exit(77)


class BarterSettlement(unittest.TestCase):
    def setUp(self):
        d=TemporaryDirectory();self.addCleanup(d.cleanup)
        self.path=Path(d.name)/'barter.sqlite'
        self.host=Host(view(u(11),u(12)))
        self.db=self.open(create=True)

    def open(self,host=None,create=False):
        d=s._BarterSettlement(self.path,WORLD,JOB,host or self.host,initialize_absent=create)
        self.addCleanup(d.close)
        return d

    def prepare(self,id=13):
        v=self.host.court
        return self.db.prepare(True,u(id),v.rendezvous,v.nonce)

    def test_all_cross_realm_pairs_exchange_only_exact_q1_and_kept_repair_stock(self):
        for n,realms in enumerate(((1,2),(1,3),(2,3)),1):
            tick=T+n
            v=view(u(40+n),u(50+n),tick,(2*n+1,2*n+2),realms)
            self.host.tick=tick;self.host.court=v
            a=self.prepare(80+n)
            self.assertEqual(self.db.recover(a.request),(a,'P'))
            for i,side in enumerate(a.legs):
                self.assertEqual(side.repair_stock_retained,GOODS[realms[i]][2]-1)
                self.assertEqual(side.after[side.incoming_slot],b.Cell(GOODS[realms[1-i]][0](1),1))
                self.assertEqual([j for j,x in enumerate(side.before) if x!=side.after[j]], [0,2])
            token=self.db.handoff(True,a)
            with self.assertRaises(b.Refused):self.open().take_handoff(True,token)
            with self.assertRaises(b.Refused):self.db.take_handoff(True,replace(token))
            self.assertEqual(self.db.take_handoff(True,token),a)
            with self.assertRaises(b.Refused):self.db.take_handoff(True,token)
            self.assertEqual(a.legs[0].units_after[a.legs[0].incoming_slot],
                             a.legs[1].units_before[a.legs[1].outgoing_slot])
            self.host.commit=receipt(a,tick,400+n)
            self.assertTrue(self.db.settle(a))
            self.assertEqual(self.db.recover(a.request),(a,'S'))

    def test_different_session_inventory_or_realm_consent_and_scope_refused(self):
        v=self.host.court
        x,y=v.people
        c,d=v.approvals
        for edited in (replace(v,people=(replace(x,session=u(555)),y)),
                       replace(v,approvals=(replace(c,inventory_revision=c.inventory_revision+1),d)),
                       replace(v,approvals=(replace(c,consent=replace(c.consent,tick=T-41)),d)),
                       replace(v,approvals=(replace(c,consent=replace(c.consent,partner=u(88))),d)),
                       replace(v,people=(replace(x,verified_native=False),y)),
                       replace(v,people=(replace(x,observation=replace(x.observation,feet=y.observation.feet)),y)),
                       replace(v,people=(replace(x,observation=replace(x.observation,inventory=(
                           b.Cell(b.timber(1),2),*x.observation.inventory[1:]))),y)),
                       replace(v,people=(replace(x,observation=replace(x.observation,inventory=(
                           b.Cell(b.timber(2),3),*x.observation.inventory[1:]))),y)),
                       replace(v,world=u(777)),view(v.rendezvous,v.nonce,realms=(2,2))):
            self.host.court=edited
            with self.assertRaises(b.Refused):self.prepare()
        self.assertEqual(self.db.db.execute('SELECT COUNT(*) FROM barter_orders').fetchone(),(0,))

    def test_handoff_rechecks_native_revision_consent_and_coherent_full_snapshot(self):
        v=self.host.court
        claim=self.prepare()
        x,y=v.people
        self.host.court=replace(v,people=(replace(x,native_slots_sha256='8'*64),y))
        with self.assertRaisesRegex(b.Refused,'changed ownership'):
            self.db.handoff(True,claim)
        self.host.court=v
        from unittest.mock import patch
        with patch.object(self.host,'current_court',side_effect=[v,replace(v,tick=T+1)]):
            with self.assertRaisesRegex(b.Refused,'changed during validation'):
                self.db.handoff(True,claim)
        self.assertEqual(self.db.recover(claim.request),(claim,'P'))
        token=self.db.handoff(True,claim)
        self.host.commit=receipt(claim,T)
        with self.assertRaisesRegex(b.Refused,'dispatched'):
            self.db.settle(claim)
        self.host.commit=None
        with self.assertRaisesRegex(b.Refused,'unhanded'):
            self.open().handoff(True,claim)

    def test_receipt_must_cover_exact_two_sets_with_no_extra_changes(self):
        trade=self.db.take_handoff(True,self.db.handoff(True,self.prepare()))
        complete=receipt(trade,T)
        a,c=complete.sides
        for bad in (replace(complete,sides=(a,)),
                    replace(complete,sides=(c,a)),
                    replace(complete,sides=(replace(a,owner=c.owner),c)),
                    replace(complete,sides=(a,replace(c,session=u(999)))),
                    replace(complete,sides=(replace(a,before_revision=102),c)),
                    replace(complete,sides=(replace(a,after_revision=100),c)),
                    replace(complete,sides=(a,replace(c,after=c.before))),
                    replace(complete,sides=(replace(a,after=(*a.after[:-1],b.Cell(b.timber(1),1))),c)),
                    replace(complete,sides=(replace(a,after=(b.Cell(b.timber(1),True),*a.after[1:])),c)),
                    replace(complete,sides=(replace(a,units_after=(*a.units_after[:-1],'a'*64)),c)),
                    replace(complete,committed_tick=T+1),
                    replace(complete,committed_tick=T-1)):
            self.host.commit=bad
            with self.assertRaises(b.Refused):self.db.settle(trade)
        self.assertEqual(self.db.db.execute('SELECT COUNT(*) FROM barter_owner_locks').fetchone(),(2,))
        self.host.commit=complete
        self.assertTrue(self.open().settle(trade))
        self.assertIsNone(self.db.settle(trade))
        self.assertEqual(self.db.db.execute('SELECT COUNT(*) FROM barter_owner_locks').fetchone(),(0,))

    def test_prepared_expiry_releases_only_unhanded_and_keeps_nonce_history(self):
        old=self.prepare()
        self.host.tick=T+41;self.host.court=view(u(22),u(23),T+41)
        new=self.prepare(24)
        self.assertEqual(self.db.recover(old.request),(old,'X'))
        with self.assertRaises(b.Refused):self.db.handoff(True,old)
        self.assertIsNotNone(new)
        self.host.tick=T+90;self.host.court=view(u(25),u(12),T+90)
        with self.assertRaisesRegex(b.Refused,'already used'):
            self.prepare(26)

    def test_actual_process_death_handed_off_never_reissued_or_expired(self):
        child=subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),'--crash',str(self.path)],check=False)
        self.assertEqual(child.returncode,77)
        newer=self.open()
        old,state=newer.recover(u(79))
        self.assertEqual(state,'D')
        self.host.tick=T+1000;self.host.court=view(u(81),u(82),T+1000)
        self.assertIsNone(newer.settle(old))
        with self.assertRaisesRegex(b.Refused,'already holds'):newer.prepare(True,u(83),u(81),u(82))
        with self.assertRaisesRegex(b.Refused,'unhanded'):newer.handoff(True,old)
        self.host.commit=receipt(old,T)
        self.assertTrue(newer.settle(old))
        self.assertIsNotNone(newer.prepare(True,u(83),u(81),u(82)))

    def test_concurrent_pairs_cannot_both_reserve_shared_owner(self):
        barrier=Barrier(2)
        def run(partner):
            h=Host(view(u(partner+90),u(partner+100),accounts=(1,partner)))
            db=s._BarterSettlement(self.path,WORLD,JOB,h)
            try:
                barrier.wait(5)
                try:return db.prepare(True,u(partner+110),h.court.rendezvous,h.court.nonce)
                except b.Refused:return None
            finally:
                db.close()
        with ThreadPoolExecutor(max_workers=2) as pool:
            results=list(pool.map(run,(2,3)))
        self.assertEqual(sum(r is not None for r in results),1)
        self.assertEqual(self.db.db.execute('SELECT COUNT(*) FROM barter_owner_locks').fetchone(),(2,))

    def test_commit_digest_replay_and_failure_are_atomic(self):
        old=self.db.take_handoff(True,self.db.handoff(True,self.prepare()))
        self.host.commit=receipt(old,T)
        self.db.db.execute("CREATE TRIGGER fail_release BEFORE DELETE ON barter_owner_locks BEGIN SELECT RAISE(ABORT,'fail'); END")
        with self.assertRaises(sqlite3.IntegrityError):self.db.settle(old)
        self.assertEqual(self.db.recover(old.request),(old,'D'))
        self.assertEqual(self.db.db.execute('SELECT COUNT(*) FROM barter_owner_locks').fetchone(),(2,))
        self.db.db.execute('DROP TRIGGER fail_release')
        self.assertTrue(self.db.settle(old))
        self.host.tick=T+1;self.host.court=view(u(20),u(21),T+1)
        new=self.db.take_handoff(True,self.db.handoff(True,self.prepare(22)))
        self.host.commit=receipt(new,T+1)
        with self.assertRaisesRegex(b.Refused,'commit replay'):self.db.settle(new)
        self.assertEqual(self.db.recover(new.request),(new,'D'))

    def test_missing_or_wrong_world_never_recreates_retained_journal(self):
        missing=self.path.with_name('missing.sqlite')
        with self.assertRaises(PermissionError):s.open_barter_settlement(missing)
        with self.assertRaises(b.Refused):s._BarterSettlement(missing,WORLD,JOB,self.host)
        self.assertFalse(missing.exists())
        with self.assertRaises(FileExistsError):self.open(create=True)
        with self.assertRaises(b.Refused):s._BarterSettlement(self.path,u(1111),JOB,self.host)


if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--crash':child_crash(Path(sys.argv[2]))
    unittest.main()
