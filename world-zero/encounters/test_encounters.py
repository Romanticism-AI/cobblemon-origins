"""Executable offline verification of native-boundary, idempotency and authoring."""
import sqlite3
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from compile_encounters import compile_contracts
from scheduler import Scheduler,Proof,Participant,catalog,PHASES,SOURCES

def player(i,level=10,realm='articuno'):
    return Participant(i,level,realm)

def prepare_fixture(s,dungeon,world,group,start):
    run=s.open(dungeon,world,group,start,start+100)
    actor=group[0].player
    for i in range(3):
        at=start+i
        assert s.record(Proof(run+str(i),run,actor,PHASES[i],SOURCES[i],at),world,at)=='advanced'
    assert s.bind_native_entity(run,run+'-entity',world,start+3)
    return run


def finish_fixture(s,run,world,players,start,*,egg=False):
    actor=players[0]
    win=Proof(run+'-win',run,actor,'guardian','native-victory',start,run+'-entity',tuple(players))
    assert s.record(win,world,start)=='advanced'
    if egg:
        ceremony=Proof(run+'-egg',run,actor,'egg','server-ritual',start+1,participants=tuple(players))
        assert s.record(ceremony,world,start+1)=='advanced'
    for i,member in enumerate(players):
        at=start+2
        end=Proof(run+'-return-'+member,run,member,'return','server-spatial',at)
        assert s.record(end,world,at)==('complete' if i==len(players)-1 else 'return-witnessed')
        assert s.record(end,world,at)=='repeat'


def visit_fixture(s,dungeon,world,group,start):
    finish_fixture(s,prepare_fixture(s,dungeon,world,group,start),world,[p.player for p in group],start+4)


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
        try:s.open('moraine','world',[player('A')],10,300)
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
        old=s.claim(23,28);assert old.payload[2:] == ('A','fixture-token')
        assert s.claim(24,29) is None
        s.close()
        t=Scheduler(db,cfg,fixture=True)
        new=t.claim(29,34)
        assert new.payload==old.payload and t.acknowledge(new,'sink-ok',now=29)
        assert t.acknowledge(old.receipt,'sink-ok') and not t.acknowledge(old.receipt,'different-response')
        assert t.claim(35,40) is None
        expired=t.open('moraine','world',[player('B')],20,30)
        assert t.leave(expired,'B',31)=='unblocked'
        visit_fixture(t,'moraine','world',[player('B')],32)
        visit_fixture(t,'iceglass','world',[player('A'),player('B')],41)
        alpha=t.open('whiteout','world',[player('A'),player('B')],80,120)
        for i in range(3):
            assert t.record(Proof('a'+str(i),alpha,'A',PHASES[i],SOURCES[i],80+i),'world',89)=='advanced'
        assert t.bind_native_entity(alpha,'alpha-1','world',90)
        assert t.record(Proof('aw',alpha,'A','guardian','native-victory',91,'alpha-1',('A','B')),'world',91)=='advanced'
        assert t.record(Proof('f',alpha,'A','return','server-spatial',91),'world',91)=='rejected'
        assert t.record(Proof('e',alpha,'A','egg','server-ritual',92,participants=('A',)),'world',92)=='rejected'
        assert t.record(Proof('e',alpha,'A','egg','server-ritual',92,participants=('A','B')),'world',92)=='advanced'
        assert t.record(Proof('f',alpha,'A','return','server-spatial',93),'world',93)=='return-witnessed'
        assert t.record(Proof('f2',alpha,'B','return','server-spatial',94),'world',94)=='complete'
        assert t.claim(100,120) is None  # no policy, no implicit payout
        t.close()

def test_prerequisites():
    def denied(s,dungeon,world,group,now):
        try:s.open(dungeon,world,group,now,now+70)
        except PermissionError:return
        raise AssertionError('milestone prerequisite bypassed')

    with TemporaryDirectory() as d:
        db=Path(d)/'progress.db'; cfg=catalog()
        for realm,starter,mid,capstone in (
            ('articuno','moraine','iceglass','whiteout'),
            ('zapdos','reedglass','fulgar','thunderhead'),
            ('moltres','cinderline','blackglass','ashencrown'),
        ):
            a,b,c=[player(realm+str(i),10,realm) for i in range(3)]
            s=Scheduler(db,cfg,fixture=True)
            denied(s,mid,'world',[a],1)
            denied(s,capstone,'world',[a,b],1)
            first=prepare_fixture(s,starter,'world',[a,b],10)
            incomplete=Proof(first+'-win',first,a.player,'guardian','native-victory',14,first+'-entity',(a.player,))
            assert s.record(incomplete,'world',14)=='advanced'
            denied(s,mid,'world',[a],15)  # victory without return
            returned=Proof(first+'-return',first,a.player,'return','server-spatial',16)
            assert s.record(returned,'world',16)=='complete'
            assert not s.db.execute('SELECT 1 FROM outbox').fetchone()
            denied(s,mid,'world',[b],17)  # spectator cannot inherit the clear
            denied(s,mid,'other-world',[a],17)
            denied(s,mid,'world',[a],15)  # cannot use a later completion
            denied(s,mid,'world',[player(a.player,5,realm)],17)
            visit_fixture(s,starter,'world',[b],20)
            visit_fixture(s,mid,'world',[a],30)
            denied(s,capstone,'world',[a,b],40)
            denied(s,capstone,'world',[a,c],40)
            visit_fixture(s,mid,'world',[b],45)
            s.close()
            s=Scheduler(db,cfg,fixture=True)
            end=prepare_fixture(s,capstone,'world',[a,b],60)
            finish_fixture(s,end,'world',[a.player,b.player],64,egg=True)
            assert s.db.execute(
                'SELECT count(*) FROM milestone_clears WHERE dungeon=? AND world=?',
                (capstone,'world'),
            ).fetchone()==(2,)
            assert s.claim(70,80) is None
            s.close()


def test_independent_returns():
    with TemporaryDirectory() as d:
        db=Path(d)/'independent.db'; cfg=catalog()
        for first,last in (('A','B'),('B','A')):
            world=f'world-{first}'
            s=Scheduler(db,cfg,fixture=True)
            run=prepare_fixture(s,'moraine',world,[player('A'),player('B')],10)
            win=Proof(run+'-win',run,first,'guardian','native-victory',14,run+'-entity',('A','B'))
            assert s.record(win,world,14)=='advanced'
            home=Proof(run+'-first',run,first,'return','server-spatial',15)
            assert s.record(home,world,15)=='return-witnessed'
            assert s.record(Proof(run+'-dup',run,first,'return','server-spatial',16),world,16)=='rejected'
            assert not s.db.execute('SELECT 1 FROM milestone_clears WHERE world=?',(world,)).fetchone()
            s.close()
            s=Scheduler(db,cfg,fixture=True)
            assert s.record(home,world,17)=='repeat'
            last_step=Proof(run+'-last',run,last,'return','server-spatial',17)
            assert s.record(last_step,'other-world',17)=='rejected'
            assert s.record(last_step,world,17)=='complete'
            assert dict(s.db.execute('SELECT player,return_event FROM milestone_clears WHERE world=?',(world,)))=={
                first:home.event_id,last:last_step.event_id}
            # The first player cannot use the credit at a time before group settlement.
            try:s.open('iceglass',world,[player(first)],16,50)
            except PermissionError:pass
            else:raise AssertionError('partial progress escaped its pending party')
            followup=s.open('iceglass',world,[player(first)],17,50)
            s.leave(followup,first,18)
            s.close()

        s=Scheduler(db,cfg,fixture=True)
        world='departure'
        run=s.open('moraine',world,[player('A'),player('B')],24,50,'fixture-token')
        for i in range(3):
            assert s.record(Proof(run+str(i),run,'A',PHASES[i],SOURCES[i],24+i),world,24+i)=='advanced'
        assert s.bind_native_entity(run,run+'-entity',world,27)
        assert s.record(Proof(run+'-win',run,'A','guardian','native-victory',28,run+'-entity',('A','B')),world,28)=='advanced'
        assert s.record(Proof(run+'-return',run,'A','return','server-spatial',29),world,29)=='return-witnessed'
        assert s.claim(29,35) is None
        assert s.leave(run,'B',30)=='unblocked'
        assert s.claim(30,35).payload[2:]==('A','fixture-token')
        assert s.claim(30,35) is None
        # Simulate older non-attributable fixture credit: a return-event pointer alone is insufficient.
        s.db.execute('INSERT INTO milestone_clears VALUES(?,?,?,?,?,?,?)',
                     (world,'moraine','B',run,run+'-win',run+'-return',29))
        s.db.commit()
        try:s.open('iceglass',world,[player('B')],31,50)
        except PermissionError:pass
        else:raise AssertionError('legacy proof credited somebody who never returned')
        visit_fixture(s,'moraine',world,[player('B')],32)
        assert s.open('iceglass',world,[player('B')],39,80)
        s.close()


def test_reward_dispatch_fairness():
    def earn(s,who,at):
        w='private-world'
        run=s.open('moraine',w,[player(who,3)],at,at+20,'fixture-policy')
        for i in range(3):
            assert s.record(Proof(run+str(i),run,who,PHASES[i],SOURCES[i],at+i),w,at+i)=='advanced'
        assert s.bind_native_entity(run,run+'-entity',w,at+3)
        finish_fixture(s,run,w,[who],at+3)
        return run

    with TemporaryDirectory() as d:
        db=Path(d)/'fair.sqlite'
        s=Scheduler(db,catalog(),fixture=True)
        earn(s,'A',1)
        earn(s,'B',10)
        first=s.claim(16,20)
        second=s.claim(21,26)
        assert first and first.payload[2:] == ('A','fixture-policy')
        assert second and second.payload[2:] == ('B','fixture-policy')
        assert s.acknowledge(second,'B-delivered',now=21)
        earn(s,'C',30)
        s.close()
        s=Scheduler(db,catalog(),fixture=True)
        retry=s.claim(40,45)
        assert retry.payload==first.payload
        assert s.acknowledge(retry,'A-delivered',now=40)
        third=s.claim(40,47)
        assert third and third.payload[2:] == ('C','fixture-policy')
        assert s.acknowledge(third,'C-delivered',now=40)
        assert not s.acknowledge(third.receipt,'second-different-delivery')
        assert s.claim(50,60) is None
        earn(s,'E',51)
        earn(s,'F',60)
        s.close()

        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier
        joined=Barrier(2)
        def simultaneous_claim():
            worker=Scheduler(db,catalog(),fixture=True)
            try:
                joined.wait(timeout=5)
                return worker.claim(66,75)
            finally:
                worker.close()
        with ThreadPoolExecutor(2) as pool:
            results=[pool.submit(simultaneous_claim) for _ in range(2)]
            assert {item.result(timeout=10).player for item in results}=={'E','F'}

    with TemporaryDirectory() as d:
        db=Path(d)/'previous-format.sqlite'
        seed=Scheduler(db,catalog(),fixture=True)
        a,b=earn(seed,'A',1),earn(seed,'B',2)
        seed.close()
        with sqlite3.connect(db) as old:
            old.execute('DROP TABLE outbox')
            old.execute('CREATE TABLE outbox(id TEXT PRIMARY KEY, run TEXT, player TEXT, policy TEXT, delivery TEXT, lease_until INTEGER)')
            old.executemany('INSERT INTO outbox VALUES(?,?,?,?,?,?)',[
                ('old-A',a,'A','fixture-policy',None,30),
                ('old-B',b,'B','fixture-policy',None,None),
                ('old-Orphan','no-reviewed-run','C','fixture-policy',None,None),
                ('old-Done','Done-run','D','fixture-policy','delivered',None),
            ])
        s=Scheduler(db,catalog(),fixture=True)
        assert not s.acknowledge('old-A','late-unattested-lease')
        lease=s.claim(10,15)
        assert lease.payload==('old-B',b,'B','fixture-policy')
        assert s.acknowledge(lease,'delivered',now=10)
        assert s.claim(25,29) is None
        assert s.claim(30,35).payload==('old-A',a,'A','fixture-policy')
        assert s.acknowledge('old-Done','delivered')
        assert not s.acknowledge('old-Done','replaced')
        lease=s.claim(35,40)  # pending real A is safely retryable
        assert lease is not None and s.acknowledge(lease,'delivered',now=35)
        assert s.claim(40,45) is None  # old orphan stays inert, never adopted
        s.close()


def test_no_optional_admission_gate(world):
    from copy import deepcopy
    from unittest.mock import patch

    cfg=catalog()
    for i,d in enumerate(cfg['dungeons']):
        for patch_scope,extra in (
                ('admission', {'rareDrop':'amber_plumage'}),
                ('admission', {'requiresAny':['glacial_shard']}),
                ('admission', {'power':'gear_score'}),
                ('admission', {'profession':'master_miner'}),
                ('admission', {'currencyCost':10}),
                ('admission', {'minimumLevel':d['level']+1}),
                ('dungeon', {'entryCost':{'rare':'geodude_knuckle'}}),
                ('dungeon', {'rewardPolicy':'unlock_requires_reward'}),
        ):
            altered=deepcopy(cfg); entry=altered['dungeons'][i]
            (entry['admission'] if patch_scope=='admission' else entry).update(extra)
            with TemporaryDirectory() as tmp:
                db=Path(tmp)/'refused.sqlite'
                try:Scheduler(db,altered,fixture=True)
                except ValueError:pass
                else:raise AssertionError(('admission accepted',d['id'],extra))
                assert not db.exists(), 'must reject before creating any durable state'

    for ext in ({'entryCosts':['signature_item']}, {'admission':{'currencyCost':10}}):
        with TemporaryDirectory() as tmp:
            db=Path(tmp)/'global-cost.sqlite'
            try:Scheduler(db,{**cfg,**ext},fixture=True)
            except ValueError:pass
            else:raise AssertionError('global admission fee accepted')
            assert not db.exists()

    # The CLI compiler reads the same gate-checked catalog. A direct file edit
    # is refused even if it affects a level-10 room not emitted by this compiler.
    source=Path(__file__).with_name('milestones.json').read_text()
    before,sep,after=source.rpartition('"profession": "optional_nonblocking"')
    assert sep
    drift=before+'"profession": "requires_drop"'+after
    with patch.object(Path,'read_text',return_value=drift):
        try:compile_contracts(world)
        except ValueError:pass
        else:raise AssertionError('compiler exported catalog with a mandatory profession')
    duplicate=source.replace('"scope": "frozen_roster"', '"scope": "requires_item", "scope": "frozen_roster"',1)
    with patch.object(Path,'read_text',return_value=duplicate):
        try:catalog()
        except ValueError:pass
        else:raise AssertionError('duplicate admission key accepted')
    assert len(compile_contracts(world)['contracts'])==3

if __name__=='__main__':
    test_match(Path(sys.argv[1]))
    test_durable()
    test_prerequisites()
    test_independent_returns()
    test_reward_dispatch_fairness()
    test_no_optional_admission_gate(Path(sys.argv[1]))
    print('9 authored anchors; 3 dormant plans; native rejection, alpha-plus-egg, idempotent receipt/restart, all 3 prerequisite paths, and fail-closed optional-cost guard PASS')
