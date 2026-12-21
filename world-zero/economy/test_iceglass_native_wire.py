import unittest
from dataclasses import replace
import iceglass_native_wire as w
import iceglass_commercial_miner as m

class Wire(unittest.TestCase):
    def test_exact_plan_and_proof_rejects_modified_native_slots(self):
        p=w.wire_fixture();raw=w.encode_plan(p)
        self.assertTrue(raw.startswith(w.PLAN.encode()));self.assertEqual(len(raw.splitlines()),83)
        self.assertLess(len(raw),w.MAX_BYTES)
        o=p.order;a=p.after
        header='\t'.join((w.PROOF,o.nonce,o.owner,o.session,o.world,str(a.revision),str(a.selected),
                          p.before_sha256,p.after_sha256,'same-file-forced','a'*64))
        proof=w.canonical([header,*[w.cell_line('A',i,c) for i,c in enumerate(a.cells)]])
        self.assertEqual(w.decode_proof(proof,p).after,p.after)
        for bad in (proof.replace(b'same-file-forced',b'fake-file-forced'),
                    proof.replace(b'\tmainhand',b'\tinventory'),proof+b'\n',proof[:40]):
            with self.assertRaises(m.Refused):w.decode_proof(bad,p)
        with self.assertRaises(m.Refused):w.encode_plan(replace(p,after_sha256='0'*64))

if __name__=='__main__':unittest.main()
