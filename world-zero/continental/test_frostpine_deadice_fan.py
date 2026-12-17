"""Exact private archive, native property and legacy reader regression checks."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from frostpine_deadice_fan import (
    REGION, WORLD, build, chunk_nbt, parse_chunk, read_region,
)


class FrostpineFan(unittest.TestCase):
    def test_vanilla_leaf_states_are_explicit_and_private(self):
        cells={(0,90,0):'minecraft:stone',(0,91,0):'minecraft:spruce_log',
               (0,96,0):'minecraft:spruce_leaves'}
        candidate=chunk_nbt(0,0,cells,persistent_spruce=True)
        self.assertEqual(parse_chunk(candidate,0,0,persistent_spruce=True),cells)
        with self.assertRaisesRegex(ValueError,'Invalid dry palette'):
            parse_chunk(candidate,0,0)
        with self.assertRaisesRegex(ValueError,'persistent, dry and fully specified'):
            parse_chunk(chunk_nbt(0,0,cells),0,0,persistent_spruce=True)
        self.assertEqual(parse_chunk(chunk_nbt(0,0,{(0,90,0):'minecraft:stone'}),0,0),
                         {(0,90,0):'minecraft:stone'})

    def test_verified_candidate_preserves_exact_world_and_rebuilds(self):
        with TemporaryDirectory() as td:
            rebuilt=Path(td)/'candidate'
            build(args.hosted,args.mask,args.woodland_proof,rebuilt)
            name='Frostpine-Deadice-Fan-Private.zip'
            self.assertEqual((rebuilt/name).read_bytes(),(args.candidate/name).read_bytes())
        with ZipFile(args.hosted) as base, ZipFile(args.candidate/name) as candidate:
            original=base.read(WORLD+'/'+REGION)
            changed=candidate.read(REGION)
            report=json.loads(candidate.read('Frostpine-Deadice-Fan-Verification.json'))
            old_packets,old=read_region(original)
            new_packets,new=read_region(changed,spruce=True)
        self.assertTrue(all(new[p]==b for p,b in old.items()))
        added={p:b for p,b in new.items() if p not in old}
        self.assertEqual(len(added),55840)
        self.assertEqual(len({(x,z) for x,y,z in added}),11610)
        self.assertEqual(sum(new_packets[k]==v for k,v in old_packets.items()),128)
        self.assertEqual(len(new_packets)-len(old_packets),59)
        self.assertEqual(report['chartedTrailLengthsToOutlook'],[94,145])
        self.assertEqual(new[tuple(report['eyeRay']['firstHit'])],'calcite')
        self.assertFalse(report['officialMinecraftReadback'])
        self.assertFalse(report['gameplayServerStarted'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('hosted','mask','woodland_proof','candidate'):
        p.add_argument(n,type=Path)
    args=p.parse_args()
    unittest.main(argv=[__file__])
