"""Detached restart policy/active notice fairness. No native restart
readback or historical actor/specimen release claimed.
"""
from test_selected_guardian_unreturned_review import Test as Fixture,key,uid,sign
from selected_guardian_journal import *
from selected_guardian_failure_transport import GuardianFailureTransport,Config as FConfig,APPROVAL as FAPP,NOTICE as FNOTICE,NOTICE_PREFIX as FPREFIX
from selected_guardian_unreturned_transport import GuardianUnreturnedTransport,Config as UConfig,APPROVAL as UAPP,NOTICE as UNOTICE,NOTICE_PREFIX as UPREFIX
import unittest
class Test(Fixture):
    def _transport(self,f,u,boot,suffix,now,live):
        dirs=[self.path.parent/(suffix+'-'+name) for name in ('fr','ff','fe','ur','uf','ue')]
        for p in dirs:p.mkdir(mode=0o700)
        fr,ff,fe,ur,uf,ue=dirs
        fc=FConfig(fr,ff,fe,live,boot,'f'*64)
        fa,ft=sign(FAPP,dict(scope=self.scope,runtimeSha='f'*64,boot=boot,reviewApprovalSha=digest(f.pin[0]),reviewsPathSha=digest(str(fr).encode()),flushesPathSha=digest(str(ff).encode()),exportsPathSha=digest(str(fe).encode()),livePathSha=digest(str(live).encode()),issued=self.now,expires=self.now+24000,review='explicit-private-guardian-failure-transport-no-reward'),key(90))
        failure=GuardianFailureTransport(f,fc,fa,ft,key(90),now,explicit=True)
        uc=UConfig(ur,uf,ue,live,boot,'f'*64)
        ua,ut=sign(UAPP,dict(scope=self.scope,runtimeSha='f'*64,boot=boot,reviewApprovalSha=digest(u.pin[0]),failureTransportSha=digest(failure.pin[0]),reviewsPathSha=digest(str(ur).encode()),flushesPathSha=digest(str(uf).encode()),exportsPathSha=digest(str(ue).encode()),livePathSha=digest(str(live).encode()),issued=self.now,expires=self.now+24000,review='explicit-private-guardian-unreturned-transport-no-reward'),key(89))
        return failure,GuardianUnreturnedTransport(u,uc,ua,ut,key(89),now,explicit=True,failure_transport=failure)
    def _legacy(self,f,u):
        for name,transport in (('failure',f),('unreturned',u)):
            table=f'corrected_guardian_{name}_transport_policy'
            self.j.db.execute(f'CREATE TABLE {table}(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL,pin TEXT NOT NULL)')
            self.j.db.execute(f'INSERT INTO {table} VALUES(1,?,?,?)',transport.pin)
    def _notice(self,transport,domain,prefix,fields,now):
        raw,tag=sign(domain,fields,key(81));p=transport.flushes.root/(digest((prefix+digest(raw)).encode())+'.receipt');p.write_bytes(canonical(dict(raw=raw.hex(),tag=tag)));p.chmod(0o600);return transport.accept_notice(p,now)
    def _history(self,name):
        # Damaged/orphan historical files are not trusted or removed; their
        # rows never starve the actual active original selected room.
        table=f'corrected_guardian_{name}_transport_notice'
        self.j.db.executemany(f'INSERT INTO {table} VALUES(?,?,?,?)',[(uid(1000000+i),digest(str(i).encode()),b'held unknown',('0'*64)) for i in range(4100)])
    def test_failure_prior_boot_held_fresh_policy_active(self):
        n=self.now;boot=uid(901);w,review,u,_,_=self._review();live=self.path.parent/'live';live.mkdir(mode=0o700);(live/'entities').mkdir()
        old,old_u=self._transport(review,u,boot,'old',n,live);self._legacy(old,old_u);self._history('failure')
        v,prep,seats=self.fixture(w);run=v['run'];w.due('insertion',run,prep,n+6,n+8)
        b,bt=sign(PARTS['bound'],dict(v,observed=n+8),self.keys['spawn']);w.accept_bound(b,bt,n+9)
        notice={k:v[k] for k in ('scope','run','nonce','permitSha','specimens')};notice.update(boot=boot,reason='disconnect',seats=seats,observed=n+9)
        self.assertEqual(self._notice(old,FNOTICE,FPREFIX,notice,n+9),'accepted')
        fresh,fresh_u=self._transport(review,u,uid(902),'fresh',n+10,live)
        self.assertEqual(fresh.queue_reviews(n+10),());self.assertEqual(fresh_u.queue_reviews(n+10),())
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_active_seat').fetchone(),(1,))
        self.assertEqual(len(old.queue_reviews(n+10)),1)
        for name in ('failure','unreturned'):
            self.assertEqual(self.j.db.execute(f'SELECT count(*) FROM corrected_guardian_{name}_transport_boot_policy').fetchone(),(2,))
            self.assertEqual(self.j.db.execute(f'SELECT count(*) FROM corrected_guardian_{name}_transport_policy').fetchone(),(1,))
        with self.assertRaises(ValueError):self._transport(review,u,boot,'same-boot-change',n+10,live)
    def test_terminal_prior_boot_held_fresh_policy_active(self):
        n=self.now;boot=uid(901);w,review,u,_,_=self._review();live=self.path.parent/'live';live.mkdir(mode=0o700);(live/'entities').mkdir()
        old_f,old=self._transport(review,u,boot,'old',n,live);self._legacy(old_f,old);self._history('unreturned')
        t,sha=self._pair_terminal(w,'reedglass',0);deadline=t['observed']+13200
        notice={k:t[k] for k in ('scope','run','nonce','permitSha','seats','specimens')};notice.update(boot=boot,reason='return-window-expired',terminalSha=sha,terminalTick=t['observed'],observed=t['observed']+1)
        self.assertEqual(self._notice(old,UNOTICE,UPREFIX,notice,t['observed']+1),'accepted')
        fresh_f,fresh=self._transport(review,u,uid(902),'fresh',deadline,live)
        self.assertEqual(fresh.queue_reviews(deadline),());self.assertEqual(len(old.queue_reviews(deadline)),1)
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_active_seat').fetchone(),(2,));self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_abandoned_unreturned').fetchone(),(0,))
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_milestone WHERE run=?',(t['run'],)).fetchone(),(0,))
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM corrected_guardian_unreturned_transport_boot_policy').fetchone(),(2,))
        with self.assertRaises(ValueError):self._transport(review,u,boot,'same-boot-change',deadline,live)
if __name__=='__main__':unittest.main()
