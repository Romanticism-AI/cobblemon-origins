"""Synthetic exact signed stopped world and V2 ordinary→capture successor."""
import gzip,hmac,tempfile,unittest
from hashlib import sha256
from pathlib import Path
from cadence import _digest
from capture_generation_scope import *
from mode_ordinary_saved_absence import ModeOrdinarySavedAbsenceAuthority,OrdinaryRetirement,DOMAIN as FLUSH_DOMAIN,MANIFEST
from saved_absence import SnapshotInput,canonical as snapshot_canonical
from test_saved_absence import root,compound,integer,long,region,ordinary,pokemon
from test_cadence import uid
import test_capture_generation_scope as f
KEYS=(b'o'*32,b'c'*32,b's'*32);FLUSH=b'f'*32;SNAP=b't'*32
class Cases(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)
        self.db=self.path/'db';self.db.mkdir(mode=0o700)
        self.root=self.path/'snapshot';self.root.mkdir(mode=0o700);(self.root/'entities').mkdir();self.file=self.root/'entities/r.0.0.mca'
        self.s=CaptureStageScope(uid(1),uid(2));self.a=CaptureModeAuthority(f.F,f.N,f.R,f.K)
        self.absence=ModeOrdinarySavedAbsenceAuthority(FLUSH,SNAP)
        ns=dict(slots=sorted(self.a.slots),candidateRates=POLICY,namespace=NAME)
        self.x=ModePopulation(self.db,self.s,f.F,self.a,fresh=True,review=f.fixture('FRESH_NAMESPACE',self.s,ns),outcomes=ModeOutcomeAuthority(*KEYS,ordinary_saved=self.absence))
        self.slot=next(v for v in self.a.slots.values() if v.family=='F022')
        self.level=gzip.compress(root(compound('Data',integer('DataVersion',3955)+long('Time',120))))
        (self.root/'level.dat').write_bytes(self.level)
    def tearDown(self):self.x.close();self.tmp.cleanup()
    def ctx(self,t,**kw):return self.x._context(self.x._slot(self.x.db,self.slot.slot),t,**kw)
    def terminal(self):
        e=f.Test.prepare(self,self.slot,ORDINARY);g,_=f.Test.gates(self,e,self.slot,'SAFE_NATIVE_SPAWN_PREPARE')
        self.x.reserve_spawn(self.slot.slot,uid(10),uid(11),100,6000,110,f.fixture('SAFE_NATIVE_SPAWN_PREPARE',self.s,e,g))
        e=self.ctx(110,event_tick=110);self.x.bind_spawn(self.slot.slot,1,uid(10),uid(11),110,110,f.fixture('EXACT_NATIVE_ADD_AND_LOAD',self.s,e))
        e=self.ctx(111,actor=uid(20).hex,session=uid(21).hex);g['purpose']='FIRST_NATIVE_ENGAGEMENT'
        self.x.claim_engagement(self.slot.slot,1,uid(10),uid(11),uid(20),uid(21),111,f.fixture('FIRST_NATIVE_ENGAGEMENT',self.s,e,g))
        e=self.ctx(112,actor=uid(20).hex,session=uid(21).hex,battle=uid(99).hex,event_tick=112)
        self.x.begin_battle(self.slot.slot,1,uid(10),uid(11),uid(20),uid(21),uid(99),112,112,f.fixture('ACTUAL_NATIVE_BATTLE_ACCEPTED',self.s,e))
        e=self.ctx(115,actor=uid(20).hex,session=uid(21).hex,battle=uid(99).hex,event_tick=115,reason='NATIVE_PVW_DEFEAT')
        proof=OutcomeEnvelope(hmac.digest(KEYS[0],canonical([OUTCOME,'EXACT_NATIVE_TERMINAL',self.s.fields(),e]),'sha256'))
        self.x.record_terminal(self.slot.slot,1,uid(10),uid(11),115,115,e['reason'],proof,actor=uid(20),session=uid(21),battle=uid(99))
        row=self.x._slot(self.x.db,self.slot.slot)
        return row['terminal_serial']
    def make(self,serial,rows,domain=FLUSH_DOMAIN):
        self.file.write_bytes(region(rows))
        f0=dict(slot=self.slot.slot,generation=1,entity=uid(10).hex,pokemon=uid(11).hex,terminal_serial=serial,
               terminal_tick=115,reason='NATIVE_PVW_DEFEAT',saved_tick=120,boot=uid(3).hex)
        ctx=_digest(['NATIVE_SAVE_FLUSH',self.s.fields(),f0]);fl=sha256((domain+'\x00'+ctx).encode()).hexdigest()
        body='\t'.join((domain,fl,ctx,str(f0['saved_tick']))).encode()
        env=body+b'\t'+hmac.digest(FLUSH,body,'sha256').hex().encode()+b'\n'
        m=snapshot_canonical(dict(schema=MANIFEST,scope=self.s.fields(),flush=fl,fields=f0,
            levelSha256=sha256(self.level).hexdigest(),entityRegions={'entities/r.0.0.mca':sha256(self.file.read_bytes()).hexdigest()}))
        return SnapshotInput(self.root,env,m,hmac.digest(SNAP,m,'sha256'))
    def test_actual_saved_proof_required_and_cross_mode_successor(self):
        serial=self.terminal()
        e=self.ctx(120,saved_tick=120,reason='NATIVE_PVW_DEFEAT',terminal_serial=serial)
        outcome=OutcomeEnvelope(hmac.digest(KEYS[2],canonical([OUTCOME,'NATIVE_TERMINAL_SAVE_ABSENCE',self.s.fields(),e]),'sha256'))
        with self.assertRaises(Refused):self.x.confirm_saved_absence(self.slot.slot,1,uid(10),uid(11),120,120,outcome)
        for rows in ([ordinary(uid(10))],[pokemon(uid(88),uid(11))]):
            with self.assertRaises(Refused):self.x.confirm_saved_absence(self.slot.slot,1,uid(10),uid(11),120,120,OrdinaryRetirement(outcome,self.make(serial,rows)))
        with self.assertRaises(Refused):self.x.confirm_saved_absence(self.slot.slot,1,uid(10),uid(11),120,120,OrdinaryRetirement(outcome,self.make(serial,[ordinary(uid(88))],domain='ORIGINS-FIFTY-NATIVE-SAVE-FLUSH-V1')))
        actual=OrdinaryRetirement(outcome,self.make(serial,[ordinary(uid(88))]))
        due=self.x.confirm_saved_absence(self.slot.slot,1,uid(10),uid(11),120,120,actual)
        from mode_ordinary_spawn_ack import signed_retirement
        bserial=self.x.db.execute('SELECT insert_serial FROM generations WHERE slot=? AND generation=1',(self.slot.slot,)).fetchone()[0]
        ack=signed_retirement(self.x,self.slot.slot,1,uid(10),uid(11),bserial,120,130,b'd'*32)
        self.assertEqual(ack.tag,hmac.digest(b'd'*32,ack.payload,'sha256'))
        with self.assertRaises(Refused):signed_retirement(self.x,self.slot.slot,1,uid(98),uid(11),bserial,120,130,b'd'*32)

        self.assertGreater(due,120);self.assertEqual(self.x.snapshot(self.slot.slot)['state'],'COOLDOWN')
        # New capture mode may occupy the SAME retired physical bed after
        # exact cadence; old original IDs stay burned globally.
        def capture(entity,pokemon_id):
            a,b,ball=uid(40),uid(41),uid(42)
            e=dict(slot=self.slot.slot,generation=2,entity=uid(entity).hex,pokemon=uid(pokemon_id).hex,now=due,day=6000,planned=due+10,
                species=self.slot.species,realm=self.slot.realm,level=self.slot.level,region=self.slot.region,witness=self.slot.witness,
                mode=CAPTURE,capture_actor=a.hex,capture_session=b.hex,ball_reservation=ball.hex)
            g=dict(schema=REGION,scope=self.s.fields(),purpose='SAFE_NATIVE_CAPTURE_PREPARE',slot=self.slot.slot,generation=2,actor=a.hex,session=b.hex,
                realm=self.slot.realm,characterLevel=self.slot.level,regionalMilestoneLevel=6,observed=due,expires=due+20,nativeRegionalProofSha='a'*64)
            b0=dict(schema=BALL,scope=self.s.fields(),slot=self.slot.slot,generation=2,actor=a.hex,session=b.hex,reservation=ball.hex,
                ballItem='cobblemon:poke_ball',paidBallProofSha='b'*64,unitFingerprint='c'*64,observed=due,expires=due+20)
            return self.x.reserve_capture(self.slot.slot,uid(entity),uid(pokemon_id),a,b,ball,due,6000,due+10,
                f.fixture('SAFE_NATIVE_CAPTURE_PREPARE',self.s,e,g,b0))
        with self.assertRaises(Conflict):capture(10,31)
        self.assertEqual(capture(30,31),2)
        self.assertIsNotNone(signed_retirement(self.x,self.slot.slot,1,uid(10),uid(11),bserial,due,due+10,b'd'*32))

        row=self.x.db.execute('SELECT mode,phase FROM generations ORDER BY generation').fetchall()
        self.assertEqual([tuple(x) for x in row],[(ORDINARY,'RETIRED'),(CAPTURE,'PENDING')])
    def test_keys(self):
        with self.assertRaises(Refused):ModeOutcomeAuthority(*KEYS,ordinary_saved=ModeOrdinarySavedAbsenceAuthority(KEYS[0],SNAP))
        with self.assertRaises(ValueError):ModeOrdinarySavedAbsenceAuthority(bytes(32),SNAP)
if __name__=='__main__':unittest.main()
