"""Persistent Alpha/egg/ownership: tests do not activate Minecraft."""
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from ownership_gate import OwnershipGate,OwnershipProof
from scheduler import Scheduler,Participant,Proof,catalog
from test_encounters import visit_fixture

def attempt(s,suffix,players=('A','B'),world='world'):
    group=[Participant(p,10,'articuno') for p in players]
    visit_fixture(s,'moraine',world,group,0)
    visit_fixture(s,'iceglass',world,group,6)
    run=s.open('whiteout',world,group,12,100)
    for i,(phase,source) in enumerate([('prepare','server-spatial'),('test','server-mechanic'),('combine','server-mechanic')]):
        assert s.record(Proof(suffix+str(i),run,players[0],phase,source,12+i),world,14)=='advanced'
    assert s.bind_native_entity(run,suffix+'-real-uuid',world,14)
    return run

def main():
    cfg=catalog()
    with TemporaryDirectory() as d:
        path=Path(d)/'authority.db'
        s=Scheduler(path,cfg,fixture=True)
        gate=OwnershipGate(s,[('world','articuno','test-policy')])
        run=attempt(s,'one')
        p=OwnershipProof('claim-1','world','articuno','verified-faction',run,'egg-1','test-policy')
        assert gate.claim(p)=='rejected'  # no victory, no egg
        win=Proof('native-1',run,'A','guardian','native-victory',15,'one-real-uuid',('A','B'))
        assert s.record(replace(win,source='display-hit'),'world',15)=='rejected'
        assert s.record(win,'wrong-world',15)=='rejected'
        assert s.record(win,'world',15)=='advanced'
        assert gate.claim(p)=='rejected'
        egg=Proof('egg-1',run,'A','egg','server-ritual',16,participants=('A','B'))
        assert s.record(replace(egg,participants=('A','outsider')),'world',16)=='rejected'
        assert s.record(egg,'world',16)=='advanced'
        assert gate.claim(p)=='rejected'  # unsealed before required return
        assert s.record(Proof('return-1',run,'A','return','server-spatial',17),'world',17)=='return-witnessed'
        assert gate.claim(p)=='rejected'
        assert s.record(Proof('return-2',run,'B','return','server-spatial',18),'world',18)=='complete'
        assert gate.claim(replace(p,policy='unapproved'))=='rejected'
        assert gate.claim(replace(p,source='datapack-display'))=='rejected'
        assert gate.claim(replace(p,egg_event='other-egg'))=='rejected'
        assert gate.claim(p)=='settled'
        assert gate.claim(p)=='repeat'
        assert gate.claim(replace(p,faction='different'))=='conflict'
        answer=gate.entitlement('world','articuno','verified-faction')
        assert answer and not gate.entitlement('world','articuno','other')
        assert not gate.entitlement('other','articuno','verified-faction')
        assert s.claim(30,40) is None  # faction entitlement != personal payout
        # Losing a witness cannot be papered over by another present fighter.
        more=attempt(s,'three',('C','D','E'))
        assert s.record(Proof('w3',more,'C','guardian','native-victory',15,
                              'three-real-uuid',('C','D','E')),'world',15)=='advanced'
        assert s.record(Proof('e3',more,'C','egg','server-ritual',16,
                              participants=('C','D')),'world',16)=='advanced'
        assert s.leave(more,'D',17)=='unblocked'
        assert s.record(Proof('r3',more,'C','return','server-spatial',18),'world',18)=='rejected'
        # A second credible Alpha cannot silently transfer owned faction.
        rival=attempt(s,'rival',('F','G'))
        assert s.record(Proof('wr',rival,'F','guardian','native-victory',15,
                              'rival-real-uuid',('F','G')),'world',15)=='advanced'
        assert s.record(Proof('er',rival,'F','egg','server-ritual',16,
                              participants=('F','G')),'world',16)=='advanced'
        assert s.record(Proof('rr',rival,'G','return','server-spatial',17),'world',17)=='return-witnessed'
        assert s.record(Proof('rr2',rival,'F','return','server-spatial',18),'world',18)=='complete'
        assert gate.claim(OwnershipProof('rival-event','world','articuno','rival',rival,'er','test-policy'))=='conflict'
        s.close()
        reopened=Scheduler(path,cfg,fixture=True)
        reg=OwnershipGate(reopened,[('world','articuno','test-policy')])
        assert reg.claim(p)=='repeat'
        assert reg.entitlement('world','articuno','verified-faction')==answer
        assert OwnershipGate(reopened).entitlement('world','articuno','verified-faction') is None
        assert reopened.db.execute('SELECT count(*) FROM boon_entitlement').fetchone()==(1,)
        reopened.close()
        live=Scheduler(path,cfg)
        try:OwnershipGate(live,[('world','articuno','test-policy')]).entitlement('world','articuno','verified-faction')
        except PermissionError:pass
        else:raise AssertionError('live side effect exposed')
        live.close()
    print('Native boundary, Alpha→egg→return, witness loss, wrong faction/realm, duplicate claim and restart PASS')

if __name__=='__main__':main()
