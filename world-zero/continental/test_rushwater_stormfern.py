"""Stormfern operator pack and proof regressions, no Minecraft boot."""
import gzip
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

import rushwater_stormfern as a


class StormfernAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mask=gzip.decompress(Path(MASK).read_bytes())
        cls.job=Path(JOB).read_bytes()
        cls.nodes,cls.plan=a.bound(cls.mask,cls.job)
        cls.files=a.functions(cls.nodes)

    def test_real_hosts_not_pretended_or_enrolled(self):
        p=self.plan
        self.assertEqual(p['profile']['host'],'minecraft:fern')
        self.assertEqual((p['profile']['tool_model_id'],p['profile']['output_model_id']),(423230,423231))
        self.assertTrue(p['actual_host_absent_until_operator_placement'])
        self.assertEqual(len(p['nodes']),3)
        allpos=[]
        for n in self.nodes:
            b,foot=n['host'],n['feet']
            self.assertEqual(abs(b[0]-foot[0])+abs(b[2]-foot[2]),1)
            self.assertEqual(b[1],foot[1])
            allpos.extend(x['xyz'] for x in n['placement'])
        self.assertEqual(len(set(allpos)),6)
        self.assertEqual(p['status'],'candidate_operator_placement_only_not_registered_not_installed')

    def test_offline_pack_only_keeps_air_with_global_preflight(self):
        files=self.files
        self.assertFalse(any('/tags/' in name or '/load.' in name or '/tick.' in name for name in files))
        body=files[f'data/{a.NS}/function/place_checked.mcfunction'].splitlines()
        self.assertEqual(len([x for x in body if ' run setblock ' in x]),6)
        self.assertTrue(all(x.endswith(' keep') for x in body if ' run setblock ' in x))
        self.assertIn('execute unless score #build owz_state matches 2 run return 0',body)
        self.assertIn('execute if entity @a run return 0',body)
        self.assertIn('execute unless dimension minecraft:overworld run return 0',body)
        self.assertNotIn('summon','\n'.join(files.values()))
        self.assertNotIn('owrh_', '\n'.join(files.values()))
        guard=next(i for i,x in enumerate(body) if f'function {a.NS}:preflight' in x)
        self.assertTrue(all(i>guard for i,x in enumerate(body) if 'setblock' in x))
        for n in self.nodes:
            dry=a.pos(n['support']);host=a.pos(n['host'])
            pre=files[f'data/{a.NS}/function/preflight.mcfunction']
            self.assertIn(f'unless block {host} minecraft:air unless block {host} minecraft:fern',pre)
            self.assertIn(f'if block {host} minecraft:fern unless block {dry} minecraft:dirt',pre)
            self.assertIn(f'if block {dry} minecraft:dirt if block {host} minecraft:air', '\n'.join(body))

    def test_immutable_hashes_and_reproducible_zip(self):
        with self.assertRaises(ValueError):a.bound(self.mask,b'{}')
        with tempfile.TemporaryDirectory() as out:
            p=Path(out);a.emit(self.mask,self.job,p);zip_path=p/'Rushwater-Stormfern-Placement.zip'
            raw=zip_path.read_bytes()
            a.emit(self.mask,self.job,p)
            self.assertEqual(raw,zip_path.read_bytes())
            with ZipFile(zip_path) as z:
                self.assertEqual(z.namelist(),sorted(self.files))


if __name__=='__main__':
    MASK,JOB=sys.argv[1:3]
    unittest.main(verbosity=2,argv=[sys.argv[0]])
