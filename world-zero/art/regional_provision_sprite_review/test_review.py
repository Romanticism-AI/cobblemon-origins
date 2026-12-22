from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from PIL import Image

import export as r


class Review(unittest.TestCase):
    def test_exact_ids_and_off_scope(self):
        cmds=r.read_sources();r.check_identities(cmds)
        self.assertEqual(sum(map(len,cmds.values())),13)
        self.assertIn('eat_seconds:1.6f',cmds['rushwater_trail_ration'][1])
        self.assertIn('nutrition:3,saturation:1.4f',cmds['cinder_cap_crumble'][2])
        self.assertIn('max_stack_size=1',cmds['meltwater_lantern_salve'][0])
        bad=dict(cmds);bad['sootcap']=list(cmds['sootcap']);bad['sootcap'][1]=bad['sootcap'][1].replace('quality:2','quality:3')
        with self.assertRaisesRegex(ValueError,'source marker changed'):
            r.check_identities(bad)
        bad=dict(cmds);bad['blackglass_survey_chalk']=[cmds['blackglass_survey_chalk'][0].replace('minecraft:paper','minecraft:stick')]
        with self.assertRaisesRegex(ValueError,'source carrier changed'):
            r.check_identities(bad)
        bad=dict(cmds);bad['sootcap']=[x.replace('custom_name=','custom_model_data=123,custom_name=') for x in cmds['sootcap']]
        with self.assertRaisesRegex(ValueError,'unexpected CMD'):
            r.check_identities(bad)

    def test_manual_literal_and_alpha(self):
        studies=json.loads((r.HERE/'manual.json').read_text())['studies']
        self.assertEqual(len(studies),6)
        digests=set()
        for s in studies:
            im=r.artwork(s)
            self.assertEqual(im.size,(16,16))
            self.assertTrue(set(im.getchannel('A').getdata())<={0,255})
            self.assertTrue(all(v==0 for v in (im.getpixel((x,0))[3] for x in range(16))))
            self.assertTrue(all(v==0 for v in (im.getpixel((x,15))[3] for x in range(16))))
            digests.add(sha256(im.tobytes()).hexdigest())
        self.assertEqual(len(digests),6)
        bad=dict(studies[0]);bad['runs']=[[0,1,'ooo']]
        with self.assertRaises(ValueError):r.artwork(bad)

    def test_bogus_client_refusal(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'fake.jar';p.write_bytes(b'not an exact official client')
            with self.assertRaisesRegex(ValueError,'not exact stock'):
                r.stock_art(p)

    @unittest.skipUnless(os.environ.get('ORIGINS_STOCK_CLIENT'),'exact stock client path required')
    def test_deterministic_original_only_export(self):
        client=Path(os.environ['ORIGINS_STOCK_CLIENT'])
        with tempfile.TemporaryDirectory() as t:
            out=Path(t);a=out/'a.zip';b=out/'b.zip';p=out/'a.png';q=out/'b.png'
            report=r.export(client,a,p);r.export(client,b,q)
            self.assertEqual(a.read_bytes(),b.read_bytes());self.assertEqual(p.read_bytes(),q.read_bytes())
            self.assertEqual(report['nativeMarkerVariants'],13)
            self.assertFalse(report['customModelDataAllocated'])
            self.assertFalse(report['issuedOrMounted'])
            with ZipFile(a) as z:
                files=set(z.namelist());self.assertEqual(files,
                  {'Review-Only.json','Editable-Pixel-Rows.json'}|{f'Sprites16/{k}.png' for k in r.IDENTITIES})
                for key,item in report['items'].items():
                    raw=z.read('Sprites16/'+key+'.png')
                    self.assertEqual(sha256(raw).hexdigest(),item['candidateSHA256'])
                    self.assertIsNone(item['customModelData'])
                    self.assertEqual(Image.open(BytesIO(raw)).size,(16,16))
            with self.assertRaisesRegex(ValueError,'refuse overwrite'):
                r.export(client,a,p)


if __name__=='__main__':unittest.main()
