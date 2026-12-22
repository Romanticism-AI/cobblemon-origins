"""Exact Java wire against synthetic retained V2 P/B/claim/start/terminal/idle."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import hmac
import test_capture_generation_scope as f
import test_capture_generation_outcomes as outcomes
from capture_generation_scope import *
from mode_ordinary_spawn_ack import signed_ack
from test_cadence import uid
def verify(path):
    wire={}
    for line in path.read_text().splitlines():
        if '=' not in line:continue
        k,v=line.split('=',1)
        if k in wire:raise ValueError('duplicate Java wire')
        wire[k]=bytes.fromhex(v)
    if set(wire)!={'region','p','pTag','regionTag','b','bTag','pAck','pAckTag','bAck','bAckTag','start','startTag','term','termTag','survived','survivedTag','flush'}:
        raise ValueError('missing exact ordinary V2 native wire')
    def run(terminal):
        c=outcomes.Cases();c.setUp()
        try:
            e=c.prepare(c.slot,ORDINARY);g,_=c.gates(e,c.slot,'SAFE_NATIVE_SPAWN_PREPARE');g['expires']=110
            region=canonical(g);p=canonical([DOMAIN,'SAFE_NATIVE_SPAWN_PREPARE',c.s.fields(),e,sha256(region).hexdigest(),None])
            if (p,region)!=(wire['p'],wire['region']):raise ValueError('ordinary P wire mismatch')
            c.x.reserve_spawn(c.slot.slot,uid(10),uid(11),100,6000,110,ModeEnvelope(wire['pTag'],region,wire['regionTag']))
            a=signed_ack(c.x,c.slot.slot,1,'PENDING',100,110,b'd'*32)
            if (a.payload,a.tag)!=(wire['pAck'],wire['pAckTag']):raise ValueError('ordinary P ACK mismatch')
            def ctx(t,**extra):return c.x._context(c.x._slot(c.x.db,c.slot.slot),t,**extra)
            fields=ctx(110,event_tick=110)
            if canonical([DOMAIN,'EXACT_NATIVE_ADD_AND_LOAD',c.s.fields(),fields,None,None])!=wire['b']:raise ValueError('ordinary B wire mismatch')
            c.x.bind_spawn(c.slot.slot,1,uid(10),uid(11),110,110,ModeEnvelope(wire['bTag']))
            a=signed_ack(c.x,c.slot.slot,1,'BOUND',110,120,b'd'*32)
            if (a.payload,a.tag)!=(wire['bAck'],wire['bAckTag']):raise ValueError('ordinary B ACK mismatch')
            fields=ctx(111,actor=uid(20).hex,session=uid(21).hex)
            gate=dict(schema=REGION,scope=c.s.fields(),purpose='FIRST_NATIVE_ENGAGEMENT',slot=c.slot.slot,generation=1,actor=uid(20).hex,session=uid(21).hex,
                      realm=c.slot.realm,characterLevel=c.slot.level,regionalMilestoneLevel=6,observed=110,expires=120,nativeRegionalProofSha='a'*64)
            c.x.claim_engagement(c.slot.slot,1,uid(10),uid(11),uid(20),uid(21),111,f.fixture('FIRST_NATIVE_ENGAGEMENT',c.s,fields,gate))
            fields=ctx(112,actor=uid(20).hex,session=uid(21).hex,battle=uid(99).hex,event_tick=112)
            if canonical([DOMAIN,'ACTUAL_NATIVE_BATTLE_ACCEPTED',c.s.fields(),fields,None,None])!=wire['start']:raise ValueError('mode V2 start wire mismatch')
            c.x.begin_battle(c.slot.slot,1,uid(10),uid(11),uid(20),uid(21),uid(99),112,112,ModeEnvelope(wire['startTag']))
            if terminal:
                fields=ctx(115,event_tick=115,reason='NATIVE_PVW_DEFEAT',actor=uid(20).hex,session=uid(21).hex,battle=uid(99).hex)
                if canonical([OUTCOME,'EXACT_NATIVE_TERMINAL',c.s.fields(),fields])!=wire['term']:raise ValueError('ordinary terminal independent outcome wire mismatch')
                c.x.record_terminal(c.slot.slot,1,uid(10),uid(11),115,115,'NATIVE_PVW_DEFEAT',OutcomeEnvelope(wire['termTag']),actor=uid(20),session=uid(21),battle=uid(99))
                if c.x.snapshot(c.slot.slot)['state']!='TERMINAL':raise ValueError('mode V2 terminal missing')
                from mode_ordinary_saved_absence import DOMAIN as FLUSH_DOMAIN
                serial=c.x._slot(c.x.db,c.slot.slot)['terminal_serial']
                f0=dict(slot=c.slot.slot,generation=1,entity=uid(10).hex,pokemon=uid(11).hex,terminal_serial=serial,
                    terminal_tick=115,reason='NATIVE_PVW_DEFEAT',saved_tick=120,boot=uid(3).hex)
                from cadence import _digest
                context=_digest(['NATIVE_SAVE_FLUSH',c.s.fields(),f0]);fl=sha256((FLUSH_DOMAIN+'\x00'+context).encode()).hexdigest()
                body='\t'.join((FLUSH_DOMAIN,fl,context,'120')).encode()
                if wire['flush']!=body+b'\t'+hmac.digest(b'f'*32,body,'sha256').hex().encode()+b'\n':
                    raise ValueError('ordinary V2 native flush wire mismatch')
            else:
                fields=ctx(116,actor=uid(20).hex,session=uid(21).hex,battle=uid(99).hex,reason='NATIVE_BATTLE_ENDED_SURVIVED',event_tick=115)
                if canonical([DOMAIN,'NATIVE_ORIGINAL_STILL_ALIVE_IDLE',c.s.fields(),fields,None,None])!=wire['survived']:raise ValueError('ordinary surviving native end wire mismatch')
                c.x.release_engagement(c.slot.slot,1,uid(10),uid(11),uid(20),uid(21),116,'NATIVE_BATTLE_ENDED_SURVIVED',ModeEnvelope(wire['survivedTag']),event_tick=115)
                if c.x.snapshot(c.slot.slot)['state']!='BOUND' or c.x.db.execute('SELECT engage FROM slots WHERE slot=?',(c.slot.slot,)).fetchone()[0] is not None:raise ValueError('mode V2 surviving end missing')
        finally:c.tearDown()
    run(True);run(False)
    print('PASS 17 exact Java/Python ordinary V2 wire/HMAC members, two synthetic persisted native-shaped ordinary branches')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('wire',type=Path);verify(p.parse_args().wire)
