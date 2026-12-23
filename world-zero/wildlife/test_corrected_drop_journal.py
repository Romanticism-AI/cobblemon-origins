"""Real local SQLite selected ordinary defeat -> immutable DROP -> actual native codec save wire.
Detached fixture authorities only; no native client, approved rates or live deployment."""
import os,subprocess,hmac,hashlib,unittest
from pathlib import Path
from test_selected_hunt_xp import Test as HuntFixture
from test_selected_guardian_journal import uid,key
from selected_hunt_xp import native_id
from corrected_owner_fence import canonical
from corrected_drop_book import DropBook
from corrected_drop_journal import CorrectedDropJournal,parse_plan,parse_receipt,SCHEMA
from corrected_drop_transport import CorrectedDropTransport,consume_projection,consume_receipt
def sha(b):return hashlib.sha256(b).hexdigest()
class DropTest(unittest.TestCase):
    def run_fixture(self,hook):
        fixture=HuntFixture('test_corrected_hunt_earned_level4_and_replay')
        fixture.setUp()
        try:fixture._run_hunt(True,terminal_hook=lambda *args:hook(fixture.path.parent,*args))
        finally:fixture.tearDown()
    def book(self):return DropBook(Path(os.environ['ORIGINS_DROP_CATALOG']).read_bytes())
    def source(self,ingress,terminal,now):
        with ingress.j.txn():return ingress.source_locked(terminal,now)
    def scope(self,shared,runtime):
        return dict(world=shared.world,deployment=shared.deployment,stage=shared.stage,geometry=shared.geometry,packset=shared.packset,runtime=runtime)
    def test_actual_same_file_and_replay(self):
        self.run_fixture(self.actual_same_file)
    def actual_same_file(self,folder,shared,ingress,host,terminal,runtime,now):
        book=self.book();source=self.source(ingress,terminal,now);scope=self.scope(shared,runtime)
        roll=next(k.to_bytes(32,'big') for k in range(256,8192) if len(book.roll(source,k.to_bytes(32,'big'),scope))==2)
        receipt_key=key(195);path=folder/'drop.sqlite'
        out=folder/'native';out.mkdir();book_file=out/'book.json';book_file.write_bytes(book.raw)
        saved=out/'player.dat'
        host.independently_reviewed_drop_book=lambda *_:True
        host.independently_authorized_drop_plan=lambda *_:True
        host.no_native_dispatch=lambda *_:True
        host.independently_current_drop_quote=lambda *_:True
        host.independently_native_drop_projection=lambda g,q:(out/'plan.json').is_file() and g.raw==(out/'plan.json').read_bytes()
        host.independently_durable_drop_receipt=lambda r,_:saved.exists() and sha(saved.read_bytes())==r.native_file
        def open_drop():return CorrectedDropJournal(path,shared,ingress,book,roll,receipt_key,runtime,host)
        drop=open_drop()
        try:
            claim=drop.stage(terminal,now);self.assertEqual(len(claim.items),2);self.assertEqual(drop.stage(terminal,now),claim)
        finally:drop.close()
        drop=open_drop()
        transport=CorrectedDropTransport(drop,key(192),key(193),host,explicit=True)
        def durable(s):
            r=drop.local_receipt(s.plan.nonce)
            return r is not None and (r.receipt_sha,r.native_file,r.committed_tick)==(s.receipt,s.native_file,s.settled_tick)
        host.independently_durable_lane_commit=durable
        try:
            self.assertEqual(drop.stage(terminal,now),claim)
            with self.assertRaises(ValueError):CorrectedDropJournal(path,shared,ingress,book,key(194),receipt_key,runtime,host)
            with self.assertRaises(ValueError):drop.stage('a'*64,now)
            def make(revision,nonce,tick,session):
                sc=dict(scope,owner=claim.owner,session=session,nonce=nonce,revision=revision,observed=tick,expires=tick+40)
                quote=transport.quote(terminal,session,nonce,tick,tick+40)
                req=out/'request.json';req.write_bytes(canonical(dict(scope=sc,claim=claim.body,quoteRaw=quote.raw.hex(),quoteTag=quote.tag.hex())))
                subprocess.run(['java','-ea','-Xmx512m','-cp',os.environ['ORIGINS_DROP_JAVA_CP'],'origins.wilddrops.CorrectedDropJournalWireFixture',str(book_file),str(req),str(out)],check=True)
                raw=(out/'plan.json').read_bytes();proof=(out/'projection-tag.bin').read_bytes()
                with self.assertRaises(ValueError):transport.project(raw,bytes(32),tick)
                plan=consume_projection(transport,out/'spool',nonce,tick);self.assertEqual(transport.project(raw,proof,tick),plan);return raw,plan
            p_raw,p=make(1,native_id(uid(77701)),now,native_id(uid(2)))
            transport.reserve(p.nonce,now)
            self.assertTrue(transport.expire(p.nonce,p.expires+1));self.assertTrue(transport.expire(p.nonce,p.expires+1));self.assertEqual(drop.stage(terminal,p.expires+1),claim)
            raw,p=make(1,native_id(uid(77702)),p.expires+2,native_id(uid(6001)));now=p.observed
            transport.reserve(p.nonce,now)
            rraw=(out/'receipt.json').read_bytes();rtag=hmac.digest(receipt_key,(SCHEMA+'\0').encode()+rraw,'sha256')
            self.assertEqual(parse_receipt(rraw,rtag,receipt_key).native_file,sha(saved.read_bytes()))
            with self.assertRaises(ValueError):drop.commit_native(rraw,rtag) # no STARTED
            transport.start(p.nonce,now+1)
            with self.assertRaises(ValueError):transport.start(p.nonce,now+1)
            with self.assertRaises(ValueError):drop.commit_native(rraw,bytes(32))
            original=saved.read_bytes();saved.write_bytes(original+b'x')
            with self.assertRaises(ValueError):drop.commit_native(rraw,rtag)
            saved.write_bytes(original)
            settlement=drop.commit_native(rraw,rtag);self.assertEqual(drop.commit_native(rraw,rtag),settlement)
            self.assertIsNone(drop.settled_receipt(p.nonce))
            release=consume_receipt(transport,out/'spool',p.nonce);self.assertEqual(transport.commit(rraw,rtag),release)
            self.assertEqual(drop.settled_receipt(p.nonce).receipt_sha,settlement.receipt)
            self.assertIsNone(shared.outstanding(claim.owner))
            self.assertEqual(drop.claim(claim.id)[1],'committed')
            with self.assertRaises(ValueError):drop.reserve(raw)
            ingress.j.db.execute('DELETE FROM corrected_ordinary_terminal_ingress WHERE terminal=?',(terminal,))
            with self.assertRaises(ValueError):drop.settled_receipt(p.nonce)
        finally:drop.close()
    def test_empty_roll_durable_not_paid(self):
        self.run_fixture(self.empty_roll)
    def empty_roll(self,folder,shared,ingress,host,terminal,runtime,now):
        book=self.book();source=self.source(ingress,terminal,now);scope=self.scope(shared,runtime)
        roll=next(k.to_bytes(32,'big') for k in range(256,8192) if not book.roll(source,k.to_bytes(32,'big'),scope))
        host.independently_reviewed_drop_book=lambda *_:True
        path=folder/'empty.sqlite'
        for _ in range(2):
            drop=CorrectedDropJournal(path,shared,ingress,book,roll,key(195),runtime,host)
            try:
                claim=drop.stage(terminal,now);self.assertEqual(claim.items,());self.assertEqual(drop.claim(claim.id)[1],'empty');self.assertEqual(drop.stage(terminal,now+1),claim)
                self.assertEqual(drop.db.execute('SELECT COUNT(*) FROM corrected_drop_attempt_v1').fetchone(),(0,));self.assertIsNone(shared.outstanding(claim.owner))
            finally:drop.close()
if __name__=='__main__':unittest.main(defaultTest='DropTest')
