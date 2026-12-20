"""Offline regressions for parties left without enough eligible witnesses."""
from pathlib import Path
from tempfile import TemporaryDirectory

from scheduler import Participant, Proof, Scheduler, catalog
from test_encounters import prepare_fixture, visit_fixture


def whiteout(s, world):
    party=[Participant(name,10,'articuno') for name in ('A','B','C')]
    visit_fixture(s,'moraine',world,party,0)
    visit_fixture(s,'iceglass',world,party,10)
    return party, prepare_fixture(s,'whiteout',world,party,20)


def test_guardian_or_egg_cohort_becomes_impossible():
    for after_egg in (False,True):
        with TemporaryDirectory() as tmp:
            db=Path(tmp)/'departure.sqlite'
            s=Scheduler(db,catalog(),fixture=True)
            world='fixture:articuno'
            party,run=whiteout(s,world)
            # C has not earned the guardian if still awaiting the egg. In
            # the second case C fought, but did not witness the frozen egg.
            fighters=('A','B','C') if after_egg else ('A','B')
            assert s.record(Proof('win',run,'A','guardian','native-victory',24,
                                  run+'-entity',fighters),world,24)=='advanced'
            if after_egg:
                assert s.record(Proof('egg',run,'A','egg','server-ritual',25,
                                      participants=('A','B')),world,25)=='advanced'
                assert s.record(Proof('early-return',run,'A','return','server-spatial',26),
                                world,26)=='return-witnessed'
            assert s.leave(run,'B',27)=='unblocked'
            s.close()
            s=Scheduler(db,catalog(),fixture=True)
            assert s.db.execute('SELECT status FROM runs WHERE id=?',(run,)).fetchone()==('abandoned',)
            assert not s.db.execute('SELECT 1 FROM roster WHERE run=? AND present=1',(run,)).fetchone()
            assert not s.db.execute('SELECT 1 FROM milestone_clears WHERE run=?',(run,)).fetchone()
            assert not s.db.execute('SELECT 1 FROM egg_seals WHERE run=? AND sealed=1',(run,)).fetchone()
            assert s.claim(28,40) is None
            # Qualified and unqualified survivors may immediately re-enroll.
            assert s.open('whiteout',world,[party[0],party[2]],28,100)
            s.close()


def test_still_viable_commit_after_departure():
    with TemporaryDirectory() as tmp:
        s=Scheduler(Path(tmp)/'viable.sqlite',catalog(),fixture=True)
        world='fixture:articuno'
        _,run=whiteout(s,world)
        assert s.record(Proof('win',run,'A','guardian','native-victory',24,
                              run+'-entity',('A','B','C')),world,24)=='advanced'
        assert s.record(Proof('egg',run,'A','egg','server-ritual',25,
                              participants=('A','B','C')),world,25)=='advanced'
        for who,tick in (('A',26),('C',27)):
            assert s.record(Proof(who+'-return',run,who,'return','server-spatial',tick),
                            world,tick)=='return-witnessed'
        assert s.leave(run,'B',28)=='unblocked'
        assert s.db.execute('SELECT status FROM runs WHERE id=?',(run,)).fetchone()==('complete',)
        assert s.db.execute('SELECT player FROM milestone_clears WHERE run=? ORDER BY player',
                            (run,)).fetchall()==[('A',),('C',)]
        assert s.db.execute('SELECT sealed FROM egg_seals WHERE run=?',(run,)).fetchone()==(1,)
        s.close()


if __name__=='__main__':
    test_guardian_or_egg_cohort_becomes_impossible()
    test_still_viable_commit_after_departure()
    print('Guardian departure: three durable cohort cases passed')
