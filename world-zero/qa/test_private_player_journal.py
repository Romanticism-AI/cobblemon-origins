"""Synthetic signed fixtures only; never reports authenticated gameplay."""
from copy import deepcopy
from hashlib import sha256
import hmac
from pathlib import Path
from tempfile import TemporaryDirectory
from check_private_player_journal import (ARCHIVE,COURTS,LENS,SOURCES,WORLD,XP,ZERO,
    Invalid,Verification,check,dataset,raw)

KEY=b'offline-test-only-separate-from-real-collection'
A='1'*32;B='2'*32;C='3'*32
TRUST={'schema':'origins/private-client-trust/1','mode':'fixture','run':'7'*32,
       'source_revision':'b'*40,'world_sha256':'8'*64,'packset_sha256':'9'*64,'collector':'a'*32}

def centre(a):return [a[0]+.5,a[1],a[2]+.5]

class Writer:
    def __init__(self):
        self.records=[];self.tick=0;self.sessions={};self.counter=100
        self.emit('open',dict({k:TRUST[k] for k in
            ('source_revision','world_sha256','packset_sha256','collector','mode')},
            online_mode=True,secure_profiles=True,isolated=True,rcon=False,network_players=True))
    def emit(self,t,p):
        self.tick+=5
        event={'seq':len(self.records)+1,'tick':self.tick,'run':TRUST['run'],'type':t,
               'prev':sha256(raw(self.records[-1])).hexdigest() if self.records else ZERO,
               'source':SOURCES[t],'payload':p}
        self.records.append({'event':event,'mac':hmac.new(KEY,raw(event),sha256).hexdigest()})
        return event['seq']
    def bind(self,who):
        self.counter+=1;self.sessions[who]=format(self.counter,'032x')
        return self.emit('join',dict(self.id(who),mojang_verified=True,transport='network',operator=False))
    def id(self,who):return {'actor':who,'session':self.sessions[who]}
    def start(self,who,case,peer=None):
        self.counter+=1;n=format(self.counter,'032x')
        self.emit('challenge',dict(self.id(who),case=case,token=n,peer=peer));return n
    def cmd(self,who,t,c):
        self.emit('intent',dict(self.id(who),token=t,command=c))
    def end(self,who,t,**ev):
        self.emit('result',dict(self.id(who),token=t,observed=dict(ev,world=WORLD)))

def complete_fixture(*,role=3,rejected=4,rejoin_role=None):
    w=Writer();rows=dataset();who=dict(zip(COURTS,(A,B,C)))
    for actor in who.values():w.bind(actor)
    completed=[]
    for realm,(code,home) in COURTS.items():
        a=who[realm];case='arrival/'+realm;t=w.start(a,case)
        w.cmd(a,t,'trigger owca_input set 1'); w.cmd(a,t,f'trigger owca_input set {10*code}')
        w.end(a,t,before_feet=centre(ARCHIVE),after_feet=centre(home),realm_before=0,realm_after=code,protect=72,server_transfer='owca')
        completed.append(case)
        case='class/'+realm;t=w.start(a,case)
        for n in (10,role,rejected):w.cmd(a,t,f'trigger owpa_pick set {n}')
        w.end(a,t,**{'class':role,'attempted_second_class':rejected,'feet':centre(home),'home':code,
                     'before_class':0,'after_second':role,'level':1,'protect':0,'slot1':1})
        completed.append(case)
    for i,(room,r) in enumerate(rows.items(),100):
        a=who[r['realm']];case='room/'+room;t=w.start(a,case);s=[]
        for n,key in enumerate(('start','prepare','test','combine'),1):
            w.cmd(a,t,'trigger ocs_request set '+('1' if n==1 else '2'))
            s.append({'feet':centre(r['anchors'][key]),'stage':n,'tick':w.tick})
        w.tick+=5;s.append({'feet':centre(r['anchors']['return']),'stage':4,'tick':w.tick})
        w.cmd(a,t,'trigger ocs_request set 3')
        w.end(a,t,realm=r['code'],site=r['site'],level=r['level'],xp=XP[r['level']-1],size=1,role=1,
            native_level_origin='verified-earned-character-progression',nonce=i,ordinary_walk=True,
            no_reward_or_victory=True,closed=True,samples=s)
        completed.append(case)
    case='iceglass/align';t=w.start(A,case)
    for n in (1,1,1,3):w.cmd(A,t,f'trigger owio_use set {n}')
    w.end(A,t,readings=[0,1],feet_history=list(map(centre,LENS)),actual_eye_hits=['ground','west','east','rail'],
          owzp_lv=6,level_source='owzp_lv',stage=2,read_from_server=True,dungeon_unchanged=True)
    completed.append(case)
    case='pair/isolation';t=w.start(A,case,B)
    w.cmd(A,t,'trigger ocs_request set 2');w.cmd(B,t,'trigger ocs_request set 4')
    w.end(A,t,actor_realm=1,peer_realm=2,actor_nonce=301,peer_nonce=302,actor_stage_before=1,actor_stage_after=1,
          foreign_advance_rejected=True,source_independent_online_pair=True)
    completed.append(case)
    case='lifecycle/rejoin';t=w.start(A,case);a=w.emit('leave',w.id(A));b=w.bind(A)
    resumed_role=role if rejoin_role is None else rejoin_role
    w.end(A,t,left_seq=a,joined_seq=b,realm_before=1,realm_after=1,class_before=resumed_role,class_after=resumed_role,
          ticket_reissued_automatically=False);completed.append(case)
    case='lifecycle/death';t=w.start(A,case);a=w.emit('death',w.id(A));b=w.emit('respawn',w.id(A))
    w.end(A,t,realm='articuno',death_seq=a,respawn_seq=b,return_feet=centre(COURTS['articuno'][1]),
          same_realm=True,old_ticket_closed=True,old_nonce=303,post_nonce=None,death_count_before=0,
          death_count_after=1,no_console_kill_or_tp=True)
    completed.append(case)
    w.emit('checkpoint',{'final':True,'completed':sorted(completed)})
    return w.records

def resign(rs):
    previous=ZERO
    for r in rs:
        r['event']['prev']=previous
        r['mac']=hmac.new(KEY,raw(r['event']),sha256).hexdigest();previous=sha256(raw(r)).hexdigest()

def test():
    rs=complete_fixture()
    def accept(records,scope=TRUST):
        with TemporaryDirectory() as td:
            path=Path(td)/'ledger.jsonl';path.write_bytes(b'\n'.join(map(raw,records))+b'\n')
            return check(path,scope,KEY)
    summary=accept(rs)
    assert summary['fixture_verified'] and not summary['authenticated_client_verified'] and len(summary['completed'])==19
    assert not accept(rs[:15])['fixture_verified'] and accept(rs[:15])['pending']
    assert accept(complete_fixture(role=5,rejected=6))['fixture_verified'] # Guardian may be a rejected attempt
    assert not accept(rs[:-1])['fixture_verified'] # full activity is not a sealed audit
    for change in ('tamper','console','replay','wrong_level','gps','untrusted_mode','op','rejoin','reserved_role','rejoin_class_drift','closed_nonce_replay'):
        bad=deepcopy(rs);scope=TRUST
        source=next(r for r in bad if r['event']['type']=='intent')
        room=next(r for r in bad if r['event']['type']=='result' and r['event']['payload']['observed'].get('site'))
        if change=='tamper':source['event']['payload']['command']='fake'
        if change=='console':source['event']['source']='server-console';resign(bad)
        if change=='replay':bad.insert(3,bad[2])
        if change=='wrong_level':room['event']['payload']['observed']['level']=2;resign(bad)
        if change=='gps':room['event']['payload']['observed']['samples'][0]['feet']=[0,0,0];resign(bad)
        if change=='untrusted_mode':scope=dict(TRUST,mode='authenticated')
        if change=='op':bad[1]['event']['payload']['operator']=True;resign(bad)
        if change=='reserved_role':bad=complete_fixture(role=6,rejected=5)
        if change=='rejoin_class_drift':bad=complete_fixture(role=3,rejoin_role=2)
        if change=='closed_nonce_replay':
            rooms=[r['event']['payload']['observed'] for r in bad
                   if r['event']['type']=='result' and 'site' in r['event']['payload']['observed']]
            rooms[1]['nonce']=rooms[0]['nonce'];resign(bad)
        if change=='rejoin':
            result=next(r for r in bad if r['event']['type']=='result' and 'joined_seq' in r['event']['payload']['observed'])
            result['event']['payload']['observed']['joined_seq']=1;resign(bad)
        try:accept(bad,scope)
        except Invalid:pass
        else:raise AssertionError(change)
    print('19 fixture cases; no authenticated proof; reserved class, class drift, closed room nonce replay and invalid events rejected')

if __name__=='__main__':test()
