"""Geometry tests on the exact archived Zapdos capstone. No native launch."""
from pathlib import Path
import os
import unittest
from zipfile import ZipFile

from thunderhead_split_crown import ANCHORS,HOST,REGION,NATIVE,RC,check,monument,pinned,read


@unittest.skipUnless(os.getenv('THUNDERHEAD_NATIVE_TEST'), 'Needs the exact archived capstone')
class NativeThunderhead(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b=Path(os.environ['THUNDERHEAD_NATIVE_TEST'])
        archive=b/'ORIGINS-Late-Three-Realm-Review-DO-NOT-INSTALL.zip'
        pinned(archive.read_bytes(),HOST)
        with ZipFile(archive) as z:_,cls.before=read(pinned(z.read(REGION),NATIVE),RC)
        cls.art=monument(cls.before)
        cls.owned={k[::2] for k in cls.before}

    def test_exact_roles_and_blocked_return(self):
        p=check(self.before,self.art,self.owned)
        self.assertEqual([62,29,82],p['signedSamples'])
        self.assertEqual(66,p['gateBlockedDryReturn'])
        self.assertEqual(30,len(p['priorControlAndApproachRays']))
        self.assertLess(p['removedRimStances'],120)

    def test_outside_shoulder_edit_refused(self):
        with self.assertRaisesRegex(ValueError,'historical west shoulder'):
            check(self.before,self.art|{(1913,155,-918):'tuff'},self.owned)

    def test_existing_native_block_refused(self):
        with self.assertRaisesRegex(ValueError,'old solid'):
            check(self.before,self.art|{(1913,137,-918):'tuff'},self.owned)

    def test_guardian_room_not_only_center_is_preserved(self):
        with self.assertRaisesRegex(ValueError,'arena footprint'):
            check(self.before,self.art|{(1908,140,-918):'tuff'},self.owned)

    def test_restore_walk_distances_include_return(self):
        # An adversarial single block on a nearby unmarked shortcut
        # outside the possible art footprint cannot become an art change.
        x,y,z=ANCHORS['restore']
        with self.assertRaises(ValueError):
            check(self.before,self.art|{(x,y,z):'tuff'},self.owned)

if __name__=='__main__':
    unittest.main()
