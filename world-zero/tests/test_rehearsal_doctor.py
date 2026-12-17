from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root),str(root/'qa')]
from rehearsal_doctor import inspect,properties
from build_exploration_save import make_level
from build_private_rehearsal_save import CFG, WORLD, PACKS
from canonical_arrival import ARCHIVE

class Doctor(unittest.TestCase):
    def make(self,p):
        world=p/WORLD
        (world/'region').mkdir(parents=True)
        (world/'datapacks').mkdir()
        payload={x:x.encode() for x in PACKS}
        for name,raw in payload.items():(world/'datapacks'/name).write_bytes(raw)
        (world/'level.dat').write_bytes(make_level(ARCHIVE,survival_trial=True,pack_names=PACKS,assembled_trial=True))
        (world/'region/r.0.0.mca').write_bytes(b'model only')
        (p/'server.properties').write_text(''.join(f'{k}={v}\n' for k,v in CFG.items()))
        (p/'whitelist.json').write_text('[]')
        digest='e'*64
        (p/'Trial-Verification.json').write_text(json.dumps({'packs':PACKS,'verified_native_parser':True,
            'all_default_gates_unarmed':True,'region_sha256':digest,
            'pack_sha256':{name:sha256(raw).hexdigest() for name,raw in payload.items()}}))
        (p/'Region-Preview-Verification.json').write_text(json.dumps({'sha256':digest,'region_files':1,'native_minecraft_decode':True}))
        (p/'World-Region-SHA256.json').write_text(json.dumps({'source_archive_sha256':digest,
            'regions':{'region/r.0.0.mca':sha256(b'model only').hexdigest()}}))

    def test_model_not_promoted_to_client_playtest(self):
        with TemporaryDirectory() as d:
            p=Path(d);self.make(p)
            report=inspect(p)
            self.assertTrue(report['fresh_local_layout'])
            self.assertEqual(report['reviewed_packs'],len(PACKS))
            self.assertFalse(report['whitelist_configured'])
            self.assertFalse(report['authenticated_join_tested'])
            self.assertFalse(report['native_combat_tested'])
            self.assertFalse(report['campaign_ready'])

    def test_refused_conditions(self):
        for mode in ('auth_off','public','tampered','player_save','unknown_pack','duplicate','changed_region'):
            with self.subTest(mode=mode), TemporaryDirectory() as d:
                p=Path(d);self.make(p);cfg=p/'server.properties'
                if mode=='auth_off':cfg.write_text(cfg.read_text().replace('online-mode=true','online-mode=false'))
                if mode=='public':cfg.write_text(cfg.read_text().replace('127.0.0.1','0.0.0.0'))
                if mode=='duplicate':cfg.write_text(cfg.read_text()+'online-mode=true\n')
                if mode=='tampered':(p/WORLD/'datapacks'/PACKS[0]).write_bytes(b'x')
                if mode=='unknown_pack':(p/WORLD/'datapacks'/'extra.zip').write_bytes(b'x')
                if mode=='player_save':(p/WORLD/'playerdata').mkdir()
                if mode=='changed_region':(p/WORLD/'region'/'r.0.0.mca').write_bytes(b'modified')
                with self.assertRaises(ValueError):inspect(p)

if __name__=='__main__':unittest.main()
