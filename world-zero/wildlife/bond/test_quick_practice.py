import os
from pathlib import Path
import unittest

from build_quick_practice import DUMMY, NS, build, verify, witnesses


class PracticeTests(unittest.TestCase):
    def geometry(self):
        return {(x,104,z):"andesite" for x in range(-1296,-1293) for z in range(-451,-445)}

    def test_every_swept_cell_is_protected(self):
        g=self.geometry()
        required=witnesses(g)
        self.assertEqual(len(required),72)
        for (x,y,z),_ in required.items():
            with self.subTest(x=x,y=y,z=z):
                change=dict(g)
                change[x,y,z]="air" if y==104 else "stone"
                with self.assertRaises(ValueError):
                    witnesses(change)

    def test_native_once_fixed_dummy_nonlethal_private(self):
        files=build(self.geometry())
        cast=files[f"data/{NS}/function/cast.mcfunction"]
        self.assertLess(cast.index("owbq.native_cast"),cast.index("teleport"))
        self.assertLess(cast.index("owbq_count matches 1"),cast.index("teleport"))
        self.assertLess(cast.index("owbq_count matches 2"),cast.index("teleport"))
        self.assertIn("Health:20.0f",DUMMY)
        hit=[s for s in cast.splitlines() if "run damage" in s]
        self.assertEqual(len(hit),1)
        self.assertIn("owbq.dummy",hit[0])
        self.assertIn("minecraft:husk",hit[0])
        self.assertIn("limit=1] 4 minecraft:generic",hit[0])
        self.assertNotIn(" by ",hit[0])
        self.assertIn("owbq_cool 160",cast)
        self.assertNotIn("summon","\n".join(files.values()))
        source=Path(__file__).with_name("PidgeyPartyBond.java").read_text()
        self.assertLess(source.index("Decision result=advance(uid,bound.get(uid),session,false,request,attack,"),source.index("practice(server,p,uid)"))
        self.assertIn("finally { remove.invoke(player,CAST); }",source)

    @unittest.skipUnless(os.environ.get("ORIGINS_CANONICAL_ROOT"),"requires pinned geometry")
    def test_exact_hunt_sweep(self):
        b=Path(os.environ["ORIGINS_CANONICAL_ROOT"])/"hunts"
        d=verify(b/"Frostpine-Hollow-Proof.json",b/"Frostpine-Hollow-Sparse-Job.json")
        self.assertEqual(len(witnesses(d)),72)
        self.assertTrue(build(d))


if __name__=="__main__":
    unittest.main()
