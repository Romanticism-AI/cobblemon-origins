import os
from pathlib import Path
from unittest import TestCase

from gathering_conservation_practice import compose
from gathering_practice_candidate import LANES, fenced


class ConservationPractice(TestCase):
    def test_wrong_world_is_not_a_compatible_variant(self):
        with self.assertRaisesRegex(ValueError,'exact reviewed 865e'):
            compose(b'unreviewed world')

    def test_genuine_archive_outputs_exactly_one_replacement_per_profession(self):
        base=os.getenv('ORIGINS_REVIEWED_GATHERING_REHEARSAL')
        if not base:
            self.skipTest('exact historical rehearsal not staged')
        original=Path(base).read_bytes()
        packs=compose(original)
        self.assertEqual(packs,compose(original))
        self.assertEqual(set(packs),{lane.filename for lane in LANES})
        for lane in LANES:
            functions=fenced(packs[lane.filename])
            prefix=f'data/origins_canonical_{lane.provider}/function/'
            self.assertIn(f'#armed {lane.gate} 0',functions[prefix+'load.mcfunction'].decode())
            self.assertNotIn(lane.guard.encode(),b''.join(v for k,v in functions.items() if k.startswith(prefix+'hit/')))
            self.assertEqual(sum(v.count(lane.guard.encode()) for k,v in functions.items() if k.startswith(prefix)),3)
            self.assertFalse(any(b'players add @s owzp_xp' in v for k,v in functions.items() if k.startswith(prefix+lane.final+'/')))
