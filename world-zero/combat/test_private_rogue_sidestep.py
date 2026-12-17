from pathlib import Path
from tempfile import TemporaryDirectory
import math
import os
import unittest

from private_rogue_sidestep import (
    CENTER, COOLDOWN, DIRECTIONS, NS, PLAYER_HALF_WIDTH, SAMPLE_SPACING,
    START_RADIUS, STEP, SWEPT_HALF_WIDTH, build,
)


class Sidestep(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.proof = Path(os.environ['ORIGINS_ARRIVAL_PROOF'])
        cls.files = build(cls.proof)

    def f(self,p):
        return self.files[f'data/{NS}/function/{p}.mcfunction']

    def test_exact_closed_court_and_fresh_canonical_rogue(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'changed.json'
            p.write_bytes(self.proof.read_bytes()+b' ')
            with self.assertRaisesRegex(ValueError,'exact reviewed'):
                build(p)
        self.assertIn('pad/articuno',self.f('operator/arm'))
        self.assertIn('#armed owst_gate 0',self.f('load'))
        self.assertIn('#armed owst_gate 0',self.f('operator/disarm'))
        for proof in ('eligible/starter_slot_1','owpa_home=1','owz_realm=1','owz_entry_safe=0',
                      'minecraft:overworld','gamemode=adventure','OnGround:1b','DeathTime:0s',
                      'distance=..0.12'):
            self.assertIn(proof,self.f('scope'))
        for side in DIRECTIONS:
            cast=self.f('cast/'+side)
            self.assertLess(cast.index(':scope'),cast.index('owzp_class matches 2'))
            self.assertLess(cast.index('owzp_class matches 2'),cast.index('run teleport'))

    def test_swept_boxes_cover_interpolated_player_and_fit_exact_support(self):
        self.assertGreaterEqual(SWEPT_HALF_WIDTH,PLAYER_HALF_WIDTH+SAMPLE_SPACING/2)
        self.assertLess(START_RADIUS+STEP+SWEPT_HALF_WIDTH,1.5)
        ox,_,oz=CENTER
        for dx,dz in ((START_RADIUS,0),(-START_RADIUS,0),(0,START_RADIUS),(0,-START_RADIUS)):
            for degree in range(0,360,3):
                ax,az=(math.cos(math.radians(degree)),math.sin(math.radians(degree)))
                for k in range(0,17):
                    step=k/16
                    sample=round(step/SAMPLE_SPACING)*SAMPLE_SPACING
                    self.assertLessEqual(abs((step-sample)*ax)+PLAYER_HALF_WIDTH,SWEPT_HALF_WIDTH)
                    self.assertLessEqual(abs((step-sample)*az)+PLAYER_HALF_WIDTH,SWEPT_HALF_WIDTH)
                    for px in (-SWEPT_HALF_WIDTH,SWEPT_HALF_WIDTH):
                        for pz in (-SWEPT_HALF_WIDTH,SWEPT_HALF_WIDTH):
                            self.assertIn(math.floor(ox+dx+sample*ax+px),(-1177,-1176,-1175))
                            self.assertIn(math.floor(oz+dz+sample*az+pz),(-503,-502,-501))

    def test_each_generated_path_checks_full_columns_and_only_success_spends(self):
        self.assertEqual(self.f('body').count(NS+':column'),5)
        for proof in ('loaded ~ ~ ~','block ~ ~-0.1 ~ minecraft:polished_andesite',
                      'block ~ ~ ~ minecraft:air','block ~ ~1 ~ minecraft:air',
                      'block ~ ~1.8 ~ minecraft:air'):
            self.assertIn(proof,self.f('column'))
        for side,sign in DIRECTIONS.items():
            path=self.f('path/'+side)
            self.assertEqual(path.count(NS+':body'),9)
            for n in range(9):
                self.assertIn(f'positioned ^{n*sign*SAMPLE_SPACING:g} ^ ^ unless function {NS}:body',path)
            cast=self.f('cast/'+side)
            for a,b in [('owst_cd matches 0',':path/'+side),(':path/'+side,'run teleport'),
                        ('run teleport','owst_move matches 1'),('owst_move matches 1',f'owst_cd {COOLDOWN}')]:
                self.assertLess(cast.index(a),cast.index(b))
            self.assertIn('set @s owst_hundredths 100',cast)
        all_commands=''.join(self.files.values())
        self.assertNotRegex(all_commands,r'(damage @|effect give|kill @| give @|experience |owzp_xp|'
                                         r'owad_|owrg_|spawnpokemon|advancement grant| tag @|setblock )')


if __name__=='__main__':
    unittest.main()
