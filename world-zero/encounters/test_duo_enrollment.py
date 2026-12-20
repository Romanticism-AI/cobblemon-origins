"""SQLite restart, concurrent enrollment and authority boundary tests."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from duo_enrollment import DuoEnrollment,Request,ReturnSeat
from scheduler import Scheduler,Participant,Proof,PHASES,SOURCES,catalog

def pair(a='A',b='B',realm='articuno',level=3):
    return (Participant(a,level,realm),Participant(b,level,realm))

def req(event='request-1',**kw):
    return replace(Request(event,'lab-world','clock-a','authority-group-a',1,
                           'articuno','moraine',pair(),120),**kw)

def check():
    with TemporaryDirectory() as d:
        data=Path(d)/'duo.db';cfg=catalog()
        normal=Scheduler(data,cfg)
        for s,fixture in [(normal,False),(normal,True)]:
            try:DuoEnrollment(s,fixture=fixture)
            except PermissionError:pass
            else:raise AssertionError('live enrollment')
        normal.close()
        s=Scheduler(data,cfg,fixture=True);en=DuoEnrollment(s,fixture=True)
        for bad in [req(players=pair(realm='zapdos')),req(players=pair('A','A')),
                    req(players=pair(level=2)),req(site='iceglass'),
                    req(provenance='client-asserted')]:
            try:en.admit(bad,100)
            except PermissionError:pass
            else:raise AssertionError(('invalid authority',bad))
        status,grant=en.admit(req(),100)
        a,b=grant.members
        assert status=='created' and a.ticket==b.ticket and a.group==b.group
        assert a.role==1 and b.role==2 and a.site==1 and b.expires==120
        assert a.scores()=={'ogp_group':a.group,'ogp_run':a.ticket,'ogp_role':1,'ogp_site':1,'ogp_expires':120}
        assert en.admit(req(),111)==('repeat',grant)
        assert en.admit(req(players=tuple(reversed(pair()))),111)==('conflict',None)
        assert en.admit(req('stress',membership_revision=2),111)==('occupied',None)
        criteria=dict(ticket=a.ticket,world='lab-world',realm='articuno',
                      epoch='clock-a',revision=1,player='A',now=111)
        assert en.resolve(**criteria)==grant
        for change in [dict(player='X'),dict(world='v'),dict(realm='moltres'),
                       dict(revision=2),dict(epoch='clock-b'),dict(now=80)]:
            assert en.resolve(**{**criteria,**change}) is None
        # Failed cross-group insert cannot leave an orphan open scheduler run.
        assert en.admit(req('cross-group',source_group='authority-group-b',players=pair('A','C')),111)==('occupied',None)
        assert s.db.execute('SELECT count(*) FROM runs').fetchone()==(1,)
        assert s.db.execute('SELECT count(*) FROM duo_groups').fetchone()==(1,)
        s.close()
        s=Scheduler(data,cfg,fixture=True);en=DuoEnrollment(s,fixture=True)
        assert en.admit(req(),119)==('repeat',grant)
        assert en.admit(req('later',clock_epoch='clock-b',expires=500),120)==('conflict',None)
        assert en.admit(req(),120)==('stale',None)
        assert en.admit(req('substitute',players=pair('A','C'),expires=150),121)==('conflict',None)
        newer=req('same-pair-new-attempt',players=pair(),membership_revision=2,expires=155)
        status,fresh=en.admit(newer,121)
        assert status=='created' and fresh.ticket>grant.ticket and fresh.run!=grant.run
        assert en.revoke(ticket=fresh.ticket,world='lab-world',source_group='authority-group-a',
                         epoch='clock-a',revision=1,now=122) is False
        assert en.revoke(ticket=fresh.ticket,world='lab-world',source_group='authority-group-a',
                         epoch='clock-a',revision=2,now=122)
        assert en.admit(newer,123)==('stale',None)
        assert en.admit(req('rollback',expires=150),124)==('conflict',None)
        # A separate clock cannot expire this world's running seats.
        status,x=en.admit(req('new',membership_revision=2,expires=200),125)
        assert status=='created'
        assert en.admit(req('another-world',world='other',clock_epoch='other-clock',
            source_group='other-group',players=pair('G','H'),expires=2000),900)[0]=='created'
        assert en.resolve(ticket=x.ticket,world='lab-world',realm='articuno',
            epoch='clock-a',revision=2,player='B',now=126)==x
        assert not s.db.execute('SELECT 1 FROM outbox').fetchone()
        assert s.db.execute('SELECT stage,victory_event FROM runs WHERE id=?',(x.run,)).fetchone()==(0,None)
        s.close()

def concurrent_check():
    with TemporaryDirectory() as d:
        p=Path(d)/'concurrent.db'
        j=Scheduler(p,catalog(),fixture=True);DuoEnrollment(j,fixture=True);j.close()
        def call(_):
            s=Scheduler(p,catalog(),fixture=True)
            try:return DuoEnrollment(s,fixture=True).admit(req(),101)
            finally:s.close()
        with ThreadPoolExecutor(max_workers=4) as pool:out=list(pool.map(call,range(8)))
        assert sum(status=='created' for status,_ in out)==1
        assert all(result==out[0][1] for _,result in out)
        j=Scheduler(p,catalog(),fixture=True)
        assert j.db.execute('SELECT count(*) FROM runs').fetchone()==(1,)
        assert j.db.execute('SELECT count(*) FROM duo_seats').fetchone()==(2,)
        j.close()

def departed_pair_check():
    with TemporaryDirectory() as d:
        path=Path(d)/'duo.db';world='lab-world'
        s=Scheduler(path,catalog(),fixture=True)
        en=DuoEnrollment(s,fixture=True)
        _,old=en.admit(req(),100)
        for i,(phase,source) in enumerate(zip(PHASES[:3],SOURCES[:3])):
            at=101+i
            assert s.record(Proof(old.run+phase,old.run,'A',phase,source,at),world,at)=='advanced'
        assert s.bind_native_entity(old.run,'first-guardian',world,104)
        assert s.record(Proof('only-one-fought',old.run,'A','guardian','native-victory',105,
                              'first-guardian',('A',)),world,105)=='rejected'
        assert s.record(Proof('both-won',old.run,'A','guardian','native-victory',105,
                              'first-guardian',('A','B')),world,105)=='advanced'
        assert s.record(Proof('a-return',old.run,'A','return','server-spatial',106),world,106)=='return-witnessed'
        assert s.leave(old.run,'B',107)=='unblocked'
        s.close()

        s=Scheduler(path,catalog(),fixture=True);en=DuoEnrollment(s,fixture=True)
        assert s.db.execute('SELECT status FROM runs WHERE id=?',(old.run,)).fetchone()==('abandoned',)
        assert s.db.execute('SELECT count(*) FROM milestone_clears WHERE run=?',(old.run,)).fetchone()==(0,)
        assert en.admit(req(),108)==('stale',None)
        assert s.record(Proof('b-old-return',old.run,'B','return','server-spatial',109),world,109)=='rejected'
        status,new=en.admit(req('replacement',players=pair('A','C'),membership_revision=2,expires=140),110)
        assert status=='created' and new.ticket>old.ticket
        assert tuple((m.player,m.role) for m in new.members)==(('A',1),('C',2))
        assert en.revoke(ticket=old.ticket,world=world,source_group='authority-group-a',
                         epoch='clock-a',revision=1,now=111)
        assert en.resolve(ticket=new.ticket,world=world,realm='articuno',epoch='clock-a',
                          revision=2,player='A',now=112)==new
        s.close()

def retained_half_pair_check():
    with TemporaryDirectory() as d:
        path=Path(d)/'old.duo'
        s=Scheduler(path,catalog(),fixture=True);en=DuoEnrollment(s,fixture=True)
        _,old=en.admit(req(),100)
        with s.db:
            # The old enrollment format never recorded its strict party
            # requirement in the scheduler. Retain the old roster/ticket.
            s.db.execute('DELETE FROM strict_party_attempts WHERE run=?',(old.run,))
            s.db.execute("UPDATE roster SET present=0 WHERE run=? AND player='B'",(old.run,))
        s.close()
        s=Scheduler(path,catalog(),fixture=True);en=DuoEnrollment(s,fixture=True)
        assert s.db.execute('SELECT status FROM runs WHERE id=?',(old.run,)).fetchone()==('abandoned',)
        assert en.admit(req(),102)==('stale',None)
        assert en.admit(req('replacement-legacy',players=pair('A','C'),membership_revision=2),103)[0]=='created'
        assert s.db.execute('SELECT count(*) FROM duo_seats WHERE ticket=?',(old.ticket,)).fetchone()==(2,)
        s.close()


def revoke_cannot_predate_reissued_ticket():
    with TemporaryDirectory() as d:
        path=Path(d)/'rejoin.db';world='lab-world'
        s=Scheduler(path,catalog(),fixture=True);en=DuoEnrollment(s,fixture=True)
        _,old=en.admit(req(),100)
        assert s.leave(old.run,'B',105)=='unblocked'
        # Same original pair, group and membership revision, but a new run.
        status,fresh=en.admit(req('rejoined',expires=160),110)
        assert status=='created' and fresh.ticket>old.ticket
        assert s.record(Proof('new-prepare',fresh.run,'A','prepare','server-spatial',111),world,111)=='advanced'
        s.close()

        s=Scheduler(path,catalog(),fixture=True);en=DuoEnrollment(s,fixture=True)
        try:
            scope=dict(world=world,source_group='authority-group-a',epoch='clock-a',revision=1)
            assert en.revoke(ticket=old.ticket,now=105,**scope)
            assert en.revoke(ticket=fresh.ticket,now=105,**scope) is False, 'pre-issue invalidation ended rejoined duo'
            assert en.resolve(ticket=fresh.ticket,world=world,realm='articuno',
                              epoch='clock-a',revision=1,player='B',now=112)==fresh
            assert s.record(Proof('new-test',fresh.run,'B','test','server-mechanic',112),world,112)=='advanced'
            assert en.revoke(ticket=fresh.ticket,now=113,**scope)
            assert en.revoke(ticket=fresh.ticket,now=114,**scope)
            assert s.db.execute('SELECT stage,status FROM runs WHERE id=?',(fresh.run,)).fetchone()==(2,'abandoned')
        finally:s.close()


def expired_regular_room_cannot_strand_duo_after_restart():
    with TemporaryDirectory() as d:
        path=Path(d)/'regular-to-duo.db';world='lab-world'
        s=Scheduler(path,catalog(),fixture=True);DuoEnrollment(s,fixture=True)
        local=s.open('moraine',world,pair('A','C')[:1],100,110)
        unrelated=s.open('moraine',world,pair('H','I')[:1],100,110)
        foreign=s.open('moraine','foreign-world',pair('Y','Z')[:1],100,110)
        assert s.record(Proof('before-restart',local,'A','prepare','server-spatial',105),world,105)=='advanced'
        s.close()

        s=Scheduler(path,catalog(),fixture=True);en=DuoEnrollment(s,fixture=True)
        try:
            assert en.admit(req('too-soon'),109)==('occupied',None)
            assert en.admit(req('foreign-occupant',players=pair('A','Y')),110)==('occupied',None)
            status,fresh=en.admit(req('local-expired'),110)
            assert status=='created', 'expired normal room still locks returning duo seat'
            assert [(m.player,m.role) for m in fresh.members]==[('A',1),('B',2)]
            for run,want in [(local,'expired'),(unrelated,'running'),(foreign,'running')]:
                assert s.db.execute('SELECT status FROM runs WHERE id=?',(run,)).fetchone()==(want,)
            assert s.db.execute('SELECT run FROM proofs WHERE id=?',('before-restart',)).fetchone()==(local,)
            assert s.record(Proof('late-old-control',local,'A','test','server-mechanic',111),world,111)=='rejected'
            assert s.record(Proof('duo-start',fresh.run,'B','prepare','server-spatial',111),world,111)=='advanced'
        finally:s.close()


def earned_return_survives_partner_release_and_restart(corrupt=False):
    with TemporaryDirectory() as d:
        path=Path(d)/'earned-release.db';world='lab-world'
        s=Scheduler(path,catalog(),fixture=True);en=DuoEnrollment(s,fixture=True)
        _,trial=en.admit(req(),100)
        for i,(phase,source) in enumerate(zip(PHASES[:3],SOURCES[:3])):
            at=101+i
            assert s.record(Proof(trial.run+phase,trial.run,'A',phase,source,at),world,at)=='advanced'
        assert s.bind_native_entity(trial.run,'paired-moraine-guardian',world,104)
        assert s.record(Proof('pair-won',trial.run,'A','guardian','native-victory',105,
                              'paired-moraine-guardian',('A','B')),world,105)=='advanced'
        assert s.record(Proof('a-returned',trial.run,'A','return','server-spatial',106),world,106)=='return-witnessed'
        assert s.leave(trial.run,'A',107)=='unblocked'
        assert s.db.execute('SELECT status FROM runs WHERE id=?',(trial.run,)).fetchone()==('running',), 'earned seat release abandoned original duo'
        if corrupt:
            with s.db:s.db.execute('UPDATE proofs SET run=? WHERE id=?',('other-run','a-returned'))
        s.close()

        s=Scheduler(path,catalog(),fixture=True);en=DuoEnrollment(s,fixture=True)
        try:
            scope=dict(ticket=trial.ticket,world=world,realm='articuno',epoch='clock-a',revision=1,now=108)
            if corrupt:
                assert s.db.execute('SELECT status FROM runs WHERE id=?',(trial.run,)).fetchone()==('abandoned',)
                assert en.resolve_return(player='B',**scope) is None
                assert s.record(Proof('b-orphan-return',trial.run,'B','return','server-spatial',109),world,109)=='rejected'
                assert not s.db.execute('SELECT 1 FROM milestone_clears WHERE run=?',(trial.run,)).fetchone()
                return
            assert en.admit(req(),108)==('stale',None)  # no repeat enrollment/grant
            assert en.resolve(player='B',**scope) is None  # no regular station/battle authority
            assert en.resolve_return(player='B',**scope)==ReturnSeat(trial.run,trial.members[1],'clock-a',1)
            assert en.resolve_return(player='A',**scope) is None
            assert en.resolve_return(player='B',**{**scope,'world':'origins:foreign'}) is None
            assert en.resolve_return(player='B',**{**scope,'epoch':'foreign-clock'}) is None
            assert s.record(Proof('a-repeated',trial.run,'A','return','server-spatial',108),world,108)=='rejected'
            fresh=s.open('moraine',world,pair()[:1],108,155)
            assert s.record(Proof('b-returned',trial.run,'B','return','server-spatial',109),world,109)=='complete'
            assert s.db.execute('SELECT player,return_event FROM milestone_clears WHERE run=? ORDER BY player',
                                (trial.run,)).fetchall()==[('A','a-returned'),('B','b-returned')]
            assert s.db.execute('SELECT present FROM roster WHERE run=? AND player=?',(fresh,'A')).fetchone()==(1,)
            assert en.resolve_return(player='B',**{**scope,'now':110}) is None
        finally:s.close()


if __name__=='__main__':
    check();concurrent_check();departed_pair_check();retained_half_pair_check();revoke_cannot_predate_reissued_ticket();expired_regular_room_cannot_strand_duo_after_restart();earned_return_survives_partner_release_and_restart();earned_return_survives_partner_release_and_restart(corrupt=True)
    print('Duo enrollment freezes same realm members/ticket, survives restart and concurrent retry, rejects foreign and stale identity without native progress')
