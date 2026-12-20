from hashlib import sha256
from io import BytesIO
import json,os
from pathlib import Path
from zipfile import ZipFile
import unittest
from crafting_profession_levels import build,RECIPES,P,CURVE,G,REQ

class CraftingLevels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source=os.environ.get('ORIGINS_CURRENT_WORKSHOPS')
        if not source:raise unittest.SkipTest('Needs exact canonical workshop candidate')
        cls.raw=Path(source).read_bytes()
    def test_exact_rebuild_and_paid_boundaries(self):
        new=build(self.raw)
        self.assertEqual(sha256(new).hexdigest(),'bdaf94c847c42b5c998f189064228c8e2452a575daa158207910c0377d9c1f71')
        self.assertEqual(new,build(self.raw))
        with ZipFile(BytesIO(self.raw)) as old,ZipFile(BytesIO(new)) as z:
            edits={n for n in old.namelist() if old.read(n)!=z.read(n)}
            want={P+'load.mcfunction'}|{P+f'craft/{name}/{q}.mcfunction' for name in RECIPES for q in (1,2,3)}
            self.assertEqual(edits,want)
            for name,(realm,_,_,suffix,_,code) in RECIPES.items():
                for q in (1,2,3):
                    k=P+f'craft/{name}/{q}.mcfunction';s=z.read(k).decode()
                    source=s.replace(f'scoreboard players set @s {REQ} {code+q}\nfunction origins_professions:craft_profession/award/{name}/{q}\n','')
                    self.assertEqual(source.encode(),old.read(k))
                    self.assertLess(s.index(f'scoreboard players add @s owrp_{realm}_{suffix} 1'),s.index(f'scoreboard players set @s {REQ} {code+q}'))
    def test_authority_and_first_recipe_bonus(self):
        with ZipFile(BytesIO(build(self.raw))) as z:
            self.assertIn(f'scoreboard players set #armed {G} 0',z.read(P+'load.mcfunction').decode())
            for name,(realm,district,_,suffix,base,code) in RECIPES.items():
                for q in (1,2,3):
                    s=z.read(P+f'craft_profession/award/{name}/{q}.mcfunction').decode()
                    self.assertLess(s.index(f'players reset @s {REQ}'),s.index(f'score #armed {G}'))
                    self.assertIn(f'function origins_professions:court/{district}',s)
                    self.assertIn('owrp_ok matches 1',s)
                    self.assertIn(f'owcpx_gain {base+2*(q-1)}',s)
                    self.assertIn(f'owcpx_f{code} matches 0 run scoreboard players add @s owcpx_gain {base}',s)
            doc=json.loads(z.read('origins-crafting-profession-levels.json'))
            self.assertEqual(tuple(doc['curve']),CURVE)
            self.assertFalse(doc['active'] or doc['tierOrGradeGateChanged'] or doc['nativePlayed'])
    def test_wrong_source_rejected(self):
        with self.assertRaises(ValueError):build(self.raw+b'\n')
if __name__=='__main__':unittest.main()
