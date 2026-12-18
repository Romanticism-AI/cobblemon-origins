import json
from os import environ
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from redmantle_fan import build,read,REGION,REGION_SHAPE

class Redmantle(unittest.TestCase):
    def test_rejects_foreign_geometry_before_reading_mask_or_writing(self):
        with TemporaryDirectory() as folder:
            root=Path(folder)
            foreign=root/'foreign.zip'
            with ZipFile(foreign,'w') as z:z.writestr(REGION,b'not exact region')
            target=root/'new'
            with self.assertRaisesRegex(ValueError,'source bytes differ'):
                build(foreign,root/'mask',root/'route',target)
            self.assertFalse(target.exists())

    @unittest.skipUnless(all(environ.get(k) for k in
        ('ORIGINS_TWELVE_FIELDS','ORIGINS_MASKS','ORIGINS_QUARRY_DRIFTS')),
        'exact twelve-field private source, realm mask, and quarry route required')
    def test_same_additive_world_and_two_ecologically_distinct_dry_benches(self):
        with TemporaryDirectory() as folder:
            root=Path(folder)
            for output in ('one','two'):
                build(*(Path(environ[n]) for n in ('ORIGINS_TWELVE_FIELDS','ORIGINS_MASKS','ORIGINS_QUARRY_DRIFTS')),root/output)
            a,b=(root/d/'Redmantle-Fan-Private.zip' for d in ('one','two'))
            self.assertEqual(a.read_bytes(),b.read_bytes())
            with ZipFile(a) as z:
                self.assertEqual(set(z.namelist()),{REGION,'Redmantle-Fan-Proof.json'})
                r=json.loads(z.read('Redmantle-Fan-Proof.json'))
            self.assertEqual(r['candidateRegion'],'c4abc9fa89b244d207875fc26c643b383f8f71fd0030ea2f0d6d79048b76e084')
            self.assertEqual(r['newColumns'],10064)
            self.assertEqual(r['contiguousDryColumns'],10064)
            self.assertEqual(r['existingRoadEdges'],94)
            self.assertEqual(r['oldVoxelChanges'],0)
            self.assertEqual(r['protectedAshLeeColumns'],45)
            self.assertEqual(r['interiorSignedEdges'],[33,31,107,175])
            self.assertFalse(r['defaultActive'] or r['nativePlayTested'])
            lower,upper=(r['nativeFootAffordances'][name] for name in ('Quench Draw','Cinder Rib'))
            self.assertEqual(upper['feet'][1]-lower['feet'][1],19)
            self.assertEqual((len(lower['dryCells']),len(upper['dryCells'])),(9,9))
            self.assertFalse(lower['habitatOrNodeActive'] or upper['habitatOrNodeActive'])
            self.assertTrue(all(0<steps<120 for b in (lower,upper) for steps in b['northSouthRetreatEdges']))
            build(*(Path(environ[n]) for n in ('ORIGINS_TWELVE_FIELDS','ORIGINS_MASKS','ORIGINS_QUARRY_DRIFTS')),
                  root/'rev',refined=True)
            with ZipFile(a) as z:_,old=read(z.read(REGION),REGION_SHAPE)
            with ZipFile(root/'rev'/'Redmantle-Fan-Private.zip') as z:
                _,new=read(z.read(REGION),REGION_SHAPE)
                s=json.loads(z.read('Redmantle-Fan-Proof.json'))
            self.assertEqual(s['candidateRegion'],'f13c36d8354571895d72de8192b8c366e07ed354554e7670805c23e9d4dc063b')
            self.assertEqual(r['nativeFootAffordances'],s['nativeFootAffordances'])
            self.assertEqual({t[::2] for t in old},{t[::2] for t in new})
            changed={k for k,v in old.items() if new.get(k)!=v}
            self.assertEqual(changed,{tuple(p) for p in s['privateVisualRefinement']['draftSurfaceReplaced']})
            self.assertEqual(len(changed),4)
            self.assertFalse(old.keys()-new.keys())
            self.assertEqual(new.keys()-old.keys(),
                {tuple(p) for p in s['privateVisualRefinement']['newSculptedBlocks']})
            self.assertEqual(len(new)-len(old),30)
            self.assertEqual({p for p in (new.keys()-old.keys())|changed if new[p]=='dark_oak_planks'},
                             {(x,93,z) for x in (-1581,-1580) for z in range(1953,1956)})

if __name__=='__main__':
    unittest.main()
