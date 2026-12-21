"""Three capstones exact guardian + independent egg + signed route fixture."""
import hmac
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,main
from encounters.scheduler import Scheduler,Participant,Proof,PHASES,SOURCES,catalog
from wildlife.native.guardian_inbox import Inbox
from wildlife.native.capstone_return.return_inbox import Binding,CapstoneInbox,FINAL,WORLD
from wildlife.native.l6_return.test_return_inbox import u,prepare,signed,GUARD_KEY,A,B,ENTITY,MON,BATTLE,DEPLOY,SAVED

KEY=b'C'*32
FACTION=u(91)
MARKS={'whiteout':(16,26,61,148,149,150),'thunderhead':(16,35,64,70,71),'ashencrown':(16,50,75,100,122,146,147)}
def seed(s,site='whiteout'):
    realm,first,mid={
        'whiteout':('articuno','moraine','iceglass'),
        'thunderhead':('zapdos','reedglass','fulgar'),
        'ashencrown':('moltres','cinderline','blackglass'),
    }[site]
    owners=(A,B);party=[Participant(p,10,realm) for p in owners]
    for at,dungeon in ((0,first),(10,mid)):
        r=prepare(s,dungeon,party,at)
        assert s.bind_native_entity(r,r+'-e',WORLD,at+3)
        assert s.record(Proof(r+'-v',r,A,'guardian','native-victory',at+4,r+'-e',owners),WORLD,at+4)=='advanced'
        for i,owner in enumerate(owners):
            assert s.record(Proof(r+owner,r,owner,'return','server-spatial',at+5+i),WORLD,at+5+i)==(
                'return-witnessed' if not i else 'complete')
    run=prepare(s,site,party,30,'fixture:alpha')
    assert s.bind_native_entity(run,ENTITY,WORLD,33)
    g=Inbox(s.db,GUARD_KEY,catalog(),fixture=True)
    assert g.bind(run,WORLD,ENTITY,MON,33)
    assert g.ingest(*signed(['ORIGINS-GUARDIAN-1',run,WORLD,ENTITY,MON,'cobblemon:'+BATTLE,'34',A,','.join(owners)],GUARD_KEY),34)=='fixture-staged'
    assert g.apply_fixture(s,run,WORLD,34)=='fixture-applied'
    b=Binding(run,DEPLOY,site,FACTION,'egg-fixture',100,101,owners,A,owners,34,35,SAVED+14,SAVED+15,SAVED+500)
    return g,b

def egg(s,b):
    return s.record(Proof(b.egg,b.run,b.egg_actor,'egg','server-ritual',b.egg_epoch,participants=b.egg_order),WORLD,b.egg_epoch)

def packet(b,seat=1,epoch=40,**changes):
    fields=dict(deployment=b.deployment,run=b.run,world=WORLD,site=b.site,battle=BATTLE,guardian=ENTITY,
                faction=b.faction,egg=b.egg,ticket=str(b.ticket),group=str(b.group),owner=b.owners[seat-1],role=str(seat),
                victory=str(b.victory_tick),seal=str(b.seal_tick),expiry=str(b.expiry_tick),
                marks=','.join(str(SAVED+x) for x in MARKS[b.site]),epoch=str(epoch),last=FINAL[b.site])
    fields.update(changes)
    return signed(['ORIGINS-CAPSTONE-RETURN-1',*fields.values()],KEY)

class Tests(TestCase):
    def test_native_java_vector(self):
        b=Binding('1'*32,DEPLOY,'whiteout',FACTION,'egg-fixture',100,101,(A,B),A,(A,B),14,15,SAVED+14,SAVED+15,SAVED+500)
        _,mac=packet(b,2,20)
        self.assertEqual(mac,'9f7426578d7417008b09e337e3d1ba2a67970391b68ed58bb77a642efe83a96a')
        b=Binding(b.run,b.deployment,'thunderhead',b.faction,b.egg,b.ticket,b.group,b.owners,
                  b.egg_actor,b.egg_order,b.guardian_epoch,b.egg_epoch,b.victory_tick,b.seal_tick,b.expiry_tick)
        self.assertEqual(packet(b,2,20)[1],'2cb98c6b7adcab74f96c16053b1ffc477a824fc589b090cb4e13059e01b40159')
        b=Binding(b.run,b.deployment,'ashencrown',b.faction,b.egg,b.ticket,b.group,b.owners,
                  b.egg_actor,b.egg_order,b.guardian_epoch,b.egg_epoch,b.victory_tick,b.seal_tick,b.expiry_tick)
        self.assertEqual(packet(b,2,20)[1],'55dca91ab3e4497bc900170ca8629ab5613548c740fc60434543ae447ca21511')

    def test_three_capstones_require_egg_before_independent_returns(self):
        for site in ('whiteout','thunderhead','ashencrown'):
            with self.subTest(site=site),TemporaryDirectory() as d:
                path=Path(d)/'fixture.sqlite';s=Scheduler(path,catalog(),fixture=True)
                g,b=seed(s,site);box=CapstoneInbox(s,g,KEY,fixture=True)
                self.assertFalse(box.bind_fixture(b,35))
                self.assertEqual(box.ingest(*packet(b),40),'rejected')
                self.assertEqual(egg(s,b),'advanced')
                self.assertTrue(box.bind_fixture(b,35))
                self.assertTrue(box.bind_fixture(b,36))
                one=packet(b,2,40)
                self.assertEqual(box.ingest(*one,40),'return-witnessed')
                self.assertIsNone(s.claim(40,50))
                s.close();s=Scheduler(path,catalog(),fixture=True)
                g=Inbox(s.db,GUARD_KEY,catalog(),fixture=True);box=CapstoneInbox(s,g,KEY,fixture=True)
                self.assertEqual(box.ingest(*one,41),'repeat')
                self.assertEqual(box.ingest(*packet(b,1,41),41),'complete')
                self.assertEqual(box.ingest(*one,200),'repeat')
                self.assertEqual({s.claim(42,50).player,s.claim(42,50).player},{A,B})
                self.assertIsNone(s.claim(42,50));s.close()

    def test_wrong_route_and_egg_proofs(self):
        with TemporaryDirectory() as d:
            s=Scheduler(Path(d)/'fixture.sqlite',catalog(),fixture=True)
            g,b=seed(s);self.assertEqual(egg(s,b),'advanced')
            box=CapstoneInbox(s,g,KEY,fixture=True);self.assertTrue(box.bind_fixture(b,35))
            good=packet(b)
            for wrong in (dict(site='thunderhead'),dict(faction=u(99)),dict(egg='wrong'),dict(owner=B),
                          dict(role='2'),dict(ticket='1'),dict(battle=u(99)),dict(world='minecraft:the_end'),
                          dict(last='-675,156,-2327,tuff'),dict(epoch='34'),dict(marks=','.join(str(SAVED+16+i) for i in range(6)))):
                with self.subTest(wrong=wrong):self.assertEqual(box.ingest(*packet(b,**wrong),40),'rejected')
            with s.db:s.db.execute('DELETE FROM proofs WHERE id=?',(b.egg,))
            self.assertEqual(box.ingest(*good,40),'rejected')
            self.assertEqual(s.db.execute('SELECT count(*) FROM native_capstone_return_applied').fetchone(),(0,))
            s.close()

if __name__=='__main__':main()
