"""Exact native geometry can be checked without a client, loader, or save writes."""
import os
from pathlib import Path
import sys
import unittest
from zipfile import ZipFile
from zlib import decompress

sys.path.insert(0, str(Path(__file__).with_name('platform')))
from offline_anvil import parse_chunk
from stormlee_first_hunt import HOME, PROOF, SCORE, TRAIL, emit, prove, verified

DISTANCES=(17,25,16,174,150,186,28,1)
FLOORS=('polished_tuff','andesite','andesite','andesite','andesite','polished_tuff','clay','polished_tuff')


class FirstHuntTrailTest(unittest.TestCase):
    def rows(self):
        return [dict(label=label,feet=list(feet),floor=floor,steps_from_previous=steps)
                for (label,feet,_),floor,steps in zip(TRAIL,FLOORS,DISTANCES)]

    def test_wrong_checkpoint_is_rejected(self):
        doc={PROOF:self.rows()}
        self.assertEqual(len(verified(doc)),8)
        doc[PROOF][1]['feet'][0]+=1
        with self.assertRaisesRegex(ValueError,'South Court Gate'):
            verified(doc)

    def test_progress_requires_realm_current_stop_body_clearance_and_ground(self):
        commands={}
        emit(self.rows(),lambda key,*lines:commands.update({key:'\n'.join(lines)}),
             lambda obj:'tellraw @s '+repr(obj),'origins_canonical_discovery')
        advance=commands['stormlee_trail/advance']
        self.assertIn('owz_realm=2',advance)
        for i in range(1,9):
            self.assertIn(f'{SCORE} matches {i}',advance)
            self.assertIn(f'if function origins_canonical_discovery:stormlee_trail/check/{i}',advance)
            self.assertIn(f'players set @s {SCORE} {i+1}',commands[f'stormlee_trail/visited/{i}'])
            check=commands[f'stormlee_trail/check/{i}']
            self.assertIn('loaded ',check)
            self.assertEqual(check.count('minecraft:air'),2)
        self.assertEqual(advance.count('nbt={OnGround:1b}'),8)
        self.assertEqual(advance.count('distance=..0.65'),8) # adjacent final markers do not overlap at their centers.
        all_commands='\n'.join(commands.values())
        for forbidden in ('teleport ', 'experience ', 'owzp_xp', 'give @s', 'setblock ', 'forceload '):
            self.assertNotIn(forbidden,all_commands)
        self.assertIn('pad/zapdos',commands['stormlee_trail/start'])
        self.assertEqual(HOME,(672,79,290))

    @unittest.skipUnless(os.getenv('ORIGINS_STORMLEE_TRAIL_REGION_ZIP'),'exact compiled native geometry is optional')
    def test_reciprocal_route_on_exact_saved_blocks(self):
        dry={}
        with ZipFile(os.environ['ORIGINS_STORMLEE_TRAIL_REGION_ZIP']) as z:
            names=set(z.namelist())
            cache={}
            for cx in range(40,61):
                for cz in range(16,41):
                    key=f'region/r.{cx//32}.{cz//32}.mca'
                    if key not in names:
                        continue
                    if key not in cache:
                        cache[key]=z.read(key)
                    data=cache[key]
                    entry=4*((cx%32)+32*(cz%32))
                    sector=int.from_bytes(data[entry:entry+3],'big')
                    if not sector:
                        continue
                    offset=4096*sector
                    span=int.from_bytes(data[offset:offset+4],'big')
                    self.assertEqual(data[offset+4],2)
                    for (x,y,zz),material in parse_chunk(decompress(data[offset+5:offset+4+span]),cx,cz).items():
                        if material!='minecraft:air':
                            dry[x+16*cx,y,zz+16*cz]=material.removeprefix('minecraft:')
        self.assertEqual(prove(dry),self.rows())
        self.assertEqual(sum(DISTANCES),597)


if __name__=='__main__':
    unittest.main()
