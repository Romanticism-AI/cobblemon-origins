import io
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
import zipfile

import signature_art_preview as preview


@unittest.skipUnless(all(os.getenv(k) for k in ('ORIGINS_ART_REGISTRY','ORIGINS_ART_CLIENT','ORIGINS_ART_REVIEWS')),
                     'exact artifact replay inputs required')
class PreviewTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry, cls.client, cls.reviews = (
            Path(os.environ[k]) for k in ('ORIGINS_ART_REGISTRY','ORIGINS_ART_CLIENT','ORIGINS_ART_REVIEWS'))

    def test_source_replay_exact_scope(self):
        data = preview.build(self.registry,self.client,self.reviews)
        self.assertEqual(preview.digest(data),'8e231b4175399efb5a4fa699951bea9550bcd1c9668a9ad35fdc5619430b2690')
        with zipfile.ZipFile(io.BytesIO(data)) as pack:
            self.assertIsNone(pack.testzip())
            self.assertEqual([k for k in pack.namelist() if k.startswith('assets/minecraft/')],[preview.STOCK])
            self.assertEqual(len(pack.namelist()),32)
            self.assertTrue(all(k.startswith('assets/') or k in {'pack.mcmeta','Proof.json'} for k in pack.namelist()))
            proof=json.loads(pack.read('Proof.json'))
            self.assertEqual(proof['coverage'],{'boundDesigns':7,'unboundResolvedDesigns':95,'unresolvedNamedDesigns':4})
            self.assertFalse(proof['gameIssued'] or proof['canEquip'])
            rows=json.loads(pack.read(preview.STOCK))['overrides']
            for n,row in enumerate(proof['bindings']):
                self.assertEqual(rows[2*n],{'predicate':{'custom_model_data':row['modelId']},'model':row['model']})
                self.assertEqual(rows[2*n+1],{'predicate':{'custom_model_data':row['modelId']+1},'model':preview.FALLBACK})
                for name,sha in row['exactArt'].items():
                    self.assertEqual(preview.digest(pack.read(name)),sha)
            with zipfile.ZipFile(self.client) as stock:
                self.assertEqual(pack.read(preview.asset_path(preview.FALLBACK)),stock.read(preview.STOCK))

    def test_changed_registry_is_never_accepted(self):
        data=json.loads(self.registry.read_bytes())
        row=next(r for r in data['descriptors'] if r['label']=='Rift Scepter')
        row['slot']='shield'
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'tampered.json'
            path.write_bytes(preview.encode(data))
            with self.assertRaisesRegex(ValueError,'exact OFF registry'):
                preview.build(path,self.client,self.reviews)

    def test_changed_or_missing_art_is_not_replaced(self):
        pins=json.loads(preview.PIN.read_bytes())
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for name in pins:
                folder=name.lower().replace(' ','-')+'-java-review'
                shutil.copytree(self.reviews/folder,root/folder)
            path=next((root/'rift-scepter-java-review').glob('assets/*/models/item/*.json'))
            path.write_bytes(path.read_bytes()+b' ')
            with self.assertRaisesRegex(ValueError,'art bytes differ'):
                preview.build(self.registry,self.client,root)
            path.unlink()
            with self.assertRaises(FileNotFoundError):
                preview.build(self.registry,self.client,root)
