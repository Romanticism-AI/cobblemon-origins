from io import BytesIO
import json,os,unittest
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from PIL import Image
from bind_canonical_workshop_art import model,tex,carrier,select,inspect,CAKE,MORAINE,TIMBER,TOOLS,archive
class OptionalCanonicalArt(unittest.TestCase):
    @unittest.skipUnless(os.environ.get('ORIGINS_ART_OUT') or os.environ.get('ORIGINS_EXACT_VISUAL_BASE'),
                         'set both exact workshop visual fixture paths for the route test')
    def test_exact_bound_art_and_untouched_models(self):
        out=Path(os.environ['ORIGINS_ART_OUT'])
        proof=json.loads((out/'Canonical-Workshop-Art-Proof.json').read_bytes())
        p=out/'ORIGINS-Optional-Canonical-Workshop-Art-Java-1.21.1.zip';raw=p.read_bytes()
        self.assertEqual(proof['packSHA256'],sha256(raw).hexdigest())
        self.assertFalse(proof['clientRendered']);self.assertTrue(proof['privatePackNotMounted'])
        with ZipFile(p) as z, ZipFile(os.environ['ORIGINS_EXACT_VISUAL_BASE']) as old:
            self.assertEqual(z.testzip(),None)
            self.assertEqual({k for k in old.namelist() if old.read(k)!=z.read(k)},{tex(TIMBER[3])})
            self.assertNotIn('data/',z.namelist())
            base=list(TOOLS.values())+[MORAINE,TIMBER,CAKE]
            self.assertEqual(len(proof['visualRoutes']),len(base))
            for label,b,c,ref,_ in base:
                root=json.loads(z.read(carrier(b)));rule=json.loads(z.read(model(ref)))
                self.assertEqual(select(root,c),ref)
                self.assertNotEqual(select(root,c-1),ref)
                self.assertNotEqual(select(root,c+1),ref)
                self.assertIsNone(select(root,None))
                self.assertEqual(len(inspect(root)),2)
                if label in (CAKE[0],TIMBER[0]):
                    self.assertEqual(rule['textures']['layer0'],ref)
                    self.assertEqual(Image.open(BytesIO(z.read(tex(ref)))).size,(16,16))
                else:self.assertGreater(len(rule['elements']),6)
            self.assertEqual(archive({m:z.read(m) for m in z.namelist()}),raw)
    def test_refuse_unmodeled_selector_shapes(self):
        r=lambda n:{'model':'foreign:item/ambiguous','predicate':{'custom_model_data':n}}
        for values in ([r(423215),r(423215)],[r(10),r(5)],[r(423245.1)],
                       [{'model':'foreign:item/composite','predicate':{'custom_model_data':423245,'pulling':1}}]):
            with self.assertRaises(ValueError):inspect({'overrides':values})
