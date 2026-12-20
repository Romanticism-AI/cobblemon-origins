from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from unittest import TestCase,main
import json

from compose_realm_accesses import manifest,check,digest

class RealmAccessArchive(TestCase):
    def test_strict_manifest(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/'proof.zip'
            raw=b'example-native-header'
            name='region/r.0.0.mca'
            good={'regions':{name:{'sha256':digest(raw),'chunks':1,'dry_blocks':12}},'terrain_chunks':1,'dry_blocks':12}
            def write(doc, payload=raw, extra=False):
                with ZipFile(p,'w') as z:
                    z.writestr(name,payload)
                    z.writestr('geometry-receipt.json',json.dumps(doc))
                    if extra:z.writestr('region/r.1.0.mca',raw)
            write(good)
            with ZipFile(p) as z:self.assertEqual(manifest(z),good)
            check(p,digest(p.read_bytes()))
            with self.assertRaises(ValueError):check(p,'0'*64)
            for doc,payload,extra in [(good,b'alt',False),(good,raw,True),(dict(good,dry_blocks=13),raw,False),(dict(good,terrain_chunks=2),raw,False)]:
                write(doc,payload,extra)
                with ZipFile(p) as z,self.assertRaises(ValueError):manifest(z)

if __name__=='__main__':main()
