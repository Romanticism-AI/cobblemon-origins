"""Executable offline verification of native-boundary, idempotency and authoring."""
import sqlite3
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from compile_encounters import compile_contracts
from scheduler import Scheduler,Proof,Participant,catalog,PHASES,SOURCES

def player(i,level=10,realm='articuno'):
    return Participant(i,level,realm)

def test_match(world):
    cfg=compile_contracts(world,{'zapdos':(1024,16),'moltres':(-1024,0)})
    c={k['id']:k for k in cfg['contracts']}
    assert set(c)=={'moraine','reedglass','cinderline'}
    assert c['moraine']['localAnchors']['return']==(145,73,385)
    assert c['reedglass']['worldAnchors']['return']==(1239,73,381)
    assert c['cinderline']['localAnchors']['return']==(57,53,288)
    assert all(not q['activation'] and not q['placementVerified'] and not q['guardianAuthored'] for q in c.values())
    try:compile_contracts(world,{'moltres':(1,0)})
    except ValueError:pass
    else:raise AssertionError('unreviewable offset')

def test_durable():
    with TemporaryDirectory() as d:
        db=Path(d)/'encounters.db'; cfg=catalog()
        closed=Scheduler(db,cfg)
        try:closed.open('moraine','world',[player('A')],10,300)
        except PermissionError:pass
        else:raise AssertionError('live activation possible')
        closed.close()
        s=Scheduler(db,cfg,fixture=True)
        for party in ([player('B',2)],[player('B',3,'moltres')]):
            try:s.open('moraine','world',party,10,300)
            except PermissionError:pass
            else:raise AssertionError('level/realm gate bypass')
        run=s.open('moraine','world',[player('A'),player('B')],10,300,'fixture-token')
        try:s.open('iceglass','world',[player('A')],10,300)
        except sqlite3.IntegrityError:pass
        else:raise AssertionError('duplicate seat')
        bad=Proof('x',run,'A','prepare','server-spatial',9)
        assert s.record(bad,'world',11)=='rejected'
        for i in range(3):
            p=Proof(str(i),run,'A',PHASES[i],SOURCES[i],10+i)
            assert s.record(p,'wrong-world',20)=='rejected'
            assert s.record(p,'world',20)=='advanced' and s.record(p,'world',20)=='repeat'
        assert s.bind_native_entity(run,'battle-1','world',20)
        no=Proof('u',run,'A','guardian','display-hit',21,'battle-1',('A',))
        wrong=Proof('u',run,'A','guardian','native-victory',21,'other-battle',('A',))
        outsider=Proof('u',run,'A','guardian','native-victory',21,'battle-1',('A','C'))
        for p in (no,wrong,outsider):assert s.record(p,'world',21)=='rejected'
        win=Proof('win',run,'A','guardian','native-victory',21,'battle-1',('A',))
        assert s.record(win,'world',21)=='advanced'
        assert s.record(Proof('r',run,'B','return','server-spatial',22),'world',22)=='rejected'
        end=Proof('r',run,'A','return','server-spatial',22)
        assert s.record(end,'world',22)=='complete' and s.record(end,'world',22)=='repeat'
        old=s.claim(23,28);assert old[2:] == ('A','fixture-token')
        assert s.claim(24,29) is None
        s.close()
        t=Scheduler(db,cfg,fixture=True)
        assert t.claim(29,34)==old and t.acknowledge(old[0],'sink-ok')
        assert t.acknowledge(old[0],'sink-ok') and not t.acknowledge(old[0],'different-response')
        assert t.claim(35,40) is None
        expired=t.open('moraine','world',[player('B')],20,30)
        assert t.leave(expired,'B',31)=='unblocked'
        alpha=t.open('whiteout','world',[player('A'),player('B')],80,120)
        for i in range(3):
            assert t.record(Proof('a'+str(i),alpha,'A',PHASES[i],SOURCES[i],80+i),'world',89)=='advanced'
        assert t.bind_native_entity(alpha,'alpha-1','world',90)
        assert t.record(Proof('aw',alpha,'A','guardian','native-victory',91,'alpha-1',('A','B')),'world',91)=='advanced'
        assert t.record(Proof('f',alpha,'A','return','server-spatial',91),'world',91)=='rejected'
        assert t.record(Proof('e',alpha,'A','egg','server-ritual',92,participants=('A',)),'world',92)=='rejected'
        assert t.record(Proof('e',alpha,'A','egg','server-ritual',92,participants=('A','B')),'world',92)=='advanced'
        assert t.record(Proof('f',alpha,'A','return','server-spatial',93),'world',93)=='complete'
        assert t.claim(100,120) is None  # no policy, no implicit payout
        t.close()

if __name__=='__main__':
    test_match(Path(sys.argv[1]))
    test_durable()
    print('9 authored anchors; 3 dormant plans; native rejection, alpha-plus-egg, idempotent receipt/restart PASS')
