"""Compare actual Java process wire output to exact synthetic durable P/B rows."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import test_capture_generation_scope as fixtures
from capture_generation_scope import DOMAIN,CAPTURE,canonical
from mode_capture_spawn_ack import signed_ack
from test_cadence import uid

def verify(path):
    wire={}
    for line in path.read_text().splitlines():
        if '=' in line:
            name,raw=line.split('=',1)
            if name in wire:raise ValueError('duplicate Java wire field')
            wire[name]=bytes.fromhex(raw)
    if set(wire)!={'regional','paid','prepare','bound','pendingAck','boundAck','pendingTag','boundTag'}:
        raise ValueError('incomplete exact Java wire')
    c=fixtures.Test();c.setUp()
    try:
        e=c.prepare(c.slot,CAPTURE);g,b=c.gates(e,c.slot,'SAFE_NATIVE_CAPTURE_PREPARE');g['expires']=110
        r=canonical(g);p=canonical(b)
        expected=canonical([DOMAIN,'SAFE_NATIVE_CAPTURE_PREPARE',c.s.fields(),e,sha256(r).hexdigest(),sha256(p).hexdigest()])
        if (r,p,expected)!=(wire['regional'],wire['paid'],wire['prepare']):raise ValueError('Java/Python actual P wire drift')
        c.x.reserve_capture(c.slot.slot,uid(10),uid(11),uid(20),uid(21),uid(22),100,6000,110,fixtures.fixture('SAFE_NATIVE_CAPTURE_PREPARE',c.s,e,g,b))
        ack=signed_ack(c.x,c.slot.slot,1,'PENDING',100,110,b'd'*32)
        if (ack.payload,ack.tag)!=(wire['pendingAck'],wire['pendingTag']):raise ValueError('Java/Python durable P ACK drift')
        e=c.x._context(c.x._slot(c.x.db,c.slot.slot),110,event_tick=110)
        expected=canonical([DOMAIN,'EXACT_NATIVE_ADD_AND_LOAD',c.s.fields(),e,None,None])
        if expected!=wire['bound']:raise ValueError('Java/Python actual B wire drift')
        c.x.bind_spawn(c.slot.slot,1,uid(10),uid(11),110,110,fixtures.fixture('EXACT_NATIVE_ADD_AND_LOAD',c.s,e))
        ack=signed_ack(c.x,c.slot.slot,1,'BOUND',110,120,b'd'*32)
        if (ack.payload,ack.tag)!=(wire['boundAck'],wire['boundTag']):raise ValueError('Java/Python durable B ACK drift')
        print('PASS all 8 Java/Python wire payload and HMAC fixtures against exact persisted P/B rows')
    finally:c.tearDown()
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('wire',type=Path);verify(p.parse_args().wire)
