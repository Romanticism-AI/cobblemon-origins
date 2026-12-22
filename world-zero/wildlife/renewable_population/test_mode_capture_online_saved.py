"""Offline native-shape fixtures, actual filesystem fsync and source HMACs."""
import unittest,tempfile,json,hmac
from pathlib import Path
from dataclasses import replace
from hashlib import sha256
from test_mode_capture_saved_absence import Cases
from mode_capture_online_saved import *
from fifty_scope import canonical as wire
from saved_absence import canonical,Refused
from test_cadence import uid

class Online(unittest.TestCase):
    def setUp(self):
        self.fx=Cases();self.fx.setUp();self.a=ModeCaptureOnlineSavedAuthority(self.fx.review,b'X'*32,b'Y'*32)
    def tearDown(self):self.fx.tearDown()
    def fixture(self,ok):
        f=self.fx;serial=f.terminal(ok);e,o=f.build(serial,ok);s=o.snapshot;m=json.loads(s.manifest);sc=f.s.fields();source=f.path/'receipts';source.mkdir(mode=0o700)
        n=source/(m['flush']+'.receipt');n.write_bytes(wire(dict(kind='NATIVE_CAPTURE_SAVE_FLUSH',scope=sc,fields=m['fields'],nativeTag=s.flush.hex(),regionalPayload=None,regionalTag=None,ballPayload=None,ballTag=None)));n.chmod(0o600)
        st=f.root.stat();stage=wire([STAGE,dict(scope={k:v for k,v in sc.items() if k!='modeSchema'},rootPathSha=sha256(str(f.root).encode()).hexdigest(),rootDevice=str(st.st_dev),rootInode=str(st.st_ino),orderedEnabled=['vanilla'],issuedTick=119,expiresTick=125)])
        sk=b'Z'*32;tag=hmac.digest(sk,stage,'sha256');out=f.path/'online'
        raw,mt=export_live(self.a,f.s,f.root,out,source,m['flush'],stage,tag,sk,121)
        manifest=json.loads(raw);fields=manifest['fields'];where='PARTY' if ok else 'ABSENT';e['settlement']='ONLINE';e['savedAbsenceProof']=sha256(raw+mt).hexdigest();e['ownedStorageProof' if ok else 'noOwnedStorageProof']=sha256(canonical([MANIFEST,sc,{k:fields[k] for k in IDS},manifest['storagePrimaries'],where])).hexdigest()
        stores=[]
        if ok:
            e.pop('nativeRestartProof')
            for store,typ in [('PARTY','playerpartystore'),('PC','pcstore')]:
                name=str(uid(20));primary=f'pokemon/{typ}/{name[:2]}/{name}.dat';p=wire(dict(schema=STORE,scope=sc,slot=fields['slot'],generation=1,entity=fields['entity'],pokemon=fields['pokemon'],actor=fields['capture_actor'],session=fields['capture_session'],terminalSerial=serial,terminalTick=115,queuedTick=119,location=where,store=store,presence='PRESENT' if store==where else 'ABSENT',serializedPrimarySha=manifest['storagePrimaries'][primary]));stores.append((p,hmac.digest(self.a.independent_keys[1],p,'sha256')))
            e['onlineStoreProof']=sha256(canonical([[p.hex(),t.hex()] for p,t in stores])).hexdigest()
        x=OnlineSnapshot(CaptureSnapshot(out,s.flush,raw,mt,b'' if ok else s.followup,b'' if ok else s.followup_tag),tuple(stores))
        return e,x
    def test_success_needs_both_native_serializations_and_live_fsync(self):
        e,x=self.fixture(True)
        self.assertIsNotNone(self.a.review(ONLINE_SUCCESS,self.fx.s,e,x))
        self.assertIsNone(self.a.review(ONLINE_SUCCESS,self.fx.s,e,replace(x,stores=x.stores[:1])))
        self.assertIsNone(self.fx.review.review(SUCCESS,self.fx.s,e,x.snapshot))
        p,t=x.stores[0];d=json.loads(p);d['serializedPrimarySha']='a'*64;p=wire(d);t=hmac.digest(self.a.independent_keys[1],p,'sha256')
        self.assertIsNone(self.a.review(ONLINE_SUCCESS,self.fx.s,e,replace(x,stores=((p,t),x.stores[1]))))
        path=x.snapshot.root/'level.dat';path.write_bytes(b'changed')
        self.assertIsNone(self.a.review(ONLINE_SUCCESS,self.fx.s,e,x))
    def test_actual_removal_separate_from_success(self):
        e,x=self.fixture(False)
        self.assertIsNotNone(self.a.review(ONLINE_FAILURE,self.fx.s,e,x))
        self.assertIsNone(self.a.review(ONLINE_MISS,self.fx.s,e,x))
        self.assertIsNone(self.a.review(ONLINE_SUCCESS,self.fx.s,e,x))
