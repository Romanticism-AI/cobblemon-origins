from archived_equipment_action import bow,build,scale,shield,SILK,POSES,stair,STEMS
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json
import os
import unittest

def rgba(hex_color):
    return tuple(bytes.fromhex(hex_color[1:]))+(255,)

class LegacyAction(unittest.TestCase):
    def test_four_distinct_silhouettes_and_ungapped_silk_and_nock(self):
        frames=[scale(bow(i),16) for i in range(4)]
        self.assertEqual(len({m.getchannel('A').tobytes() for m in frames}),4)
        for frame,(a,b,c,head) in zip(frames,POSES):
            silk=tuple(stair(a,b))+tuple(stair(b,c))
            self.assertTrue(all(frame.getpixel(p)==rgba(SILK) for p in silk))
            self.assertTrue(all(sum(abs(i-j) for i,j in zip(p,q))<=1 for p,q in zip(silk,silk[1:])))
            if head: self.assertEqual(frame.getpixel(head),rgba('#f1d9dd'))
            else: self.assertNotIn(rgba('#f1d9dd'),set(zip(*[band.tobytes() for band in frame.split()])))
        self.assertEqual([d[0] for _,d,_,_ in POSES],[5,4,2,1])
        self.assertEqual([head[1] for *_,head in POSES if head],[7,8,9])
    def test_clear_edges_and_real_pixel_art(self):
        for img in [bow(i) for i in range(4)]+[shield()]:
            self.assertEqual(img.size,(32,32))
            self.assertEqual(set(img.getchannel('A').tobytes()),{0,255})
            b=img.getbbox()
            self.assertGreaterEqual(min(b[0],b[1],32-b[2],32-b[3]),1)
    def test_pinned_model_states_and_repeat(self):
        with TemporaryDirectory() as td:
            root=Path(td)
            p=Path(os.environ['ORIGINS_HISTORICAL_SPRITE_ZIP'])
            m=Path(os.environ['ORIGINS_HISTORICAL_MODELS_ZIP'])
            build(p,m,root/'a')
            build(p,m,root/'b')
            files=[x for x in (root/'a').rglob('*') if x.is_file()]
            self.assertEqual(len(files),8)
            for x in files:self.assertEqual(x.read_bytes(),(root/'b'/x.relative_to(root/'a')).read_bytes())
            x=json.loads((root/'a'/'Legacy-Action-Witness.json').read_text())
            self.assertEqual(set(x['art']),set(STEMS))
            self.assertEqual(len(x['models']),6)
            self.assertEqual(x['models']['breakwater'],x['models']['breakwater_block'])
            self.assertNotEqual(*x['shield_firstperson_righthand'].values())
            self.assertEqual([e['predicate'].get('pull') for e in x['owner_selectors']['bow']],[None,None,0.65,0.9])
    def test_wrong_artifacts_rejected(self):
        with TemporaryDirectory() as td:
            root=Path(td)
            p=root/'fake';p.write_bytes(b'wrong')
            with self.assertRaisesRegex(ValueError,'Unrecognized'):
                build(p,p,root/'out')
            self.assertFalse((root/'out').exists())

if __name__=='__main__':unittest.main()
