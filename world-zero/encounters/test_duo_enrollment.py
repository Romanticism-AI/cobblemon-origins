"""SQLite restart, concurrent enrollment and authority boundary tests."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from duo_enrollment import DuoEnrollment,Request
from scheduler import Scheduler,Participant,catalog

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

if __name__=='__main__':
    check();concurrent_check()
    print('Duo enrollment freezes same realm members/ticket, survives restart and concurrent retry, rejects foreign and stale identity without native progress')

