"""Explicit synthetic signed selected terminal lifecycle; no native gameplay."""
import hmac,tempfile,unittest
from pathlib import Path
from selected_guardian_journal import *
def uid(i):return f'{i:032x}'
def key(i):return bytes([i])*32
def sign(domain,v,k):
    raw=canonical([domain,v]);return raw,hmac.digest(k,raw,'sha256').hex()
class Test(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.path=Path(self.t.name)/'selected.sqlite';self.now=2**34
        self.scope=dict(deployment=uid(90),world=uid(91),archive='a'*64,stage='b'*64,packset=PACKSET,policy=POLICY,geometryBasis=GEOMETRY,pairSelection=PAIR,soloSelection=SOLO)
        self.keys={k:key(i+10) for i,k in enumerate(('permit','admission','spawn','terminal','completion'))}
        self.approval,self.mac=sign(DEPLOYMENT,dict(scope=self.scope,keys={k:digest(v) for k,v in self.keys.items()},issued=self.now,expires=self.now+10000,review='explicit-selected-corrected-native-guardian-terminal-no-reward',installationProofSha='1'*64,rawWitnessRetentionSha='2'*64,puzzleInstallationSha='3'*64,nativeHostProofSha='4'*64),key(99))
        self.j=self.open()
    def tearDown(self):self.j.close();self.t.cleanup()
    def open(self):return SelectedJournal(self.path,self.approval,self.mac,key(99),self.keys,self.now,explicit=True)
    def prepare(self,site='reedglass',mode='solo',offset=0,run_offset=None,start_offset=None,on_admit=None):
        run_offset=offset if run_offset is None else run_offset;start_offset=offset if start_offset is None else start_offset
        start=self.now+1+start_offset;roster=[dict(actor=uid(1+offset),session=uid(2+offset),lead=uid(3+offset),realm='zapdos',level=10,root='F003',species='cobblemon:magikarp',className='Warrior',profileProofSha='5'*64)]
        if mode=='pair':roster.append(dict(actor=uid(4+offset),session=uid(5+offset),lead=uid(6+offset),realm='zapdos',level=10,root='F036',species='cobblemon:bulbasaur',className='Mage',profileProofSha='6'*64))
        seats=[[p['actor'],p['session'],p['lead']] for p in roster]
        p=dict(scope=self.scope,run=uid(100+run_offset),site=site,mode=mode,nonce=uid(101+run_offset),seats=seats,issued=start,expires=start+120)
        raw,tag=sign(PERMIT,p,self.keys['permit'])
        a=dict(scope=self.scope,run=p['run'],site=site,mode=mode,nonce=p['nonce'],roster=roster,observed=start,surveyProofSha='7'*64,nativeAuthProofSha='8'*64,currentPuzzleProofSha='9'*64)
        admission,admission_tag=sign(ADMISSION,a,self.keys['admission']);self.j.admit(raw,tag,admission,admission_tag,start)
        if on_admit is not None:on_admit(p,a,admission,start)
        specimens=[[uid(100000+i*2+run_offset),uid(100001+i*2+run_offset)] for i in range(len(seats))]
        v=dict(scope=self.scope,run=p['run'],site=site,mode=mode,nonce=p['nonce'],permitSha=digest(raw),selection=PAIR if mode=='pair' else SOLO,geometry=GEOS[('reed-' if site=='reedglass' else '')+mode],specimens=specimens,prepared=start+1,observed=start+1)
        self.j.prepared(*sign(PARTS['prepared'],v,self.keys['spawn']),start+1)
        self.j.start_insertion(p['run'],start+2)
        b=dict(v,observed=start+2);self.j.bound(*sign(PARTS['bound'],b,self.keys['spawn']),start+2)
        with self.assertRaises(ValueError):self.j.start_battle(p['run'],start+2) # native active association cannot be instant
        self.assertEqual(self.j.db.execute('SELECT state,dispatch_tick FROM selected_run WHERE run=?',(p['run'],)).fetchone(),('bound',None))
        self.j.start_battle(p['run'],start+3)
        changes=[['attack','first','guardian','tackle',1,20,0]]
        if mode=='pair':changes.append(['attack','second','support','vinewhip',1,20,0])
        t={x:b[x] for x in ('scope','run','site','mode','nonce','permitSha','selection','geometry','specimens')}
        t.update(battle=uid(200000+run_offset),seats=seats,spawned=start+2,started=start+3,ended=start+10,observed=start+10,faints=[1]*len(seats),modes=['attack']*len(seats),changes=changes)
        return t
    def lower_complete(self,site,offset,run_offset,start_offset):
        import math
        v=self.prepare(site,'pair',offset,run_offset,start_offset);raw,tag=sign(TERMINAL,v,self.keys['terminal']);self.j.terminal(raw,tag,v['observed'])
        common={k:v[k] for k in ('scope','run','site','seats')};common.update(terminalSha=digest(raw),terminalTick=v['observed'])
        marks=[v['observed']]
        for a,b in zip(ROUTES[site][1],ROUTES[site][1][1:]):marks.append(marks[-1]+max(1,math.ceil(max(math.hypot(a[0]-b[0],a[2]-b[2]),abs(a[1]-b[1]))/.8)))
        for role in (1,2):
            r=dict(**common,role=role,qualificationSha=digest(raw),qualified=v['observed'],catalog=CATALOG_SHA,geometry=GEOMETRY_PROOF_SHA,marks=marks,samples=marks[-1]-marks[0]+1,traceSha=digest(str(role).encode()),observed=marks[-1])
            self.j.return_seat(*sign(RETURN,r,self.keys['completion']),marks[-1])
        return marks[-1]
    def test_solo_pair_and_replay_revocation(self):
        for site,mode,offset in [('reedglass','solo',0),('thunderhead','pair',1000)]:
            if site=='thunderhead':
                # Independent scenario: previous terminal was deliberately corrupted
                # and must keep its physical room held, not silently be reused.
                self.j.close();self.path=self.path.with_name('selected-second.sqlite');self.j=self.open()
                self.lower_complete('reedglass',offset,offset+100,offset-100);self.lower_complete('fulgar',offset,offset+200,offset-50)
            v=self.prepare(site,mode,offset);raw,tag=sign(TERMINAL,v,self.keys['terminal'])
            with self.assertRaises(ValueError):self.j.terminal(*sign(TERMINAL,dict(v,modes=['heal']*len(v['seats'])),self.keys['terminal']),v['observed'])
            self.assertEqual(self.j.terminal(raw,tag,v['observed']),'terminal')
            self.j.close();self.j=self.open()
            self.assertEqual(self.j.terminal(raw,tag,v['observed']+1),'replay')
            self.assertEqual(self.j.retained_terminal(v['run'],v['observed']+1)['nativeTerminalProofSha'],digest(raw))
            self.j.db.execute('DELETE FROM selected_specimen WHERE run=?',(v['run'],))
            with self.assertRaises(ValueError):self.j.retained_terminal(v['run'],v['observed']+2)
    def test_complete_original_duo_and_active_seats(self):
        import math
        self.lower_complete('reedglass',0,100,0);self.lower_complete('fulgar',0,200,60)
        v=self.prepare('thunderhead','pair',0,300,120);raw,tag=sign(TERMINAL,v,self.keys['terminal']);self.j.terminal(raw,tag,v['observed'])
        common={k:v[k] for k in ('scope','run','site','seats')};common.update(terminalSha=digest(raw),terminalTick=v['observed'])
        target,_,pads=CONTACTS[v['site']];t=v['observed']+10
        eggs=dict(**common,catalog=CONTACTS_SHA,geometry=CONTACT_GEOMETRY_SHA,contacts=[[i+1,t+i,list(pads[i]),list(target),'UP'] for i in range(2)],observed=t+1)
        with self.assertRaises(ValueError):self.j.egg(*sign(EGG,dict(eggs,contacts=[eggs['contacts'][0]]),self.keys['completion']),t+1)
        er,et=sign(EGG,eggs,self.keys['completion']);self.assertEqual(self.j.egg(er,et,t+1),'egg')
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_active_seat').fetchone(),(2,))
        marks=[t+1]
        for a,b in zip(ROUTES[v['site']][1],ROUTES[v['site']][1][1:]):marks.append(marks[-1]+max(1,math.ceil(max(math.hypot(a[0]-b[0],a[2]-b[2]),abs(a[1]-b[1]))/.8)))
        for role in (1,2):
            r=dict(**common,role=role,qualificationSha=digest(er),qualified=t+1,catalog=CATALOG_SHA,geometry=GEOMETRY_PROOF_SHA,marks=marks,samples=marks[-1]-marks[0]+1,traceSha=digest(str(role).encode()),observed=marks[-1])
            rr,rt=sign(RETURN,r,self.keys['completion'])
            self.assertEqual(self.j.return_seat(rr,rt,marks[-1]),'return-witnessed' if role==1 else 'complete')
            self.assertEqual(self.j.return_seat(rr,rt,marks[-1]),'replay')
            self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_active_seat').fetchone(),(2 if role==1 else 0,))
        self.assertEqual(self.j.retained_completion(v['run'],marks[-1])['purpose'],'selected-original-completion-no-reward')
        self.j.db.execute('DELETE FROM selected_egg WHERE run=?',(v['run'],))
        with self.assertRaises(ValueError):self.j.retained_completion(v['run'],marks[-1]+1)
    def test_active_seat_overlap_and_signed_failure_release(self):
        v=self.prepare('reedglass','solo');now=v['started']
        with self.assertRaises(ValueError):self.prepare('reedglass','solo',0,100,30)
        retirement=dict(scope=self.scope,run=v['run'],nonce=v['nonce'],seats=v['seats'],permitSha=v['permitSha'],reason='loss',observed=now+10,nativeAbsenceSha='a'*64,safeOriginalSeatsSha='b'*64)
        with self.assertRaises(ValueError):self.j.retire(*sign(RETIRE,dict(retirement,nativeAbsenceSha='b'*64),self.keys['completion']),now+10)
        self.assertEqual(self.j.retire(*sign(RETIRE,retirement,self.keys['completion']),now+10),'retired')
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_active_seat').fetchone(),(0,))
        self.prepare('reedglass','solo',0,100,30)
    def test_disconnected_original_pair_stays_held_across_restart(self):
        v=self.prepare('reedglass','pair');now=v['started']+1
        p,r=self.j._row(v['run'],now)
        self.assertEqual(r[4],'started')
        self.j.close();self.j=self.open()
        self.assertEqual(set(self.j.db.execute('SELECT actor,session,lead FROM selected_active_seat WHERE run=?',(v['run'],))),{tuple(s) for s in v['seats']})
        for query in (self.j.retained_terminal,self.j.retained_completion):
            with self.assertRaises(ValueError):query(v['run'],now)
        with self.assertRaises(ValueError):self.prepare('reedglass','pair',0,100,30)
        bad=dict(scope=self.scope,run=v['run'],nonce=v['nonce'],seats=v['seats'],permitSha=v['permitSha'],reason='disconnect',observed=now,nativeAbsenceSha='a'*64,safeOriginalSeatsSha='b'*64)
        # Native stop observation by itself does not carry independent saved
        # absence and safe original seats. A different key, replacement
        # session, or stale completion signature cannot release either seat.
        with self.assertRaises(ValueError):self.j.retire(*sign(RETIRE,bad,self.keys['terminal']),now)
        replacement=[[*v['seats'][0]],[v['seats'][1][0],uid(999999),v['seats'][1][2]]]
        with self.assertRaises(ValueError):self.j.retire(*sign(RETIRE,dict(bad,seats=replacement),self.keys['completion']),now)
        with self.assertRaises(ValueError):self.j.retire(*sign(RETIRE,bad,self.keys['completion']),now+41)
        self.assertEqual(self.j.db.execute('SELECT state,terminal FROM selected_run WHERE run=?',(v['run'],)).fetchone(),('started',None))
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_active_seat WHERE run=?',(v['run'],)).fetchone(),(2,))
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_retire WHERE run=?',(v['run'],)).fetchone(),(0,))
    def test_even_signed_same_tick_terminal_denied(self):
        v=self.prepare('reedglass','solo');v['started']=v['spawned']
        self.j.db.execute('UPDATE selected_run SET dispatch_tick=? WHERE run=?',(v['started'],v['run']))
        with self.assertRaises(ValueError):self.j.terminal(*sign(TERMINAL,v,self.keys['terminal']),v['observed'])
        self.assertEqual(self.j.db.execute('SELECT state,terminal FROM selected_run WHERE run=?',(v['run'],)).fetchone(),('started',None))
    def test_independent_groups_cannot_share_uninstanced_site(self):
        v=self.prepare('reedglass','pair');now=v['started']+1
        with self.assertRaisesRegex(ValueError,'physical guardian site already occupied'):
            self.prepare('reedglass','solo',1000,1000,30)
        with self.assertRaisesRegex(ValueError,'physical guardian site already occupied'):
            self.prepare('reedglass','pair',2000,2000,180)
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_run').fetchone(),(1,))
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_active_seat').fetchone(),(2,))
        bad=dict(scope=self.scope,run=v['run'],nonce=v['nonce'],seats=v['seats'],permitSha=v['permitSha'],reason='disconnect',observed=now,nativeAbsenceSha='a'*64,safeOriginalSeatsSha='b'*64)
        self.j.retire(*sign(RETIRE,bad,self.keys['completion']),now)
        self.prepare('reedglass','solo',1000,1000,30)
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_active_seat').fetchone(),(1,))
    def test_no_three_or_four_member_guardian_admission(self):
        for size in (3,4):
            v=dict(scope=self.scope,run=uid(1000+size),site='reedglass',mode='pair',nonce=uid(1100+size),seats=[[uid(10000+3*i+j) for j in range(3)] for i in range(size)],issued=self.now+1,expires=self.now+120)
            with self.assertRaisesRegex(ValueError,'exact original seats'):
                self.j._permit(*sign(PERMIT,v,self.keys['permit']),self.now+1)
        self.assertEqual(self.j.db.execute('SELECT count(*) FROM selected_active_seat').fetchone(),(0,))
    def test_old_scope_and_capstone_solo(self):
        with self.assertRaises(ValueError):scope(dict(self.scope,packset='0'*64))
        with self.assertRaises(ValueError):self.prepare('thunderhead','solo')
if __name__=='__main__':unittest.main()
