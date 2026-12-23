"""Actual durable shared physical slot and mode isolation; detached fixtures only."""
import tempfile,unittest,hmac
from pathlib import Path
from selected_guardian_journal import SelectedJournal,DEPLOYMENT,PACKSET,POLICY as BASE_POLICY,GEOMETRY as BASIS,PAIR,SOLO,canonical,digest
from corrected_physical_mode_fence import CorrectedPhysicalModeFence,APPROVAL,ORDINARY,CAPTURE,POLICY,MODES
def uid(i):return f'{i:032x}'
def key(i):return bytes([i])*32
def sha(i):return f'{i:064x}'
def sign(d,v,k):
    raw=canonical([d,v]);return raw,hmac.digest(k,raw,'sha256').hex()
class Test(unittest.TestCase):
    def test_mode_slot_identity_and_minimum_cooldown(self):
        with tempfile.TemporaryDirectory() as directory:
            now=2**34;scope=dict(deployment=uid(90),world=uid(91),archive='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba',stage='cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65',packset=PACKSET,policy=BASE_POLICY,geometryBasis=BASIS,pairSelection=PAIR,soloSelection=SOLO)
            keys={k:key(i+10) for i,k in enumerate(('permit','admission','spawn','terminal','completion'))}
            auth,mac=sign(DEPLOYMENT,dict(scope=scope,keys={k:digest(v) for k,v in keys.items()},issued=now,expires=now+10000,review='explicit-selected-corrected-native-guardian-terminal-no-reward',installationProofSha=sha(1),rawWitnessRetentionSha=sha(2),puzzleInstallationSha=sha(3),nativeHostProofSha=sha(4)),key(99))
            approval,tag=sign(APPROVAL,dict(scope=scope,policySha=POLICY,review='explicit-corrected-physical-mode-fence-no-activation',fenceKey=digest(key(71)),modes=sorted(MODES),issued=now,expires=now+9999),key(70))
            path=Path(directory)/'shared.sqlite';j=SelectedJournal(path,auth,mac,key(99),keys,now,explicit=True);f=CorrectedPhysicalModeFence(j,approval,tag,key(70),key(71),now,explicit=True)
            a,b=sorted(f.sites)[:2];delay=f.sites[a]['cooldownMinTicks']
            with j.txn():f.reserve_locked(ORDINARY,a,1,uid(1),uid(2),sha(10),now+1)
            with self.assertRaises(ValueError),j.txn():f.reserve_locked(CAPTURE,a,1,uid(3),uid(4),sha(11),now+2)
            with self.assertRaises(ValueError),j.txn():f.reserve_locked(CAPTURE,b,1,uid(2),uid(4),sha(11),now+2)
            with j.txn():
                self.assertEqual(f.activate_locked(ORDINARY,a,1,uid(1),uid(2),sha(10),sha(12),now+2)['state'],'active')
                f.burn_locked(ORDINARY,a,1,uid(5),'battle')
                f.claim_seat_locked(ORDINARY,a,1,uid(20),uid(21),uid(22))
                self.assertEqual(f.active_refs_locked(),{uid(20),uid(21),uid(22)})
                f.reserve_locked(CAPTURE,b,1,uid(30),uid(31),sha(20),now+2)
            with self.assertRaises(ValueError),j.txn():f.claim_seat_locked(CAPTURE,b,1,uid(21),uid(40))
            with self.assertRaises(ValueError),j.txn():f.burn_locked(ORDINARY,a,1,uid(20),'battle')
            with j.txn():
                f.release_seat_locked(ORDINARY,a,1,uid(20),uid(21),uid(22))
                j.db.execute('INSERT INTO selected_active_seat VALUES(?,?,?,?)',(uid(20),uid(21),uid(22),uid(80)))
            with self.assertRaises(ValueError),j.txn():f.claim_seat_locked(CAPTURE,b,1,uid(22),uid(40))
            with j.txn():
                j.db.execute('DELETE FROM selected_active_seat WHERE run=?',(uid(80),))
                f.claim_seat_locked(CAPTURE,b,1,uid(20),uid(40))
                f.assert_seat_locked(CAPTURE,b,1,uid(20),uid(40));f.release_seat_locked(CAPTURE,b,1,uid(20),uid(40))
                self.assertEqual(f.active_refs_locked(),set())
            with self.assertRaises(ValueError),j.txn():f.burn_locked(ORDINARY,a,1,uid(6),'ball')
            with self.assertRaises(ValueError),j.txn():f.retire_locked(ORDINARY,a,1,uid(1),uid(2),sha(13),now+3,now+3)
            with j.txn():f.retire_locked(ORDINARY,a,1,uid(1),uid(2),sha(13),now+3+delay,now+3)
            j.close();j=SelectedJournal(path,auth,mac,key(99),keys,now+4,explicit=True);f=CorrectedPhysicalModeFence(j,approval,tag,key(70),key(71),now+4,explicit=True)
            with self.assertRaises(ValueError),j.txn():f.reserve_locked(CAPTURE,a,2,uid(20),uid(7),sha(14),now+3+delay)
            with self.assertRaises(ValueError),j.txn():f.reserve_locked(CAPTURE,a,2,uid(6),uid(7),sha(14),now+2+delay)
            with j.txn():f.reserve_locked(CAPTURE,a,2,uid(6),uid(7),sha(14),now+3+delay);f.activate_locked(CAPTURE,a,2,uid(6),uid(7),sha(14),sha(15),now+4+delay)
            with self.assertRaises(ValueError),j.txn():f.burn_locked(CAPTURE,a,2,uid(5),'ball')
            with j.txn():f.burn_locked(CAPTURE,a,2,uid(8),'ball');self.assertEqual(f.identity_locked(uid(8))['mode'],CAPTURE)
            j.close()
if __name__=='__main__':unittest.main()
