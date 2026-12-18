from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import os
import unittest

from pixel_studio_equipment import STUDIES as EQUIPMENT
from pixel_studio_actions import ACTION_STUDIES, ACTION_SOURCE
from pixel_studio_archival_gear import ARCHIVAL_GEAR,ARCHIVAL_GEAR_CODES
from pixel_studio_consumables import CONSUMABLE_STUDIES, ARCHIVED_IDENTITIES
from pixel_studio_components import COMPONENT_STUDIES
from pixel_studio_drops import DROP_STUDIES, DROP_PROVENANCE
from pixel_studio_tools_specimens import DAILY_STUDIES, TOOL_STUDIES, PROVENANCE
from pixel_studio_materials import MATERIAL_STUDIES
from pixel_studio_prep import PREP_STUDIES,PREP_ARCHIVE,PAIRS
from pixel_studio_seed import connected, glyph, opaque_components
from swap_native_inventory_studies import ROUTES, EXTRA_ROUTES, bake


class NativePixelExpansion(unittest.TestCase):
    def test_new_weapon_and_material_icons_are_opaque_intentional_clusters(self):
        for name,_,rows,palette,_ in (*EQUIPMENT,*MATERIAL_STUDIES,*COMPONENT_STUDIES,*DROP_STUDIES,
                                      *DAILY_STUDIES,*TOOL_STUDIES,*ACTION_STUDIES,*CONSUMABLE_STUDIES,
                                      *PREP_STUDIES):
            with self.subTest(item=name):
                im=glyph(rows,palette)
                if name=='rift_scepter':
                    self.assertEqual(len(opaque_components(im)),2)
                    self.assertEqual(min(opaque_components(im)),8)
                else:
                    self.assertTrue(connected(im,allow_diagonal=name=='windfeather_bow_pull2'))
                self.assertEqual(set(im.getchannel('A').tobytes()),{0,255})
                self.assertEqual(len({c for _,c in im.getcolors() if c[3]}),len(palette))
        self.assertEqual({n for n,*_ in DROP_STUDIES},set(DROP_PROVENANCE))
        self.assertTrue({n for n,*_ in DROP_STUDIES}.isdisjoint(n for n,*_ in ROUTES+EXTRA_ROUTES))
        self.assertEqual({n for n,*_ in (*TOOL_STUDIES,*DAILY_STUDIES)},set(PROVENANCE))
        self.assertTrue(set(PROVENANCE).isdisjoint(n for n,*_ in ROUTES+EXTRA_ROUTES))
        self.assertEqual({n for n,*_ in ACTION_STUDIES},set(ACTION_SOURCE))

    def test_stonefist_blind_read_edition_stays_source_only(self):
        rows, palette = next((r,c) for name,_,r,c,_ in EQUIPMENT if name=='stonefist_gauntlets')
        icon = glyph(rows,palette)
        self.assertEqual(icon.getbbox(),(2,2,13,14))
        self.assertEqual(sha256(icon.tobytes()).hexdigest(),
                         '0540d46e1f3e17ab855440a4d1a4c9ecdb944f1a988a9de811724d98d97d1018')
        self.assertNotIn(423200,{cmd for _,_,cmd,_ in ROUTES+EXTRA_ROUTES})

    def test_workshop_raw_and_finished_pairs_change_shape_before_color(self):
        masks={n:glyph(rows,palette).getchannel('A').tobytes() for n,_,rows,palette,_ in PREP_STUDIES}
        self.assertEqual(set(PREP_ARCHIVE),set(masks))
        self.assertTrue(set(PREP_ARCHIVE.values()).isdisjoint(n for _,_,n,_ in ROUTES+EXTRA_ROUTES))
        for a,b in PAIRS:
            self.assertGreater(sum(bool(m)!=bool(n) for m,n in zip(masks[a],masks[b])),25)
        self.assertEqual({n for n,*_ in CONSUMABLE_STUDIES},set(ARCHIVED_IDENTITIES))
        self.assertTrue(set(ARCHIVED_IDENTITIES.values()).isdisjoint(code for _,_,code,_ in ROUTES+EXTRA_ROUTES))

    def test_archery_draw_visibly_changes_silhouette_not_just_color(self):
        posed={n:glyph(r,c) for n,_,r,c,_ in ACTION_STUDIES}
        mid=lambda n:[x for x in range(16) if posed[n].getpixel((x,7))[3]]
        idle,full=mid('windfeather_bow'),mid('windfeather_bow_pull2')
        self.assertEqual((idle[0],full[0]),(5,3))
        self.assertGreater(full[1]-full[0],idle[1]-idle[0])
        self.assertEqual(posed['windfeather_bow'].getbbox()[1::2],posed['windfeather_bow_pull2'].getbbox()[1::2])

    def test_archived_loom_endpoints_change_silk_and_limb_span_without_routing(self):
        posed={n:glyph(r,c) for n,_,r,c,_ in ACTION_STUDIES}
        idle,drawn=(posed[k] for k in ('loom_bow','loom_bow_pull2'))
        self.assertEqual(sum(a!=b for a,b in zip(idle.getchannel('A').tobytes(),
                                                drawn.getchannel('A').tobytes())),56)
        self.assertGreater(idle.getbbox()[3]-idle.getbbox()[1],drawn.getbbox()[3]-drawn.getbbox()[1])
        self.assertIn('421807',ACTION_SOURCE['loom_bow'])
        self.assertNotIn(421807,{v for _,_,v,_ in ROUTES+EXTRA_ROUTES})

    def test_archived_paired_boots_deliberately_have_two_not_one_connected_mass(self):
        for name,_,rows,palette,_ in ARCHIVAL_GEAR:
            with self.subTest(item=name):
                im=glyph(rows,palette)
                self.assertEqual(len(opaque_components(im)),2 if name=='wading_boots' else 1)
        self.assertEqual({n for n,*_ in ARCHIVAL_GEAR},set(ARCHIVAL_GEAR_CODES))
        self.assertTrue(set(ARCHIVAL_GEAR_CODES.values()).isdisjoint(n for _,_,n,_ in ROUTES+EXTRA_ROUTES))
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
