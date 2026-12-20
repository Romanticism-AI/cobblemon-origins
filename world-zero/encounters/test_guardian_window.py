"""Bound native encounter chronology and replay checks, never starts a server."""
from dataclasses import replace
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from scheduler import Participant, PHASES, Proof, Scheduler, SCHEMA, SOURCES, catalog


def prepared(s, world, actor, now=10, ttl=60):
    run=s.open('moraine',world,[Participant(actor,3,'articuno')],now,now+ttl,'fixture-bounty')
    for phase,source,tick in zip(PHASES[:3],SOURCES[:3],range(now,now+3)):
        event=Proof(run+phase,run,actor,phase,source,tick)
        if s.record(event,world,tick)!='advanced':
            raise AssertionError('fixture room did not prepare')
    return run


class GuardianWindow(unittest.TestCase):
    def test_victory_cannot_predate_binding_including_after_restart(self):
        with TemporaryDirectory() as t:
            db=Path(t)/'room.db'
            s=Scheduler(db,catalog(),fixture=True)
            run=prepared(s,'realm-a','A')
            self.assertFalse(s.bind_native_entity(run,'guardian','realm-a',11))
            self.assertTrue(s.bind_native_entity(run,'guardian','realm-a',20))
            self.assertFalse(s.bind_native_entity(run,'guardian','realm-a',25))
            s.close()
            s=Scheduler(db,catalog(),fixture=True)
            win=Proof('native',run,'A','guardian','native-victory',19,'guardian',('A',))
            self.assertEqual(s.record(win,'realm-a',21),'rejected')
            self.assertIsNone(s.claim(21,28))
            win=replace(win,observed_at=20)
            self.assertEqual(s.record(win,'realm-a',21),'advanced')
            self.assertEqual(s.record(win,'realm-b',21),'rejected')
            self.assertEqual(s.record(win,'realm-a',21),'repeat')
            self.assertEqual(s.record(replace(win,observed_at=21),'realm-a',21),'conflict')
            result=Proof('return',run,'A','return','server-spatial',22)
            self.assertEqual(s.record(result,'realm-a',22),'complete')
            receipt=s.claim(22,30)
            self.assertEqual(receipt.payload[2:],('A','fixture-bounty'))
            self.assertTrue(s.acknowledge(receipt,'test-only',now=22))
            self.assertIsNone(s.claim(30,40))
            s.close()

    def test_binding_reserves_one_specimen_and_closed_window_stays_closed(self):
        with TemporaryDirectory() as t:
            s=Scheduler(Path(t)/'room.db',catalog(),fixture=True)
            a=prepared(s,'realm-a','A')
            b=prepared(s,'realm-b','B')
            self.assertTrue(s.bind_native_entity(a,'only-once','realm-a',20))
            self.assertFalse(s.bind_native_entity(b,'only-once','realm-b',20))
            self.assertFalse(s.bind_native_entity(b,'candidate','realm-a',20))
            self.assertTrue(s.bind_native_entity(b,'candidate','realm-b',20))
            stale=Proof('stale',a,'A','guardian','native-victory',67,'only-once',('A',))
            self.assertEqual(s.record(stale,'realm-a',70),'rejected')
            self.assertIsNone(s.claim(71,80))
            s.close()

    def test_legacy_active_binding_without_chronology_is_not_new_proof(self):
        with TemporaryDirectory() as t:
            db=Path(t)/'room.db'
            with sqlite3.connect(db) as legacy:
                legacy.executescript(SCHEMA.replace('native_bound_at INTEGER, ',''))
                legacy.execute(
                    "INSERT INTO runs(id,dungeon,world,stage,expires,started,observed,native_entity) "
                    "VALUES('old','moraine','realm-a',3,60,10,12,'old-guardian')")
                legacy.execute("INSERT INTO roster(run,player) VALUES('old','A')")
            s=Scheduler(db,catalog(),fixture=True)
            proof=Proof('legacy-win','old','A','guardian','native-victory',20,'old-guardian',('A',))
            self.assertEqual(s.record(proof,'realm-a',20),'rejected')
            self.assertIsNone(s.claim(21,30))
            self.assertEqual(s.leave('old','A',22),'unblocked')
            fresh=prepared(s,'realm-a','A',23)
            self.assertFalse(s.bind_native_entity(fresh,'old-guardian','realm-a',26))
            self.assertTrue(s.bind_native_entity(fresh,'new-guardian','realm-a',26))
            s.close()


if __name__=='__main__':
    unittest.main()
