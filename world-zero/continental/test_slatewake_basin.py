"""Independently inspect Slatewake geometry and the older Rimefold region."""
import json
import os
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zipfile import ZipFile

from slatewake_basin import NORTH, SOUTH, REGION, body, build, read


class SlatewakeQA(TestCase):
    def test_outline_is_irregular_and_not_a_giant_rectangle(self):
        area=body()
        x=[p[0] for p in area];z=[p[1] for p in area]
        self.assertGreater(len(area),48000)
        self.assertLess(len(area)/((max(x)-min(x)+1)*(max(z)-min(z)+1)),.77)
        self.assertNotEqual({a for a,c in area if c==-961},
                            {a for a,c in area if c==-820})
        self.assertEqual({(a//512,c//512) for a,c in area},{(-4,-2)})

    def test_tampered_parent_pack_is_never_used(self):
        with TemporaryDirectory() as directory:
            d=Path(directory)
            parent=d/'mutated-rimefold.zip'
            with ZipFile(parent,'x') as z:z.writestr(REGION,b'do not use')
            with self.assertRaisesRegex(ValueError,'source bytes differ'):
                build(parent,d/'no-mask',d/'no-output')
            self.assertFalse((d/'no-output').exists())

    def test_exact_private_region_preserves_rimefold_and_has_open_through_doors(self):
        parent=os.environ.get('ORIGINS_SLATEWAKE_PARENT')
        candidate=os.environ.get('ORIGINS_SLATEWAKE_CANDIDATE')
        if not all((parent,candidate)):self.skipTest('supply exact private geometry files')
        with ZipFile(parent) as z:old=z.read(REGION)
        with ZipFile(candidate) as z:
            raw=z.read(REGION)
            doc=json.loads(z.read('Slatewake-Basin-Proof.json'))
        self.assertEqual(sha256(raw).hexdigest(),doc['candidateRegion'])
        initial,old_blocks=read(old,True)
        expanded,after=read(raw,True)
        self.assertEqual(len({k for k,v in initial.items() if expanded[k]==v}),168)
        self.assertTrue(all(after.get(p)==m for p,m in old_blocks.items()))
        self.assertEqual(len(set(after)-set(old_blocks)),304037)
        north,south,low,high=doc['paths']
        self.assertEqual(north[0],list(NORTH))
        self.assertEqual(south[0],list(SOUTH))
        self.assertEqual([len(p)-1 for p in (north,south,low,high)],[51,44,368,540])
        for x,y,z in doc['surveyWatch']['doorways']:
            self.assertEqual(after[x,y-1,z],'stone_bricks')
            self.assertNotIn((x,y,z),after)
            self.assertNotIn((x,y+1,z),after)
            self.assertEqual(after[x,y+5,z],'polished_andesite')
            self.assertIn([x,y,z],high)
        self.assertNotIn(doc['surveyWatch']['doorways'][0],low)
