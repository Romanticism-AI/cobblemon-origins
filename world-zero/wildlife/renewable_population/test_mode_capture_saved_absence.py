"""Actual SQLite retirement accepts complete synthetic native-shape artifact only."""
import gzip,hmac,tempfile,unittest
from dataclasses import replace
from pathlib import Path
from hashlib import sha256
from uuid import UUID
from cadence import _digest,Refused as LedgerRefused
from capture_generation_scope import (CaptureStageScope,CaptureModeAuthority,ModePopulation,ModeOutcomeAuthority,OutcomeEnvelope,NAME,POLICY,CAPTURE,OUTCOME)
from mode_capture_saved_absence import *
from fifty_scope import canonical as wire
from test_saved_absence import root,compound,integer,long,region,ordinary,pokemon
from test_capture_save_artifact import member,party,pc,field as nfield,num
import test_capture_generation_scope as fx
from test_cadence import uid
KEYS=(b'o'*32,b'c'*32,b's'*32);SAVED=(b'f'*32,b't'*32,b'j'*32,b'm'*32)
class Cases(unittest.TestCase):
    prepare=fx.Test.prepare;gates=fx.Test.gates;reserve=fx.Test.reserve
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name);db=self.path/'db';db.mkdir(mode=0o700)
        self.root=self.path/'saved';self.root.mkdir(mode=0o700);(self.root/'entities').mkdir()
        self.s=CaptureStageScope(uid(1),uid(2));self.a=CaptureModeAuthority(fx.F,fx.N,fx.R,fx.K)
        self.review=ModeCaptureSavedAbsenceAuthority(*SAVED);ns=dict(slots=sorted(self.a.slots),candidateRates=POLICY,namespace=NAME)
        self.x=ModePopulation(db,self.s,fx.F,self.a,fresh=True,review=fx.fixture('FRESH_NAMESPACE',self.s,ns),outcomes=ModeOutcomeAuthority(*KEYS,capture_saved=self.review))
        self.slot=next(x for x in self.a.slots.values() if x.family=='F022')
        self.level=gzip.compress(root(compound('Data',integer('DataVersion',3955)+long('Time',120))))
        (self.root/'level.dat').write_bytes(self.level)
    def tearDown(self):self.x.close();self.tmp.cleanup()
    def ctx(self,t,**kw):return self.x._context(self.x._slot(self.x.db,self.slot.slot),t,**kw)
    def sign(self,k,e,i):return OutcomeEnvelope(hmac.digest(KEYS[i],wire([OUTCOME,k,self.s.fields(),e]),'sha256'))
    def terminal(self,success):
        self.reserve(self.slot,CAPTURE)
        b=self.ctx(110,event_tick=110);self.x.bind_spawn(self.slot.slot,1,uid(10),uid(11),110,110,fx.fixture('EXACT_NATIVE_ADD_AND_LOAD',self.s,b))
        r='NATIVE_CAPTURE' if success else 'NATIVE_CAPTURE_FAILED'
        e=self.ctx(115,event_tick=115,reason=r,actor=uid(20).hex,session=uid(21).hex,paidBallProofSha='b'*64)
        if success:
            e['captureCallbackProofSha']='d'*64
            return self.x.capture_terminal(self.slot.slot,1,uid(10),uid(11),uid(20),uid(21),uid(22),115,115,'d'*64,self.sign('EXACT_NATIVE_CAPTURE_TERMINAL',e,1))
        e['actualFailureProofSha']='d'*64;e['releasedOriginalIdleProof']='e'*64
        return self.x.capture_failed(self.slot.slot,1,uid(10),uid(11),uid(20),uid(21),uid(22),115,115,'d'*64,'e'*64,self.sign('EXACT_NATIVE_CAPTURE_FAILED',e,1))
    def mon(self,**kw):
        base=member(specimen=uid(11),species=self.slot.species,trainer=uid(20),**kw)
        # exact saved registry level 7 vs small shared native fixture level2
        return base.replace(nfield('Level',3,num(2)),nfield('Level',3,num(self.slot.level)))
    def primary(self,owner,p,c):
        for typ,raw in [('playerpartystore',p),('pcstore',c)]:
            name=str(owner);path=self.root/'pokemon'/typ/name[:2]/(name+'.dat');path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
    def build(self,serial,success,*,p=None,c=None,rows=None,other=None,follow_patch=None):
        if p is None:p=party(nfield('Slot0',10,self.mon())) if success else party()
        if c is None:c=pc()
        self.primary(uid(20),p,c)
        if other is not None:self.primary(uid(23),other,pc())
        ep=self.root/'entities/r.0.0.mca';ep.write_bytes(region([ordinary(uid(99))] if rows is None else rows))
        f=self.ctx(121,saved_tick=120,reason='NATIVE_CAPTURE' if success else 'NATIVE_CAPTURE_FAILED',terminal_serial=serial)
        ids=('slot','generation','entity','pokemon','terminal_serial','reason','saved_tick','capture_actor','capture_session','ball_reservation')
        fields={k:f[k] for k in ids};fields.update(terminal_tick=115,boot=uid(3).hex)
        sc=self.s.fields();ctx=_digest(['NATIVE_SAVE_FLUSH',sc,fields]);fl=sha256((DOMAIN+'\x00'+ctx).encode()).hexdigest()
        body='\t'.join((DOMAIN,fl,ctx,'120')).encode();flush=body+b'\t'+hmac.digest(SAVED[0],body,'sha256').hex().encode()+b'\n'
        pins={n:sha256((self.root/n).read_bytes()).hexdigest() for n in storage_roster(self.root).values()}
        m=canonical(dict(schema=MANIFEST,scope=sc,flush=fl,fields=fields,levelSha256=sha256(self.level).hexdigest(),entityRegions={n:sha256((self.root/n).read_bytes()).hexdigest() for n in roster(self.root)},storagePrimaries=pins))
        mt=hmac.digest(SAVED[1],m,'sha256');where='PARTY' if success else 'ABSENT'
        if success and 'Slot0' not in decode(p):where='PC'
        storage_proof=sha256(canonical([MANIFEST,sc,{k:fields[k] for k in ids},pins,where])).hexdigest()
        follow=dict(scope=sc,slot=self.slot.slot,generation=1,entity=uid(10).hex,pokemon=uid(11).hex,actor=uid(20).hex,terminalSerial=serial)
        if success:follow.update(schema=RESTART,originBoot=uid(3).hex,restartedBoot=uid(4).hex,freshSession=uid(5).hex,manifestSha=sha256(m).hexdigest(),species=self.slot.species,level=self.slot.level,ball='cobblemon:poke_ball',location=where,nativeReadbackSha='a'*64,observedTick=121)
        else:follow.update(schema=REMOVAL,session=uid(21).hex,observedTick=116,removed='ORIGINAL_DISCARDED',noOwnedReadbackSha='a'*64)
        if follow_patch:follow.update(follow_patch)
        raw=wire(follow);rt=hmac.digest(SAVED[2 if success else 3],raw,'sha256')
        f['savedAbsenceProof']=sha256(m+mt).hexdigest();f['ownedStorageProof' if success else 'noOwnedStorageProof']=storage_proof
        f['nativeRestartProof' if success else 'actualNativeRemovalProof']=sha256(raw+rt).hexdigest()
        kind=SUCCESS if success else FAILURE
        return f,CaptureRetirement(self.sign(kind,f,2),CaptureSnapshot(self.root,flush,m,mt,raw,rt))
    def apply(self,success,e,p):
        args=(self.slot.slot,1,uid(10),uid(11),121,120,e['ownedStorageProof' if success else 'noOwnedStorageProof'],e['nativeRestartProof' if success else 'actualNativeRemovalProof'],e['savedAbsenceProof'],p)
        return (self.x.confirm_capture_absence if success else self.x.confirm_failed_capture_absence)(*args)
    def test_success_requires_owned_restart_and_world_absence(self):
        serial=self.terminal(True)
        for kwargs in [dict(p=party()),dict(p=party(nfield('Slot0',10,self.mon(flag='uncatchable')))),dict(rows=[pokemon(uid(99),uid(11))]),dict(other=party(nfield('Slot0',10,self.mon()))),dict(follow_patch={'freshSession':uid(21).hex})]:
            e,p=self.build(serial,True,**kwargs)
            with self.assertRaises(LedgerRefused):self.apply(True,e,p)
            if 'other' in kwargs:self.primary(uid(23),party(),pc())
        e,p=self.build(serial,True,p=party(),c=pc(nfield('Slot4',10,self.mon())))
        permit=self.review.restart_permit(self.x,self.slot.slot,1,p.snapshot,uid(4),121,130)
        self.assertEqual(permit.tag,hmac.digest(SAVED[1],permit.payload,'sha256'))
        self.assertEqual(json.loads(permit.payload)['location'],'PC')
        with self.assertRaises(LedgerRefused):self.review.restart_permit(self.x,self.slot.slot,1,p.snapshot,uid(3),121,130)
        with self.assertRaises(LedgerRefused):self.apply(True,e,p.outcome)
        self.assertGreater(self.apply(True,e,p),121)
        from mode_capture_spawn_ack import signed_capture_retirement
        b=self.x.db.execute("SELECT insert_serial FROM generations").fetchone()[0]
        a=signed_capture_retirement(self.x,self.slot.slot,1,uid(10),uid(11),b,121,130,b'd'*32)
        self.assertEqual(a.tag,hmac.digest(b'd'*32,a.payload,'sha256'))
        with self.assertRaises(LedgerRefused):signed_capture_retirement(self.x,self.slot.slot,1,uid(99),uid(11),b,121,130,b'd'*32)
        self.assertEqual(self.x.snapshot(self.slot.slot)['state'],'COOLDOWN')
    def test_actual_stock_empty_placeholder_requires_complete_signed_stable_roster(self):
        serial=self.terminal(True)
        placeholder=self.root/'entities/r.0.1.mca';placeholder.write_bytes(b'')
        e,p=self.build(serial,True)
        placeholder.write_bytes(b'not a native region')
        with self.assertRaises(LedgerRefused):self.apply(True,e,p)
        placeholder.write_bytes(b'')
        self.assertGreater(self.apply(True,e,p),121)
    def test_failure_requires_actual_native_removal_and_absent_all_owners(self):
        serial=self.terminal(False)
        from mode_capture_spawn_ack import signed_failed_removal
        permit=signed_failed_removal(self.x,self.slot.slot,1,116,130,b'd'*32)
        self.assertEqual(permit.tag,hmac.digest(b'd'*32,permit.payload,'sha256'))
        self.assertEqual(json.loads(permit.payload)[1]['terminalSerial'],serial)
        with self.assertRaises(LedgerRefused):signed_failed_removal(self.x,self.slot.slot,1,116,130,SAVED[3])
        for kwargs in [dict(follow_patch={'removed':False}),dict(rows=[ordinary(uid(10))]),dict(other=party(nfield('Slot0',10,self.mon())))]:
            e,p=self.build(serial,False,**kwargs)
            with self.assertRaises(LedgerRefused):self.apply(False,e,p)
            if 'other' in kwargs:self.primary(uid(23),party(),pc())
        e,p=self.build(serial,False);temp=self.root/'pokemon/pcstore/00'/f'{uid(20)}.dat.temp';temp.write_bytes(b'x')
        with self.assertRaises(LedgerRefused):self.apply(False,e,p)
        temp.unlink();self.assertGreater(self.apply(False,e,p),121)
        self.assertEqual(self.x.snapshot(self.slot.slot)['state'],'COOLDOWN')
    def test_spool_exact_flush_and_followup_to_actual_retirement(self):
        serial=self.terminal(True);e,p=self.build(serial,True)
        source=self.path/'source';source.mkdir(mode=0o700);x=p.snapshot;m=json.loads(x.manifest);follow=json.loads(x.followup);fl=m['flush'];fs=sha256(x.followup).hexdigest()
        def put(kind,serial,fields,tag):
            raw=wire(dict(kind=kind,scope=self.s.fields(),fields=fields,nativeTag=tag.hex(),regionalPayload=None,regionalTag=None,ballPayload=None,ballTag=None))
            path=source/(serial+'.receipt');path.write_bytes(raw);path.chmod(0o600);return path
        put('NATIVE_CAPTURE_SAVE_FLUSH',fl,m['fields'],x.flush);q=put('EXACT_CAPTURE_RESTART_READBACK',fs,follow,x.followup_tag)
        good=q.read_bytes();q.write_bytes(good+b' ')
        with self.assertRaises(Refused):retire_from_spool(self.x,self.slot.slot,1,self.root,source,x.manifest,x.tag,fl,fs,KEYS[2])
        q.write_bytes(good)
        self.assertGreater(retire_from_spool(self.x,self.slot.slot,1,self.root,source,x.manifest,x.tag,fl,fs,KEYS[2]),121)
        self.assertEqual(self.x.snapshot(self.slot.slot)['state'],'COOLDOWN')
if __name__=='__main__':unittest.main()
