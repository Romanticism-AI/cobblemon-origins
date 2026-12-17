"""Exact pack, local-only safety, and immutable empty rehearsal metadata."""
import gzip
import hashlib
from io import BytesIO
import json
from pathlib import Path
import sys
import unittest
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from build_exploration_save import make_level
from build_private_rehearsal_save import CFG,PACKS,load_packs,check_family,WORLD
from canonical_arrival import ARCHIVE
from save_evidence import NBT

R='a'*64

class Rehearsal(unittest.TestCase):
    def test_unplayed_metadata_and_local_server_guard(self):
        data=NBT(gzip.decompress(make_level(ARCHIVE,survival_trial=True,pack_names=PACKS,assembled_trial=True))).root()['Data']
        self.assertEqual(data['GameType'],2)
        self.assertEqual(data['allowCommands'],0)
        self.assertEqual(data['DataPacks']['Enabled'],['vanilla',*('file/'+p for p in PACKS)])
        self.assertNotIn('Player',data)
        self.assertEqual([data['Spawn'+q] for q in 'XYZ'],list(ARCHIVE))
        self.assertEqual((CFG['server-ip'],CFG['online-mode'],CFG['white-list'],CFG['level-name']),
                         ('127.0.0.1','true','true',WORLD))
        for p in ('enable-rcon','enable-query','enable-command-block'):self.assertEqual(CFG[p],'false')
        for p in ('enforce-whitelist','enforce-secure-profile'):self.assertEqual(CFG[p],'true')
        with self.assertRaises(ValueError):make_level(ARCHIVE,survival_trial=True,pack_names=reversed(PACKS),assembled_trial=True)
        with self.assertRaises(ValueError):make_level(ARCHIVE,survival_trial=True,pack_names=PACKS)

    def archive(self,mods=None,extra=False,changed=False,duplicate=False):
        receipt={'schema':'origins/private-runtime-trial/1','packs':PACKS,'region_sha256':R,
                 'verified_native_parser':True,'all_default_gates_unarmed':True,'live_server':False,'live_client':False}
        stock={p:p.encode() for p in PACKS}
        receipt['pack_sha256']={p:hashlib.sha256(v).hexdigest() for p,v in stock.items()}
        receipt.update(mods or {})
        f=BytesIO()
        with ZipFile(f,'w') as z:
            z.writestr('Trial-Verification.json',json.dumps(receipt))
            for p,v in stock.items():
                z.writestr('datapacks/'+p,v+(b'-modified' if changed and p==PACKS[-1] else b''))
            if extra:z.writestr('datapacks/ORIGINS-Pilot.zip',b'x')
            if duplicate:z.writestr('Trial-Verification.json',b'{}')
        return ZipFile(f)

    def test_map_pack_and_safety_tamper_rejected(self):
        with self.archive() as z:
            payload,_=load_packs(z,R)
            self.assertEqual(tuple(payload),PACKS)
        for field in ('verified_native_parser','all_default_gates_unarmed','live_client','live_server'):
            with self.archive({field:field.startswith('live')}) as z,self.assertRaises(ValueError):
                load_packs(z,R)
        with self.archive({'region_sha256':'b'*64}) as z,self.assertRaises(ValueError):load_packs(z,R)
        with self.archive(extra=True) as z,self.assertRaises(ValueError):load_packs(z,R)
        with self.archive(changed=True) as z,self.assertRaises(ValueError):load_packs(z,R)
        with self.archive() as z,self.assertRaises(ValueError):check_family(z,100)

if __name__=='__main__':unittest.main()
