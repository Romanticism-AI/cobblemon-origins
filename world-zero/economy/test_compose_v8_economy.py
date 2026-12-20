import json
import os
from pathlib import Path
import unittest

import compose_v8_economy as m


@unittest.skipUnless(os.getenv('ORIGINS_ECONOMY_EXACT_V8'),'pristine exact V8 required')
class Compose(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=Path(os.environ['ORIGINS_ECONOMY_EXACT_V8']).read_bytes()
        cls.old=m.read_entries(cls.raw,m.BASE)
        cls.result=m.build(cls.raw)
        cls.new=m.read_entries(cls.result,m.sha(cls.result))

    def test_exact_rebuild_and_peer_graph(self):
        self.assertEqual(self.result,m.build(self.raw))
        self.assertEqual(m.sha(self.result),'fa8b618c854fe665104e791d729d7928245c5a6ab4e9ce61845eb93dfd29b74a')
        proof=json.loads(self.new['Compatibility-Proof.json'])
        self.assertTrue(proof['defaultOff'])
        self.assertEqual(proof['geometry'],json.loads(self.old['Compatibility-Proof.json'])['geometry'])
        self.assertEqual(proof['unchangedMembers'],19)
        m.verify_peers(self.new,self.old,proof)
        self.assertEqual(proof['members'][m.NAMES['blackglass']],proof['peerRivetsBlackglass'])
        self.assertEqual(proof['members'][m.NAMES['workshop']],proof['peerShoreStillwingWorkshop'])

    def test_stale_peer_values_refused_even_with_recalculated_outer_manifest(self):
        for lane,key,field,bad in [('workshop',m.RIVET_INFO,'blackglassSha256',m.glass.STOCK),
                  ('cook',*m.COOK_INFOS[0],m.RIVET),('cook',*m.COOK_INFOS[1],m.RIVET),
                  ('kit',m.KIT_INFO,'workshopPeerSha256',m.RIVET)]:
            changed=dict(self.new)
            name=m.REVIEW+m.NAMES[lane]
            before=m.read_entries(changed[name],m.sha(changed[name]))
            proof=json.loads(before[key]);proof[field]=bad;before[key]=m.fern.js(proof)
            changed[name]=m.fern.bundle(before)
            outer={'members':m.manifest(changed)}
            with self.assertRaisesRegex(ValueError,'peer|attest'):
                m.verify_peers(changed,self.old,outer)

    def test_rejects_unexpected_input_bytes_and_grant_drift(self):
        with self.assertRaises(ValueError):
            m.build(self.raw+b' ')
        name=m.REVIEW+m.NAMES['blackglass'];source=self.old[name]
        newer=m.read_entries(self.new[name],m.sha(self.new[name]))
        newer[m.glass.P+'harvest/dry_fan.mcfunction']+=b'\n'
        with self.assertRaisesRegex(ValueError,'substituted'):
            m.validate_blackglass(source,m.fern.bundle(newer))


if __name__=='__main__':unittest.main()
