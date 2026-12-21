import json,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from review import export,exact_canonical_source
HERE=Path(__file__).parent
class RegionalArt(unittest.TestCase):
 def test_all_existing_identities_no_cmd(self):
    with TemporaryDirectory() as t:
        out=Path(t)/'review';export(HERE/'manual.json',out)
        p=json.loads((out/'Proof.json').read_text())
        self.assertEqual(len(list(out.glob('*.png'))),6)
        self.assertFalse(p['shaderOrModelDataAssigned'])
        self.assertTrue(all(x['visualHold'] and not x['mountAuthorized'] and not x['modelAssignmentAllowed'] for x in p['items']))
 def test_tamper(self):
    for mutate in (lambda v:v.update(unbound=False),lambda v:v['studies'][0].update(name='Mystery Oil'),lambda v:v['studies'][0]['proof'].update(rgbaSHA256='0'*64)):
        with TemporaryDirectory() as t:
            path=Path(t)/'source.json';v=json.loads((HERE/'manual.json').read_text());mutate(v);path.write_text(json.dumps(v))
            with self.assertRaises(ValueError):export(path,Path(t)/'out')
if __name__=='__main__':unittest.main()
