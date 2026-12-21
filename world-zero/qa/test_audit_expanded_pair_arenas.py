"""The result must retain its reviewed manifest SHA, not a last voxel literal."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,main
from unittest.mock import patch
from zipfile import ZipFile
from hashlib import sha256
import json
import audit_expanded_pair_arenas as a
class Contract(TestCase):
    def test_manifest_receipt_not_last_material(self):
        with TemporaryDirectory() as d:
            root=Path(d);world=root/'w.zip';manifest=root/'m.json'
            raw=b'fixture';rows=[{'site':site,'region':'r.0.0.mca','regionSha256':sha256(raw).hexdigest(),
                                 'witnesses':[[0,1,0,'minecraft:air']]} for site in sorted(a.SITES)]
            manifest.write_text(json.dumps({'rows':rows}))
            with ZipFile(world,'w') as z:z.writestr('region/r.0.0.mca',raw)
            rev='ashford-cave-final-v1'
            with patch.object(a,'digest',side_effect=lambda p:a.PIN if p==manifest else a.CANDIDATES[rev]),patch.object(a,'reader',return_value=lambda p:'minecraft:air'):
                result=a.audit(world,manifest,rev)
            self.assertEqual(result['manifest'],a.PIN);self.assertTrue(result['allWitnessesExact'])
    def test_comparison_scope_is_not_generic(self):
        with self.assertRaises(ValueError):a.audit(Path('unused'),Path('unused'),'ashford-cave-final-v3','v3-physical-comparison')
if __name__=='__main__':main()
