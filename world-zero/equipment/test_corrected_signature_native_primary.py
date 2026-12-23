"""Actual released-registry native compressed fixture -> isolated SQLite custody.
Ephemeral test authorities, never actual paid admission or a player session.
"""
import json,os,unittest
from pathlib import Path
from hashlib import sha256
from hmac import digest
from test_corrected_gear_journal import U,H
import test_corrected_gear_journal as base
from corrected_owner_fence import Refused,canonical
from corrected_signature_journal import CorrectedSignatureJournal,parse_plan,parse_receipt
from corrected_gear_read_control import CorrectedGearReadControl,PROFILE,tag
class ActualSignaturePrimary(unittest.TestCase):
 def test_four_actual_compressed_native_primary_receipts(self):
  path=os.environ.get('ORIGINS_SIGNATURE_WIRE')
  if not path:self.skipTest('actual native fixture output not supplied')
  root=Path(path);policy=Path(__file__).parent/'corrected_woodland_gear_role_policy.json'
  for i in range(4):
   with self.subTest(route=i):
    s=base.Journal();s.setUp()
    try:
     stem=root/f'signature-{i}';plan=stem.with_suffix('.plan').read_bytes();raw=stem.with_suffix('.receipt').read_bytes();seal=stem.with_suffix('.tag').read_bytes();primary=stem.with_suffix('.dat').read_bytes()
     g=parse_plan(plan);p=g.owner_plan;r=parse_receipt(raw,seal,b'r'*32);self.assertEqual(r.plan,g);self.assertEqual(r.native_file,sha256(primary).hexdigest())
     playerdata=s.dir/'playerdata';playerdata.mkdir();file=playerdata/(p.owner+'.dat');file.write_bytes(primary)
     s.host.independently_authorized_signature_plan=lambda proposed: proposed==g
     s.host.independently_durable_signature_receipt=lambda received,proof: received==r and proof==seal and sha256(file.read_bytes()).hexdigest()==received.native_file
     sig=CorrectedSignatureJournal(s.local,(Path(__file__).parent/'stage33_signature_native_carriers.json').read_bytes(),b'r'*32,s.host)
     s.host.independently_durable_lane_commit=lambda settlement: sig.local_receipt(p.nonce)==r and (settlement.receipt,settlement.native_file,settlement.settled_tick)==(r.receipt_sha,r.native_file,r.committed_tick)
     s.common.reserve(p,s.tag(p),p.observed);sig.reserve(plan);s.common.start(p,s.tag(p),p.observed+1)
     file.write_bytes(primary+b'x')
     with self.assertRaises(Refused):sig.commit_native(raw,seal)
     file.write_bytes(primary)
     with self.assertRaises(Refused):sig.commit_native(raw,b'x'*32)
     settlement=sig.commit_native(raw,seal);self.assertIsNone(s.local.settled_title(g.serial));s.settle(settlement)
     title=s.local.settled_title(g.serial);self.assertEqual(title[1],g.body['craft']['item']);self.assertEqual(sig.commit_native(raw,seal),settlement)
     if policy.is_file():
      boot=U(600);pk,fk,phk,rk=(bytes([v])*32 for v in (201,202,203,204));ordinary=CorrectedGearReadControl(s.local,boot,pk,fk,phk,rk,policy.read_bytes(),explicit=True)
      scope=dict(world=p.world,deployment=p.deployment,stage=p.stage,geometry=p.geometry,packset=p.packset,runtime=s.runtime)
      o=canonical(dict(schema=PROFILE,scope=scope,boot=boot,owner=p.owner,session=p.session,observed=r.committed_tick,profileRevision=7,nativeProfileSha=H(23),scopeSha=H(24),role=3,level=g.body['craft']['characterLevel'],xp=0,originOnly=False,phase='HUNT_XP'))
      with self.assertRaises(Refused):ordinary.issue(o,tag(pk,PROFILE,o),r.committed_tick)
      explicit=CorrectedGearReadControl(s.local,boot,pk,fk,phk,rk,policy.read_bytes(),explicit=True,signature_visual_profile=g.body['loadedVisualProfile'])
      frame=json.loads(explicit.issue(o,tag(pk,PROFILE,o),r.committed_tick).raw);self.assertEqual(len(frame['titles']),1);row=frame['titles'][0];self.assertEqual((row['serial'],row['appearance'],row['binding']), (g.serial,g.body['appearance'],'NONE'));self.assertEqual(row['roleProofs'],[]);self.assertEqual(len(row['physicalProofs']),9)
    finally:s.doCleanups()
if __name__=='__main__':unittest.main()
