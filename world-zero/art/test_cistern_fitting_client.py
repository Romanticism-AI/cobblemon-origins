from hashlib import sha256
import json
import os
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from cistern_fitting_client import (BASE_PATH, BASE_REF, CMD, PREFIX, REF, ROOT,
                                   VANILLA, bind, encode, export, resource_path, select)

WORLD=Path(os.environ.get('ORIGINS_WORLD_ZERO',Path(__file__).resolve().parents[1]))


def row(n, model):
    return {'predicate': {'custom_model_data': n}, 'model': 'review:item/'+model}


class CisternPackTests(unittest.TestCase):
    def test_neighbor_routes_with_existing_rivet_and_later_alias(self):
        old=dict(VANILLA,overrides=[row(423242,'earlier'),row(423243,'rivet'),row(423246,'later')])
        new, extra=bind(old)
        self.assertEqual(extra,{})
        self.assertEqual([select(new,n) for n in (None,0,423242,423243,423244,423245,423246,429000)],
                         [None,None,'review:item/earlier','review:item/rivet',REF,
                          'review:item/rivet','review:item/later','review:item/later'])
        new,extra=bind(dict(VANILLA,overrides=[row(423245,'reset')]))
        self.assertEqual(select(new,423245),'review:item/reset')
        self.assertEqual(extra,{})

    def test_plain_preview_uses_exact_vanilla_fallback(self):
        new, extra=bind(VANILLA)
        self.assertEqual(extra,{BASE_PATH:VANILLA})
        self.assertEqual([select(new,n) for n in (None,423242,423243,423244,423245,423246)],
                         [None,None,None,REF,BASE_REF,BASE_REF])

    def test_reject_conflicting_alias_or_ambiguous_table(self):
        tests=[[row(CMD,'conflict')],
               [row(423243,'rivet'),row(423243,'other')],
               [row(423246,'later'),row(423243,'earlier')],
               [{'predicate':{'custom_model_data': 423243, 'pulling':1}, 'model':'review:item/other'}],
               [row(423243.5,'fractional')]]
        for entries in tests:
            with self.subTest(entries=entries), self.assertRaises(ValueError):
                bind(dict(VANILLA,overrides=entries))

    def test_packed_references_bytes_underlay_and_hash_guard(self):
        with tempfile.TemporaryDirectory() as location:
            p=Path(location)
            base=p/'source.zip'
            meta=b'{"pack":{"pack_format":34,"description":"Underlay"}}'
            rivet='assets/review/models/item/rivet.json'
            ref=b'{"parent":"minecraft:item/generated","textures":{"layer0":"minecraft:item/copper_ingot"}}'
            with ZipFile(base,'x') as z:
                z.writestr('pack.mcmeta',meta)
                z.writestr(ROOT,encode(dict(VANILLA,overrides=[row(423243,'rivet')])))
                z.writestr(rivet,ref)
            with self.assertRaises(ValueError):
                export(WORLD,p/'blocked.zip',base,'0'*64)
            self.assertFalse((p/'blocked.zip').exists())
            sha=sha256(base.read_bytes()).hexdigest()
            a,b=p/'a.zip',p/'b.zip'
            export(WORLD,a,base,sha)
            export(WORLD,b,base,sha)
            self.assertEqual(a.read_bytes(),b.read_bytes())
            with ZipFile(a) as z:
                self.assertIsNone(z.testzip())
                self.assertEqual(z.read('pack.mcmeta'),meta)
                self.assertEqual(z.read(rivet),ref)
                override=json.loads(z.read(ROOT))
                actual=select(override,CMD)
                self.assertEqual(actual,REF)
                self.assertEqual(select(override,423243),'review:item/rivet')
                self.assertEqual(select(override,423245),'review:item/rivet')
                for loc in (actual,actual+'_icon'):
                    model=json.loads(z.read(resource_path(loc,'models','.json')))
                    for tex in model['textures'].values():
                        self.assertIn(resource_path(tex,'textures','.png'),z.namelist())
                self.assertFalse(any(n.endswith('.bbmodel') or n.startswith('data/') for n in z.namelist()))
                self.assertEqual(len([n for n in z.namelist() if n.startswith(PREFIX)]),4)
