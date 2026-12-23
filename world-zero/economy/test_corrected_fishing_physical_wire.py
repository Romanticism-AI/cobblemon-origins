"""Detached Python/native wire equality for all corrected Fishing evidence domains."""
from pathlib import Path
import os,json,argparse
from dataclasses import asdict
import corrected_fishing_paid as fishing
import corrected_fishing_physical_fence as x
from corrected_owner_fence import Plan,canonical
from test_corrected_fishing_paid import U
from hashlib import sha256
def fixture():
 b=fishing.Book(fishing.STAGE,Path(os.environ['ORIGINS_CORRECTED_WOODLAND']).read_bytes(),Path(os.environ['ORIGINS_CORRECTED_PROVIDER_CONTAINER']).read_bytes(),Path(os.environ['ORIGINS_CANONICAL_CATALOG']).read_bytes())
 o,w,d,s=map(U,(1,2,3,4));tick=2**34+900;r=fishing.Ready(o,w,d,s,U(5),U(6),tick,123,'a'*64,'b'*64,'c'*64);cells=[None]*41;cells[7]=fishing.Cell(r.rod_digest,1,None,None);snapshot=fishing.Snapshot(o,w,s,0,None,7,tuple(cells),fishing.Progress())
 ready=x.sign_native(fishing.READY,r.fields(),b'R'*32);order=fishing.order(b,r,snapshot,ready,b'R'*32);p=Plan(fishing.STAGE,fishing.GEOMETRY,fishing.PACKSET,w,d,o,s,r.nonce,'FISHING',1,tick,tick+60,fishing.h(canonical(asdict(order))))
 actor=x.sign_native(x.ACTOR,x.actor_fields(order,x.BANKS[0],24),b'A'*32);prep=x.sign_native(x.PREPARED,x.prepared_fields(order,p,fishing.h(actor.raw),U(7),U(8),tick+2,125),b'P'*32)
 sp=fishing.Spawn(o,w,d,s,r.nonce,r.bobber,order.ready_sha,r.lease_sha,U(7),U(8),tick+4,127,True,True);spawn=x.sign_native(fishing.SPAWN,sp.fields(),b'S'*32)
 es=fishing.EntitySave(o,w,d,s,r.nonce,r.bobber,sp.entity,sp.pokemon,fishing.h(spawn.raw),tick+5,'d'*64,'e'*64,True);saved=x.sign_native(fishing.ENTITY,es.fields(),b'E'*32)
 e=fishing.Empty(o,w,d,s,r.nonce,r.bobber,order.ready_sha,r.lease_sha,tick+4,127,True,True,True,'f'*64);empty=x.sign_native(fishing.EMPTY,e.fields(),b'M'*32)
 t=dict(schema=x.TERMINAL,**x.native_identity(r),generation=1,entity=sp.entity,pokemon=sp.pokemon,spawn_sha=fishing.h(spawn.raw),entity_proof_sha=fishing.h(saved.raw),observed=tick+100,flush_tick=tick+101,entity_file_sha='a'*64,removal_reason='KILLED',actual_terminal=True,explicit_flush=True,durable_absence=True);terminal=x.sign_native(x.TERMINAL,t,b'T'*32)
 return dict(plan=p.body(),planSha=fishing.h(canonical(p.body())),wires={k:dict(raw=v.raw.decode('ascii'),tag=v.tag.hex()) for k,v in [('ready',ready),('actor',actor),('prepared',prep),('spawn',spawn),('saved',saved),('empty',empty),('terminal',terminal)]})
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('out',type=Path);a=ap.parse_args();a.out.write_bytes(canonical(fixture()))
