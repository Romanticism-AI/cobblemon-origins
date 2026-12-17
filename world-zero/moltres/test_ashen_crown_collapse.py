"""Exact hosted Anvil tests for the optional Ashen Crown landscape."""
import json
import os
from pathlib import Path
import sys
import unittest
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(ROOT), str(ROOT/'continental'), str(ROOT/'wildlife'), str(ROOT/'platform')]
from audit_counterpart_habitats import chunk_payload
from moltres.ashen_crown_collapse import CUES, compose, sculpture, verify
from offline_anvil import parse_chunk
from sparse_world import DRY


class AshenCrownCollapse(unittest.TestCase):
    def test_authored_cooling_sections_do_not_use_hazards(self):
        blocks=sculpture()
        self.assertEqual((len(blocks),len({(x,z) for x,_,z in blocks})),(2658,153))
        self.assertEqual((min(y for _,y,_ in blocks), max(y for _,y,_ in blocks)),(142,176))
        self.assertTrue(set(blocks.values())<=DRY)
        self.assertTrue(all(blocks[target]==material for _,_,target,material in CUES))

    @unittest.skipUnless(all(os.getenv(k) for k in ('ASHEN_REHEARSAL','ASHEN_DUNGEON','ASHEN_MASK')),
                         'requires exact retained hosted rehearsal geometry and source')
    def test_actual_summit_paths_and_visibility_are_conserved(self):
        prior={}
        base=Path(os.environ['ASHEN_DUNGEON'])
        proof=base/'Ashen-Crown-L10-Proof.json'
        with ZipFile(os.environ['ASHEN_REHEARSAL']) as ar:
            for cx in range(4,15):
                for cz in range(130,138):
                    region=ar.read(f'ORIGINS-Private-Rehearsal/region/r.{cx//32}.{cz//32}.mca')
                    at=(cx%32+32*(cz%32))*4
                    if region[at:at+4]==bytes(4):
                        continue
                    for (x,y,z),m in parse_chunk(chunk_payload(region,cx,cz),cx,cz).items():
                        prior[cx*16+x,y,cz*16+z]=m.removeprefix('minecraft:')
        job,report=compose(Path(os.environ['ASHEN_MASK']),base/'Ashen-Crown-L10-Sparse-Job.json',proof,prior)
        self.assertEqual(job['job_id'],'crown_collapse')
        self.assertEqual(report['unchanged_standable_route_cells'],1155)
        self.assertTrue(report['canonical_body_envelope_unchanged'])
        self.assertGreater(report['bedrock_contacts'],75)
        self.assertLess(abs(report['first_eye_rays'][0]['degrees_above_level']),15)
        self.assertLess(abs(report['first_eye_rays'][0]['degrees_from_east']),15)
        colliding=next(iter(sculpture()))
        with self.assertRaisesRegex(ValueError,'previously authored column'):
            verify(prior|{colliding:'tuff'},json.loads(proof.read_text()))


if __name__=='__main__':
    unittest.main()
