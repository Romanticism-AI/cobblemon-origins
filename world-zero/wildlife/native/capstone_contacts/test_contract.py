"""Check immutable review-only proposal data and the typed candidate mirror."""
import hashlib
import json
from pathlib import Path
import unittest

HERE=Path(__file__).resolve().parent
DIGEST='668e6a283c13ee13cfb2b09ed55e73bee2dfb2080f7c4737d7af1cfe4958a1a5'

class ProposedContacts(unittest.TestCase):
    def test_two_sites_exact_and_default_off(self):
        raw=(HERE/'proposed_contacts.json').read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),DIGEST)
        proposal=json.loads(raw)
        for key in ('activation','bossApproved','eggRitualApproved','nativeInstalled'):
            self.assertIs(proposal[key],False)
        self.assertEqual([r['site'] for r in proposal['rows']],['whiteout','thunderhead'])
        action=(HERE/'CapstoneContactAction.java').read_text()
        witness=(HERE/'CapstoneContactWitness.java').read_text()
        self.assertIn(DIGEST,action)
        for row,old_length in zip(proposal['rows'],(172,70)):
            self.assertIs(row['activation'],False)
            self.assertIs(row['eggObject'],False)
            self.assertTrue(row['exactGuardianVictoryRequired'] and row['originalFactionAuthorityRequired']
                            and row['separateNativeRitualApprovalRequired'])
            self.assertEqual((row['minimumLevel'],row['partyMinimum'],row['baselineRouteEdges']),(10,2,old_length))
            self.assertTrue(row['baselineRouteUnchanged'])
            self.assertEqual(len(row['edits']),4)
            self.assertEqual(sum(e['before']=='air' for e in row['edits']),2)
            self.assertEqual([p['role'] for p in row['roles']],[1,2])
            for p in row['roles']:
                self.assertEqual(p['firstHitRays'],27)
                self.assertGreater(p['returnEdges'],0)
                self.assertIn('new Cell('+','.join(map(str,p['feet']))+')',witness)
                self.assertIn('minecraft:'+p['floor'],witness)
            self.assertIn('new Cell('+','.join(map(str,row['base']))+')',witness)
            self.assertIn('minecraft:'+row['contactMaterial'],witness)
        self.assertNotIn('Event.register',action)
        self.assertNotIn('giveItem',action)

if __name__=='__main__':unittest.main()
