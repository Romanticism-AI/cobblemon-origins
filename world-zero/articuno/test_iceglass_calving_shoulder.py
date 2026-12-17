"""Opt-in exact-scene checks; nothing here starts the game or modifies a save."""
import json
import os
from pathlib import Path
import sys
import unittest
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'wildlife'),str(ROOT/'platform')]
from articuno.iceglass_calving_shoulder import CUES, compose, sculpture, verify
from audit_counterpart_habitats import chunk_payload
from offline_anvil import parse_chunk
from sparse_world import DRY


class CalvingShoulder(unittest.TestCase):
    def test_materials_and_dimension_are_bounded(self):
        new=sculpture()
        self.assertEqual((len(new),len({(x,z) for x,_,z in new})),(1674,93))
        self.assertTrue(set(new.values())<=DRY)
        self.assertEqual((min(y for _,y,_ in new),max(y for _,y,_ in new)),(111,138))
        self.assertTrue(all(new[target]==material for _,_,target,material in CUES))

    @unittest.skipUnless(all(os.getenv(k) for k in ('ICEGLASS_REHEARSAL','ICEGLASS_DUNGEON','ICEGLASS_MASK')),
                         'requires the approved saved scene and bound source inputs')
    def test_actual_legacy_and_candidate_voxels(self):
        base=Path(os.environ['ICEGLASS_DUNGEON'])
        prior={}
        with ZipFile(os.environ['ICEGLASS_REHEARSAL']) as z:
            for cx in range(-94,-87):
                for cz in range(-123,-115):
                    region=z.read(f'ORIGINS-Private-Rehearsal/region/r.{cx//32}.{cz//32}.mca')
                    index=(cx%32+32*(cz%32))*4
                    if region[index:index+4]==bytes(4):
                        continue
                    payload=chunk_payload(region,cx,cz)
                    blocks=parse_chunk(payload,cx,cz)
                    prior.update({(cx*16+x,y,cz*16+z):m.removeprefix('minecraft:')
                                  for (x,y,z),m in blocks.items()})
        job,report=compose(Path(os.environ['ICEGLASS_MASK']),base/'Iceglass-Relay-Sparse-Job.json',
                           base/'Iceglass-Relay-Geometry-Proof.json',prior)
        self.assertEqual(job['job_id'],'iceglass_calving')
        self.assertEqual(report['blocks'],1674)
        self.assertEqual(report['conserved_reachable_cells'],1893)
        self.assertGreater(report['bedrock_contacts'],100)
        self.assertLess(report['first_eye_rays'][1]['degrees_from_south'],20)
        self.assertLess(abs(report['first_eye_rays'][1]['degrees_above_level']),12)
        collision=next(iter(sculpture()))
        with self.assertRaisesRegex(ValueError,'previously authored column'):
            verify(prior|{collision:'andesite'},json.loads((base/'Iceglass-Relay-Geometry-Proof.json').read_text()))


if __name__=='__main__':
    unittest.main()
