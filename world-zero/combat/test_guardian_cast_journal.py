from dataclasses import replace
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from uuid import UUID

from guardian_cast_journal import _GuardianCastJournal, Refused, open_guardian_cast_journal
from guardian_starter_policy import Actor, Target

WORLD=UUID(int=1)
WRONG_WORLD=UUID(int=2)
ONE=UUID(int=40)
TWO=UUID(int=41)
SESSION=UUID(int=100)
T=2**34+7
INSTANCE=object()
RECEIPT=object()


class Fixture:
    def __init__(self):
        self.tick=T
        self.qualified=True
        self.exact_target=True
        self.outcome='APPLIED'
    def current_saved_tick(self,instance,world):
        return self.tick if instance is INSTANCE and world==WORLD else None
    def current_exact_actor(self,instance,actor):
        return self.qualified and actor.session==SESSION
    def current_exact_target(self,instance,target):
        return self.exact_target
    def verified_outcome(self,instance,reservation,receipt):
        return self.outcome if instance is INSTANCE and receipt is RECEIPT else None
    def actor(self,owner=ONE):
        return Actor(owner,SESSION,INSTANCE,self.tick,2,6,True,True,True,True,
                     10,45,9,(0,0,0,0),UUID(int=1000),False)
    def ally(self,actor):
        return Target(UUID(int=700),INSTANCE,self.tick,2,'ally',2.5,True,True,False,
                      actor.party,actor.account,actor.session)


def journal(path,f,create=False):
    return _GuardianCastJournal(path,WORLD,INSTANCE,f,initialize_absent=create)


def crash_child(path):
    f=Fixture()
    db=journal(path,f)
    cast=db.reserve(True,UUID(int=8),2,f.actor(),f.ally(f.actor()))
    if cast is None:
        raise RuntimeError('child did not receive a committed exact slot token')
    os._exit(77)  # no SQLite close, guard shutdown or context-manager cleanup


class Casts(unittest.TestCase):
    def setUp(self):
        temporary=TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.path=Path(temporary.name)/'guardian.sqlite3'
        self.f=Fixture()

    def open(self,create=False):
        d=journal(self.path,self.f,create)
        self.addCleanup(d.close)
        return d

    def test_runtime_opener_absent_file_wrong_world_and_no_clobber(self):
        with self.assertRaises(PermissionError):open_guardian_cast_journal(self.path)
        with self.assertRaises(Refused):self.open()
        self.assertFalse(self.path.exists())
        self.open(True)
        with self.assertRaises(FileExistsError):self.open(True)
        with self.assertRaises(Refused):
            _GuardianCastJournal(self.path,WRONG_WORLD,INSTANCE,self.f)

    def test_completed_cast_fences_survive_reopen_saved_tick_and_request_replay(self):
        d=self.open(True); f=self.f
        r=UUID(int=71)
        cast=d.reserve(True,r,1,f.actor(),None)
        self.assertIsNotNone(cast)
        self.assertTrue(d.current(True,cast,f.actor(),None))
        self.assertFalse(d.settle(True,cast,f.actor(),None,object()))
        self.assertTrue(d.settle(True,cast,f.actor(),None,RECEIPT))
        self.assertFalse(d.settle(True,cast,f.actor(),None,RECEIPT))
        reopened=self.open()
        f.tick=30
        self.assertIsNone(reopened.reserve(True,UUID(int=72),1,f.actor(),None))
        f.tick=T+19
        self.assertIsNone(reopened.reserve(True,UUID(int=73),3,f.actor(),None))
        self.assertIsNotNone(reopened.reserve(True,UUID(int=74),3,f.actor(TWO),None))
        f.tick=T+20
        another=reopened.reserve(True,UUID(int=73),3,f.actor(),None)
        self.assertIsNotNone(another)
        f.outcome='NO_EFFECT'
        self.assertTrue(reopened.settle(True,another,f.actor(),None,RECEIPT))
        f.tick=T+159
        self.assertIsNone(reopened.reserve(True,UUID(int=72),1,f.actor(),None))
        f.tick=T+160; f.outcome='APPLIED'
        self.assertIsNone(reopened.reserve(True,r,1,f.actor(),None))
        self.assertIsNone(reopened.reserve(True,r,1,f.actor(UUID(int=42)),None))
        self.assertIsNotNone(reopened.reserve(True,UUID(int=72),1,f.actor(),None))

    def test_abrupt_child_commit_pending_reopens_as_unreplayable_hold(self):
        self.open(True)
        child=subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),'--crash-child',str(self.path)],check=False)
        self.assertEqual(child.returncode,77)
        restarted=self.open()
        self.f.tick=T+20_000
        self.assertIsNone(restarted.reserve(True,UUID(int=8),2,self.f.actor(),self.f.ally(self.f.actor())))
        self.assertIsNone(restarted.reserve(True,UUID(int=9),1,self.f.actor(),None))
        self.assertIsNotNone(restarted.reserve(True,UUID(int=10),1,self.f.actor(TWO),None))
        with sqlite3.connect(self.path) as raw:
            self.assertEqual(raw.execute('SELECT state, owner, session, tick, skill_until '
                'FROM guardian_cast WHERE request=?',(UUID(int=8).hex,)).fetchone(),
                ('P',ONE.hex,SESSION.hex,T,None))

    def test_current_begin_and_ack_require_world_authority_session_target_tick_and_identity(self):
        f=self.f; d=self.open(True)
        a=f.actor();target=f.ally(a)
        original=UUID(int=20)
        f.exact_target=False
        self.assertIsNone(d.reserve(True,original,2,a,target))
        f.exact_target=True
        f.qualified=False
        self.assertIsNone(d.reserve(True,original,2,a,target))
        f.qualified=True
        self.assertIsNone(d.reserve(False,original,2,a,target))
        self.assertIsNone(d.reserve(True,original,2,replace(a,tick=f.tick-1),target))
        self.assertIsNone(d.reserve(True,original,2,replace(a,authority=object()),target))
        t=d.reserve(True,original,2,a,target)
        self.assertIsNotNone(t)
        self.assertFalse(d.settle(True,replace(t),a,target,RECEIPT))
        self.assertFalse(d.settle(True,t,replace(a,session=UUID(int=102)),target,RECEIPT))
        self.assertFalse(d.settle(True,t,a,replace(target,consent_session=UUID(int=102)),RECEIPT))
        self.assertFalse(d.settle(True,t,a,replace(target,entity=UUID(int=99)),RECEIPT))
        self.assertFalse(d.settle(False,t,a,target,RECEIPT))
        f.exact_target=False
        self.assertFalse(d.current(True,t,a,target))
        self.assertFalse(d.settle(True,t,a,target,RECEIPT))
        f.exact_target=True
        # A separately opened ledger cannot finish another process/handle's already persisted token.
        self.assertFalse(self.open().settle(True,t,a,target,RECEIPT))
        self.assertTrue(d.settle(True,t,a,target,RECEIPT))

    def test_canonical_admission_gates_never_reserve(self):
        f=self.f; d=self.open(True)
        for patch in ({'issued_role':1},{'newly_enrolled_guardian':False},
                      {'offhand_shield':False},{'valid_adventure_grounded':False},
                      {'points':10},{'xp':1}):
            with self.subTest(patch=patch):
                self.assertIsNone(d.reserve(True,UUID(int=110),1,replace(f.actor(),**patch),None))
        with sqlite3.connect(self.path) as raw:
            self.assertEqual(raw.execute('SELECT COUNT(*) FROM guardian_cast').fetchone(),(0,))

    def test_rollback_failed_ack_keeps_pending_and_bad_index_fails_closed(self):
        f=self.f; d=self.open(True)
        r=UUID(int=71); a=f.actor(); token=d.reserve(True,r,1,a,None)
        with sqlite3.connect(self.path) as raw:
            raw.execute("""CREATE TRIGGER fail_ack BEFORE UPDATE ON guardian_cast
                           BEGIN SELECT raise(ABORT,'simulated refusal after intent'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            d.settle(True,token,a,None,RECEIPT)
        with sqlite3.connect(self.path) as raw:
            self.assertEqual(raw.execute('SELECT state,skill_until FROM guardian_cast').fetchone(),('P',None))
            raw.execute('DROP TRIGGER fail_ack')
        self.assertTrue(d.settle(True,token,a,None,RECEIPT))
        with sqlite3.connect(self.path) as raw:
            raw.execute('DROP INDEX guardian_pending')
        with self.assertRaisesRegex(Refused,'missing tables or constraints'):
            self.open()


if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--crash-child':
        crash_child(Path(sys.argv[2]))
    unittest.main()
