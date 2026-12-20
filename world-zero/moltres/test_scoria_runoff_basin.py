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


if __name__=='__main__':
    unittest.main()
