"""A persisted enrollment cannot issue grants for a mismatched room or seat."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from duo_enrollment import DuoEnrollment, ReturnSeat
from scheduler import Scheduler, Proof, PHASES, SOURCES, catalog
from test_duo_enrollment import req


class DuoTicketLineageTests(TestCase):
    def test_replayed_and_resolved_grants_require_exact_binding(self):
        for change in (
            "UPDATE duo_seats SET seat=3 WHERE seat=2",
            "UPDATE duo_enrollments SET site='reedglass'",
            "UPDATE duo_groups SET realm='zapdos'",
            "UPDATE duo_groups SET world='foreign'",
            "UPDATE duo_groups SET membership='foreign-digest'",
            "UPDATE runs SET expires=130",
            "UPDATE runs SET started=99",
            "UPDATE runs SET dungeon='reedglass'",
            "UPDATE duo_world_clock SET epoch='other-clock'",
        ):
            with self.subTest(change=change), TemporaryDirectory() as d:
                s=Scheduler(Path(d)/'duo.sqlite',catalog(),fixture=True)
                en=DuoEnrollment(s,fixture=True)
                _,issued=en.admit(req(),100)
                criteria=dict(ticket=issued.ticket,world='lab-world',realm='articuno',
                              epoch='clock-a',revision=1,player='A',now=105)
                self.assertEqual(en.resolve(**criteria),issued)
                with s.db:s.db.execute(change)
                self.assertIsNone(en.resolve(**criteria))
                status,payload=en.admit(req(),105)
                self.assertIn(status,('stale','conflict'))
                self.assertIsNone(payload)
                s.close()

    def test_return_route_rechecks_original_ticket_binding(self):
        with TemporaryDirectory() as d:
            s=Scheduler(Path(d)/'duo.sqlite',catalog(),fixture=True)
            en=DuoEnrollment(s,fixture=True)
            _,issued=en.admit(req(),100)
            world='lab-world'; run=issued.run
            for i in range(3):
                at=100+i
                self.assertEqual(s.record(Proof(f'phase-{i}',run,'A',PHASES[i],SOURCES[i],at),world,at),'advanced')
            self.assertTrue(s.bind_native_entity(run,'guardian',world,103))
            self.assertEqual(s.record(Proof('victory',run,'A','guardian','native-victory',104,
                                           'guardian',('A','B')),world,104),'advanced')
            scope=dict(ticket=issued.ticket,world=world,realm='articuno',
                       epoch='clock-a',revision=1,player='B',now=105)
            self.assertIsInstance(en.resolve_return(**scope),ReturnSeat)
            with s.db:s.db.execute("UPDATE duo_groups SET membership='wrong-digest'")
            self.assertIsNone(en.resolve_return(**scope))
            s.close()
