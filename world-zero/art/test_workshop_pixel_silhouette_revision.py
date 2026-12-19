import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from pixel_studio_actions import ACTION_STUDIES
from pixel_studio_archival_gear import ARCHIVAL_GEAR
from pixel_studio_components import COMPONENT_STUDIES
from pixel_studio_equipment import STUDIES as BOND_STUDIES
from pixel_studio_seed import STUDIES, glyph, opaque_components
from pixel_studio_workshop_revision import ALTERNATIVES, SEPARATE_MASSES, SOURCE_IDENTITIES, render


class WorkshopRevisions(unittest.TestCase):
    def test_changed_literal_shapes_with_no_new_identity(self):
        before = {r[0]: (r[1], glyph(r[2],r[3])) for r in (*COMPONENT_STUDIES,*STUDIES,*ARCHIVAL_GEAR,*BOND_STUDIES,*ACTION_STUDIES)}
        self.assertEqual({r[0] for r in ALTERNATIVES},{'blackglass_rivet','reedlock_poultice','frostpine_timber','stillwing_repair_kit','thermal_mantle','trail_cake','ribshell_buckler','lullaby_microphone','wickglass_lantern','stormfern_wrap','wickglass_lantern_clear_loop','stillwing_repair_kit_split_stow','stillwing_repair_kit_open_caddy','stillwing_repair_kit_box_spanner','loom_bow_pull2','stonefist_gauntlets_split_pair','harmony_ribbon_straight_tail','stonefist_gauntlets_thumb','reedlock_poultice_folded_compress','stormfern_wrap_short_roll','harmony_ribbon_compact_drape','lullaby_microphone_frontal_mesh','rift_ring_oval','thermal_mantle_shoulderfall'})
        for key, label, grid, palette in ALTERNATIVES:
            with self.subTest(key=key):
                source_key=SOURCE_IDENTITIES.get(key,key)
                self.assertTrue(label.startswith(before[source_key][0]))
                self.assertEqual(len(grid),16)
                self.assertEqual({len(row) for row in grid},{16})
                new = glyph(tuple((0,y,r) for y,r in enumerate(grid) if r != '.'*16),palette)
                pieces=opaque_components(new)
                self.assertEqual(len(pieces),2 if key in SEPARATE_MASSES else 1)
                self.assertNotEqual(new.getchannel('A').tobytes(),before[source_key][1].getchannel('A').tobytes())
                self.assertEqual(set(new.getchannel('A').tobytes()),{0,255})
                x,y,r,b = new.getbbox()
                self.assertGreaterEqual(min(x,y),1)
                self.assertLessEqual(max(r,b),15)

    def test_board_and_illustrations_only(self):
        source = os.environ.get('ORIGINS_ART_OFFICIAL_TEXTURES')
        if not source:
            self.skipTest('pinned official Java 1.21.1 reference archive not supplied')
        with TemporaryDirectory() as work:
            out=Path(work)/'proof'
            render(Path(source),out)
            self.assertEqual({p.name for p in out.iterdir()},
                             {key+'_16.png' for key,*_ in ALTERNATIVES}|{'Workshop-Silhouette-Revisions.png'})
            for filename in ('blackglass_rivet_16.png','reedlock_poultice_16.png'):
                with Image.open(out/filename) as img:
                    self.assertEqual((img.mode,img.size),('RGBA',(16,16)))


if __name__ == '__main__':
    unittest.main()
