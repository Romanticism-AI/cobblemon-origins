from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile
import json
import os

from compose_workshop_visual_trial import export


class WorkshopVisualTrial(TestCase):
    def test_fixed_order_and_seven_exact_items(self):
        expected=('ORIGINS_PRIVATE_STILLWING_PACK','ORIGINS_PRIVATE_REGIONAL_PACK',
                  'ORIGINS_PRIVATE_CISTERN_PACK','ORIGINS_PRIVATE_HARVEST_PACK','ORIGINS_PRIVATE_WORKSHOP_PACK')
        if not all(os.getenv(k) for k in expected):
            self.skipTest('exact private client pack artifacts needed')
        a,b,c,d,e=[Path(os.environ[k]) for k in expected]
        with TemporaryDirectory() as temp:
            p=Path(temp); one,two=p/'one.zip',p/'two.zip'
            report=export([a,b,c],d,e,one)
            export([a,b,c],d,e,two)
            self.assertEqual(one.read_bytes(),two.read_bytes())
            self.assertEqual({r['cmd'] for r in report['sevenItemVisualRoutes']},
                             {423211,423214,423231,423233,423241,423242,423243})
            self.assertFalse(report['enabledByDefault'] or report['minecraftClientRendered'])
            self.assertTrue(report['keptCisternFitting'])
            with ZipFile(one) as z:
                self.assertEqual(json.loads(z.read('pack.mcmeta'))['pack']['pack_format'],34)
                self.assertTrue(all(n.startswith('assets/') or n=='pack.mcmeta' for n in z.namelist()))
            with self.assertRaises(ValueError):export([b,a,c],d,e,p/'bad.zip')
            self.assertFalse((p/'bad.zip').exists())
