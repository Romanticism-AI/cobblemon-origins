"""Actual fsynced native-shaped online ordinary defeat source + SQLite ACK."""
import unittest,json,hmac
from pathlib import Path
from hashlib import sha256
from test_mode_ordinary_saved_absence import Cases,KEYS
from mode_ordinary_online_saved import *
from test_saved_absence import ordinary,pokemon
from test_cadence import uid
class Online(unittest.TestCase):
    def test_live_ordinary_defeat_and_exact_historical_ack(self):
        self.exercise(False)
    def test_postcommit_cleanup_failure_preserves_copy_and_reports_retired(self):
        self.exercise(True)
    def exercise(self,fail_compaction):
        f=Cases();f.setUp()
        try:
            from capture_generation_scope import ModeOutcomeAuthority
            from mode_ordinary_spawn_ack import signed_retirement
            a=ModeOrdinaryOnlineSavedAuthority(f.absence,b'X'*32);f.x.outcomes=ModeOutcomeAuthority(*KEYS,ordinary_saved=f.absence,ordinary_online=a)
            serial=f.terminal();spool=f.path/'spool';spool.mkdir(mode=0o700);out=f.path/'exports';out.mkdir(mode=0o700)
            st=f.root.stat();sc=f.s.fields();stage=wire([STAGE,dict(scope={k:v for k,v in sc.items() if k!='modeSchema'},rootPathSha=sha256(str(f.root).encode()).hexdigest(),rootDevice=str(st.st_dev),rootInode=str(st.st_ino),orderedEnabled=['vanilla'],issuedTick=119,expiresTick=125)]);key=b'Y'*32;tag=hmac.digest(key,stage,'sha256')
            x=f.make(serial,[pokemon(uid(99),uid(11))]);m=json.loads(x.manifest);p=spool/(m['flush']+'.receipt');p.write_bytes(wire(dict(kind='NATIVE_SAVE_FLUSH',scope=sc,fields=m['fields'],nativeTag=x.flush.hex(),regionalPayload=None,regionalTag=None,ballPayload=None,ballTag=None)));p.chmod(0o600)
            self.assertFalse(drain(f.x,f.root,out,spool,stage,tag,key,121,KEYS[2])['applied']);self.assertEqual(f.x.snapshot(f.slot.slot)['state'],'TERMINAL')
            f.make(serial,[ordinary(uid(99))]);f.x.db.execute('UPDATE clock SET tick=122 WHERE id=1')
            if fail_compaction:
                from unittest.mock import patch
                with patch('mode_ordinary_online_saved.compact_retired_audit',side_effect=OSError('simulated postcommit fsync failure')):
                    result=drain(f.x,f.root,out,spool,stage,tag,key,121,KEYS[2])
            else:result=drain(f.x,f.root,out,spool,stage,tag,key,121,KEYS[2])
            self.assertEqual(len(result['applied']),1,result);self.assertGreater(result['applied'][0][1],122);audit=Path(result['applied'][0][2]);self.assertTrue(f.root.exists() and p.exists())
            if fail_compaction:self.assertTrue((audit/'world').is_dir());self.assertIn('retired; compact cleanup held',result['held'][0][1]);self.assertTrue((audit/'manifest.json').is_file())
            else:self.assertFalse((audit/'world').exists());self.assertEqual(hmac.digest(KEYS[2],(audit/'retirement.json').read_bytes(),'sha256'),(audit/'retirement.hmac').read_bytes())
            self.assertEqual(f.x.snapshot(f.slot.slot)['state'],'COOLDOWN');self.assertEqual(f.x.db.execute("SELECT kind FROM proofs WHERE serial=(SELECT retire_serial FROM generations)").fetchone()[0],KIND)
            self.assertFalse(drain(f.x,f.root,out,spool,stage,tag,key,121,KEYS[2])['applied'])
            b=f.x.db.execute('SELECT insert_serial FROM generations').fetchone()[0]
            self.assertIsNotNone(signed_retirement(f.x,f.slot.slot,1,uid(10),uid(11),b,122,130,b'd'*32))
        finally:f.tearDown()
