"""Private detached Workshop wire; no live host or IPC transport."""
import tempfile,unittest
from pathlib import Path
import test_workshop_native_cas as fixtures
import workshop_native_wire as wire
import workshop_native_journal as j
from iceglass_commercial_miner import Refused

class Wire(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixtures.Workshop.setUpClass();cls.book=fixtures.Workshop.book
    def test_wire_serialized_only_inside_single_durable_host_invocation(self):
        fixture=fixtures.Workshop();fixture.book=self.book
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);host=fixtures.SyntheticFileHost(p/'native.json',self.book,fixture.fixture());J=j.Journal(p/'ledger.sqlite',fixtures.WORLD,self.book,create=True);J.enroll_fresh(host,fixtures.OWNER);r=fixtures.request('stormfern_wrap',1);plan=J.prepare(host,r);sent=[]
            original=host.commit_once
            def once(p):
                self.assertEqual(J.db.execute('SELECT stage FROM orders WHERE nonce=?',(r.nonce,)).fetchone(),('STARTED',))
                sent.append(wire.encode_plan(p));original(p)
            host.commit_once=once
            self.assertEqual(sent,[])
            host.mode='before'
            with self.assertRaises(RuntimeError):J.invoke(host,r)
            self.assertEqual(sent,[wire.encode_plan(plan)])
            with self.assertRaises(Refused):J.invoke(host,r)
            self.assertEqual(len(sent),1);J.close()
if __name__=='__main__':unittest.main()
