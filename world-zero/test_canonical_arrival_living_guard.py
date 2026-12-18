"""Verify the strictly bounded historical comparison, not native movement."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from hashlib import sha256
from os import environ
import unittest
from canonical_arrival_living_guard import TICK, NEW, OLD, build, revise_tick

class GuardDelta(unittest.TestCase):
    def test_exact_terminal_code(self):
        source='scoreboard players add @s owz_realm 0\n'+OLD+'\n'
        self.assertEqual(revise_tick(source),source.replace(OLD,NEW))
        self.assertIn('DeathTime:0s',NEW)
        self.assertIn('Health:0.0f',NEW)
        self.assertIn('owca_death matches 1..',NEW)
        for other in (NEW+'\n',source+source,source+'return 1\n'):
            with self.assertRaises(ValueError):
                revise_tick(other)

    def test_foreign_pack_does_not_write_a_candidate(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp)
            wrong=path/'wrong.zip'
            with ZipFile(wrong,'x') as z:
                z.writestr('pack.mcmeta','{}')
            with self.assertRaisesRegex(ValueError,'exact scoped'):
                build(wrong,path/'candidate.zip')
            self.assertFalse((path/'candidate.zip').exists())

    @unittest.skipUnless(environ.get('ORIGINS_ARRIVAL_TEXT_EXACT'),'historical exact Arrival bytes not supplied')
    def test_exact_fixture_keeps_all_unrelated_bytes(self):
        prior=Path(environ['ORIGINS_ARRIVAL_TEXT_EXACT'])
        with TemporaryDirectory() as tmp:
            path=Path(tmp)
            a,b=path/'a.zip',path/'b.zip'
            info=build(prior,a)
            self.assertEqual(info,build(prior,b))
            self.assertEqual(a.read_bytes(),b.read_bytes())
            self.assertFalse(info['mounted'])
            self.assertEqual(info['changedMembers'],[TICK])
            self.assertEqual(sha256(a.read_bytes()).hexdigest(),
                             '80e03f553a8aa69e397b3f6e175590de228c1f5ac221234cd157ef26a1b525a4')
            with ZipFile(prior) as old, ZipFile(a) as guarded:
                self.assertEqual(old.namelist(),guarded.namelist())
                changed={p for p in old.namelist() if old.read(p)!=guarded.read(p)}
                self.assertEqual(changed,{TICK})
                self.assertEqual(old.read(TICK).replace(OLD.encode(),NEW.encode()),guarded.read(TICK))

if __name__=='__main__':
    unittest.main()
