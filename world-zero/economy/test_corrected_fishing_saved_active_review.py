"""Detached signed ACTIVE Fishing stopped export rebind review. Synthetic NBT
for positive crossboot authority test; an optional separate genuine stock
GameTest data probe exercises the same parser, never private gameplay."""
import unittest,os,struct,gzip,json,hmac
from pathlib import Path
from uuid import UUID
from dataclasses import asdict,replace
from corrected_fishing_saved_active_review import SavedActiveFishingReview,StoppedExport,DOMAIN,PERMIT,signed,active_region
from corrected_fishing_runtime_worker import CorrectedFishingRuntimeWorker,REQUEST,ACK,LEASE,sign as live_sign,parse as live_parse
from corrected_owner_fence import canonical
from corrected_profession_worker import plan_doc
from corrected_fishing_paid import h,Ready,Spawn,EntitySave,Wire,Cell,order,READY,SPAWN,ENTITY,WIRE
from corrected_fishing_physical_fence import BANKS,sign_native
from stage33_cook_paid import fingerprint
from test_corrected_fishing_physical_fence import U,key,sha
import test_corrected_fishing_physical_fence as _fixture
from test_saved_absence import tag,integer,long,arr,string,compound,root,ordinary
from test_capture_save_artifact import party,pc,member,field as nfield

def native_entity(e,p,*,owned=False,uncatchable=True,extra=b''):
    props=tag(9,'PokemonData',bytes([8])+struct.pack('>i',1)+struct.pack('>H',11 if uncatchable else 4)+(b'uncatchable' if uncatchable else b'junk'))
    mon=arr('UUID',p.bytes)+string('Species','cobblemon:psyduck')+string('FormId','normal')+integer('Level',3)+string('PokemonOriginalTrainerType','PLAYER' if owned else 'NONE')+props
    return arr('UUID',e.bytes)+string('id','cobblemon:pokemon')+compound('Pokemon',mon)+tag(9,'Pos',bytes([6])+struct.pack('>i',3)+struct.pack('>ddd',-1286.5,104.,-440.5))+extra

def native_region(rows,cx=-81,cz=-28):
    idx=(cx%32)+32*(cz%32);pos=arr('Position',struct.pack('>ii',cx,cz));ents=tag(9,'Entities',bytes([10])+struct.pack('>i',len(rows))+b''.join(e+b'\0' for e in rows));payload=root(integer('DataVersion',3955)+pos+ents)
    rec=struct.pack('>i',len(payload)+1)+bytes([3])+payload;n=(len(rec)+4095)//4096;header=bytearray(8192);header[4*idx:4*idx+4]=struct.pack('>I',(2<<8)|n)
    return bytes(header)+rec+b'\0'*(4096*n-len(rec))

class RebindCase(unittest.TestCase):
    setUp=_fixture.Test.setUp;tearDown=_fixture.Test.tearDown;open_selected=_fixture.Test.open_selected;open_ext=_fixture.Test.open_ext;actor=_fixture.Test.actor;prepared=_fixture.Test.prepared
    def test_actual_worker_active_retained_separate_signed_rebind_review(self):
        rod=fingerprint('{count:1,id:"minecraft:fishing_rod"}');other=Cell(fingerprint('{count:1,id:"minecraft:stone"}'),1,None,None);cells=[other]*41;cells[7]=Cell(rod,1,None,None);self.hs.b=replace(self.hs.b,cells=tuple(cells))
        worker=CorrectedFishingRuntimeWorker(self.path/'rebind-worker.sqlite',self.ext,sha(99),U(777),key(118),key(119),key(120),explicit=True,create=True);self.common.host=worker
        try:
            t=self.now+1;nonce,bobber=U(10),U(11);cue,tag0=worker.cue_frame(t)
            def send(phase,now,payload):
                ra,rt=live_sign(REQUEST,dict(scope=worker.scope,boot=worker.boot,phase=phase,owner=self.owner,session=self.session,nonce=nonce,bobber=bobber,observed=now,payload=payload),worker.req)
                return live_parse(ACK,*worker.ingest(ra,rt,now),worker.ack)
            def wrap(w):return dict(raw=w.raw.hex(),tag=w.tag.hex())
            l=send('LEASE',t,dict(rod=rod,selected=7,bank=list(BANKS[0]),callback=1000,profileSha=sha(1),originSha=sha(2),cueRaw=cue.hex(),cueTag=tag0.hex()));lr=bytes.fromhex(l['payload']['lease']);lease=live_parse(LEASE,lr,bytes.fromhex(l['payload']['leaseTag']),worker.ack)
            tick=t+5;r=Ready(self.owner,self.world,self.deployment,self.session,nonce,bobber,tick,1005,rod,h(lr),lease['cueSha']);rw=sign_native(READY,r.fields(),self.native[0]);o=order(self.book,r,self.hs.b,rw,self.native[0]);aw=self.actor(o,left=39)
            a=send('READY',tick,dict(ready=wrap(rw),actor=wrap(aw),snapshot=asdict(self.hs.b)));p=plan_doc(canonical(a['payload']['plan']));g=a['payload']['generation'];base=dict(plan=p.body(),generation=g)
            self.assertEqual(send('RESERVED_FROZEN',tick+1,base)['phase'],'FROZEN')
            v=self.ext.retained(g,p,tick+1);pw=self.prepared(p,o,v,60,61,tick+2);self.assertEqual(send('PREPARED',tick+2,dict(base,proof=wrap(pw)))['phase'],'PREPARED')
            dispatch=send('PREPARED_FROZEN',tick+3,base);due=dispatch['payload']['due']
            sp=Spawn(r.owner,r.world,r.deployment,r.session,r.nonce,r.bobber,o.ready_sha,r.lease_sha,U(60),U(61),due,r.callback_tick+due-r.world_tick,True,True);sw=sign_native(SPAWN,sp.fields(),self.native[1]);es=EntitySave(r.owner,r.world,r.deployment,r.session,r.nonce,r.bobber,sp.entity,sp.pokemon,h(sw.raw),due+1,sha(20),sha(21),True);ew=sign_native(ENTITY,es.fields(),self.native[2])
            a=send('OUTCOME',due+1,dict(base,spawn=wrap(sw),entity=wrap(ew)));save_due=a['payload']['due'];ww=sign_native(WIRE,dict(a['payload']['marker'],nativeFileSha=sha(25)),self.native[4])
            golden=os.getenv('ORIGINS_CORRECTED_FISHING_RUNTIME_XP_GOLDEN')
            if golden:
                out=next(json.loads(l.split('CORRECTED_FISHING_GOLDEN ',1)[1]) for l in Path(golden).read_text().splitlines() if 'CORRECTED_FISHING_GOLDEN ' in l);ww=Wire(out['raw'].encode(),bytes.fromhex(out['tag']))
                self.assertEqual({k:v for k,v in json.loads(ww.raw).items() if k!='nativeFileSha'},a['payload']['marker'])
            self.assertEqual(send('SAVED',save_due,dict(base,proof=wrap(ww)))['phase'],'SETTLED')
            v=self.ext.retained(g,p,save_due);self.assertEqual(v['phase'],'ACTIVE')
            owner=UUID(self.owner);entity,pokemon=UUID(hex=v['entity']),UUID(hex=v['pokemon'])
            d=self.path/'export';d.mkdir(mode=0o700);(d/'entities').mkdir();primary={}
            for typ,data in (('playerpartystore',party()),('pcstore',pc())):
                fp=d/'pokemon'/typ/owner.hex[:2]/(str(owner)+'.dat');fp.parent.mkdir(parents=True);fp.write_bytes(data);primary[fp.relative_to(d).as_posix()]=h(data)
            saved_tick=save_due+10;level=gzip.compress(root(compound('Data',integer('DataVersion',3955)+long('Time',saved_tick))),mtime=0);(d/'level.dat').write_bytes(level)
            zero=d/'entities/r.-3.-2.mca';zero.write_bytes(b'');ef=d/'entities/r.-3.-1.mca'
            review=SavedActiveFishingReview(worker,key(131),key(132),explicit=True)
            initial=dict(schema=DOMAIN,scope=worker.scope,priorBoot=worker.boot,nextBoot=U(778),generation=g,planSha=v['planSha'],spawnSha=v['spawnSha'],entityProofSha=v['entityProofSha'],commonReceipt=v['commonReceipt'],entity=v['entity'],pokemon=v['pokemon'],savedTick=saved_tick,levelSha256=h(level),storagePrimaries=primary)
            def build(rows,**patch):
                b=native_region(rows);ef.write_bytes(b);m=canonical(dict(initial,**patch,entityRegions={ef.relative_to(d).as_posix():h(b),zero.relative_to(d).as_posix():h(b'')}));return StoppedExport(d,m,hmac.digest(key(131),(DOMAIN+'\0').encode()+m,'sha256'))
            good=build([native_entity(entity,pokemon),ordinary(UUID(int=190))]);connections=(self.common.db,self.paid.db,self.j.db,worker.db);before=tuple(x.total_changes for x in connections)
            a,b=review.review(good,U(778),saved_tick+1,saved_tick+5);permit=signed(PERMIT,a,b,key(132))
            self.assertEqual((permit['nextBoot'],permit['entity'],permit['generation']), (U(778),v['entity'],g));self.assertEqual(tuple(x.total_changes for x in connections),before)
            with self.assertRaises(ValueError):review.review(good,worker.boot,saved_tick+1,saved_tick+5)
            with self.assertRaises(ValueError):review.review(StoppedExport(d,good.raw,b'0'*32),U(778),saved_tick+1,saved_tick+5)
            for rows in ([],[native_entity(entity,pokemon,owned=True)],[native_entity(entity,pokemon,uncatchable=False)],[native_entity(entity,pokemon),ordinary(pokemon)],[native_entity(entity,pokemon),native_entity(entity,pokemon)],[native_entity(entity,pokemon,extra=arr('NestedAlias',pokemon.bytes))]):
                with self.assertRaises(ValueError):review.review(build(rows),U(778),saved_tick+1,saved_tick+5)
            good=build([native_entity(entity,pokemon)])
            zero.write_bytes(b'tampered')
            with self.assertRaises(ValueError):review.review(good,U(778),saved_tick+1,saved_tick+5)
            zero.write_bytes(b'')
            self.assertEqual(tuple(x.total_changes for x in connections),before)
            self.assertEqual(self.ext.retained(g,p,saved_tick+1),v)
        finally:worker.close()
    def test_optional_actual_stock_region_parser(self):
        path=os.getenv('ORIGINS_FISHING_NATIVE_STOCK_FIXTURE')
        if not path:self.skipTest('actual isolated stock region fixture not supplied')
        d=Path(path);r=json.loads((d/'receipt.json').read_text());before,after,entity,pokemon,region,cx,cz=r['nativeObservations'][0].split()[-7:];e,b=UUID(entity).bytes,UUID(pokemon).bytes
        original=(d/'native-fishing-presence.mca').read_bytes();terminal=(d/'native-fishing-terminal.mca').read_bytes()
        self.assertEqual((h(original),h(terminal)),(before,after));self.assertIsNotNone(active_region(original,'entities/'+region,e,b,(int(cx),int(cz)))[2]);self.assertIsNone(active_region(terminal,'entities/'+region,e,b,(int(cx),int(cz)))[2])
        with self.assertRaises(ValueError):active_region(original,'entities/'+region,e,b,(int(cx)+1,int(cz)))
