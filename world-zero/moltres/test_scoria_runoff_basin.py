import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scoria_runoff_basin import make


class ScoriaRunoff(unittest.TestCase):
    def test_wrong_archive_does_not_create_terrain(self):
        with TemporaryDirectory() as scratch:
            p=Path(scratch)/'wrong'
            p.write_bytes(b'not a reviewed world')
            with self.assertRaises(ValueError):
                make(p,p,p,p)

    @unittest.skipUnless(os.environ.get('ORIGINS_EVIDENCE_ROOT'),'exact canonical Moltres evidence root')
    def test_broad_volcanic_basin_with_independent_dry_retreats(self):
        p=Path(os.environ['ORIGINS_EVIDENCE_ROOT'])
        _,proof,heights,_,_=make(p/'ORIGINS-Continental-Geometry.zip',p/'continent/Continental-Masks.json.gz',
                                p/'macro/emberwell-cinderline/ashford-corridor-proof.json',p/'fields/Scoria-Foothills-Proof.json')
        self.assertEqual(len(heights),92616)
        self.assertEqual(proof['reachable_surface_columns'],92276)
        self.assertEqual(proof['signed_route_stances_preserved'],1428)
        self.assertEqual(proof['old_occupied_columns_edited'],0)
        routes=proof['retreats']
        self.assertEqual((routes['scoria_steps'],routes['ashford_steps'],routes['shared_feet']),(826,366,1))
        self.assertEqual(routes['existing_ashford_edges_to_quarry_apron'],1224)
        self.assertFalse(proof['activation_authorized'] or proof['resource_nodes'] or proof['spawns'] or proof['fluids'])

    @unittest.skipUnless(os.environ.get('ORIGINS_SCORIA_V1') and os.environ.get('ORIGINS_SCORIA_V2'),
                         'exact V1 and V2 generated terrain required')
    def test_material_variant_preserves_every_solid_and_old_route(self):
        import json
        from zipfile import ZipFile
        from scoria_runoff_basin import NAMES,read_region
        with ZipFile(os.environ['ORIGINS_SCORIA_V1']) as z1, ZipFile(os.environ['ORIGINS_SCORIA_V2']) as z2:
            p1=json.loads(z1.read('Scoria-Runoff-Basin-Proof.json'))
            p2=json.loads(z2.read('Scoria-Runoff-Basin-Proof.json'))
            self.assertEqual(p1['retreats'],p2['retreats'])
            self.assertEqual(p1['signed_route_stances_preserved'],p2['signed_route_stances_preserved'])
            self.assertEqual(p2['surface_variant'],'erosional-strata-v2')
            self.assertLess(p2['surface_material_distribution']['terracotta'],p1['landforms']['oxidized outwash']*.55)
            for i,n in enumerate(NAMES):
                a=read_region(z1.read(n),i-3,1)
                b=read_region(z2.read(n),i-3,1)
                self.assertEqual(a.keys(),b.keys())
                self.assertEqual({p for p,v in a.items() if v.startswith('spruce_')},
                                 {p for p,v in b.items() if v.startswith('spruce_')})
                self.assertNotEqual(a,b)


if __name__=='__main__':
    unittest.main()
