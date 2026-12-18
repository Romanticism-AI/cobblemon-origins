from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import os
import unittest

from pixel_studio_equipment import STUDIES as EQUIPMENT
from pixel_studio_components import COMPONENT_STUDIES
from pixel_studio_drops import DROP_STUDIES, DROP_PROVENANCE
from pixel_studio_materials import MATERIAL_STUDIES
from pixel_studio_seed import connected, glyph
from swap_native_inventory_studies import ROUTES, EXTRA_ROUTES, bake


class NativePixelExpansion(unittest.TestCase):
    def test_new_weapon_and_material_icons_are_opaque_intentional_clusters(self):
        for name,_,rows,palette,_ in (*EQUIPMENT,*MATERIAL_STUDIES,*COMPONENT_STUDIES,*DROP_STUDIES):
            with self.subTest(item=name):
                im=glyph(rows,palette)
                self.assertTrue(connected(im))
                self.assertEqual(set(im.getchannel('A').tobytes()),{0,255})
                self.assertEqual(len({c for _,c in im.getcolors() if c[3]}),len(palette))
        self.assertEqual({n for n,*_ in DROP_STUDIES},set(DROP_PROVENANCE))
        self.assertTrue({n for n,*_ in DROP_STUDIES}.isdisjoint(n for n,*_ in ROUTES+EXTRA_ROUTES))

    def test_reject_foreign_pack_without_creating_mountable_output(self):
        with TemporaryDirectory() as p:
            root=Path(p)
            fake=root/'wrong.zip'
            with ZipFile(fake,'w') as z:z.writestr('pack.mcmeta','{}')
            with self.assertRaisesRegex(ValueError,'exact prior optional'):
                bake(fake,root/'unexpected')
            self.assertFalse((root/'unexpected').exists())

    @unittest.skipUnless(os.environ.get('ORIGINS_PIXEL_ROUTE_BASE'),'exact optional base pack not mounted')
    def test_optional_pack_changes_only_five_flat_pngs_and_label(self):
        with TemporaryDirectory() as p:
            root=Path(p)
            old=Path(os.environ['ORIGINS_PIXEL_ROUTE_BASE'])
            proof=bake(old,root/'a')
            self.assertEqual(proof,bake(old,root/'b'))
            self.assertEqual(len(proof['flatTextureOnlyRoutes']),len(ROUTES))
            self.assertFalse(proof['heldModelFilesChanged'] or proof['canonicalSelectorsChanged'])
            self.assertFalse(proof['clientRendered'] or proof['mounted'])
            name='ORIGINS-Optional-Native-Pixel-Workshop-1.21.1.zip'
            self.assertEqual((root/'a'/name).read_bytes(),(root/'b'/name).read_bytes())
            with ZipFile(old) as before, ZipFile(root/'a'/name) as after:
                self.assertEqual(before.namelist(),after.namelist())
                changed={k for k in before.namelist() if before.read(k)!=after.read(k)}
                self.assertEqual(changed,{'pack.mcmeta',*[r['texturePath'] for r in proof['flatTextureOnlyRoutes']]})
                self.assertFalse(any('/models/' in k or k.startswith('data/') for k in changed))
            with_components=bake(old,root/'c',components=True)
            self.assertEqual(len(with_components['flatTextureOnlyRoutes']),len(ROUTES+EXTRA_ROUTES))
            model_members={r['texturePath'] for r in with_components['flatTextureOnlyRoutes']}
            self.assertFalse(any('stillwing_repair_kit' in p for p in model_members))
            self.assertFalse(with_components['heldModelFilesChanged'])
            with ZipFile(old) as before, ZipFile(root/'c'/'ORIGINS-Optional-Native-Pixel-Workshop-Components-1.21.1.zip') as after:
                self.assertEqual(before.namelist(),after.namelist())
                self.assertEqual({k for k in before.namelist() if before.read(k)!=after.read(k)},
                                 model_members|{'pack.mcmeta'})


if __name__=='__main__':
    unittest.main()
