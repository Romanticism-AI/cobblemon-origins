import os,unittest,tempfile,hmac
from hashlib import sha256
from dataclasses import replace
from pathlib import Path
from fifty_capture_artifact import CaptureStorage,CapturePolicy,Scope,DOMAIN,Refused,open_live
from reward_outbox import encoded
from test_capture_save_artifact import root,field,compound,num,party,pc,member,u
KEY=bytes(range(1,33))
class Approved(CapturePolicy):
    def review(self,scope,profile):return scope.capture_lane=='DISTINCT_CAPTURE_ONLY' and scope.paid_capture_proof=='a'*64
class Tests(unittest.TestCase):
    def setup(self,base,species='cobblemon:axew',party_bytes=None,pc_bytes=None,level_time=400):
        # F063 root is not one of the old 13; exact new candidate only.
        p=[base/'level.dat',base/'pokemon/playerpartystore/00'/f'{u(5)}.dat',base/'pokemon/pcstore/00'/f'{u(5)}.dat']
        data=[root(field('Data',10,compound(field('DataVersion',3,num(3955)),field('Time',4,num(level_time,'q'))))),party_bytes if party_bytes is not None else party(field('Slot0',10,member(species=species))),pc_bytes if pc_bytes is not None else pc()]
        for f,b in zip(p,data):f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
        return Scope(u(1),u(2),u(5),u(6),u(8),u(3),u(4),u(7),u(9),'F063',species,'Moltres','b'*64,'a'*64,100,400,*(sha256(x).hexdigest() for x in data))
    def wire(self,s):
        raw=encoded([DOMAIN,s.payload()]).encode('ascii');return raw,hmac.digest(KEY,raw,'sha256').hex()
    def test_new_root_exact_native_storage_and_fail_closed(self):
        cat=os.getenv('ORIGINS_CANONICAL_CATALOG')
        if not cat:self.skipTest('exact catalog required')
        raw=Path(cat).read_bytes();reader=CaptureStorage(raw,Approved())
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);s=self.setup(base);m,t=self.wire(s)
            with self.assertRaises(PermissionError):open_live()
            with self.assertRaises(Refused):CaptureStorage(raw,CapturePolicy()).verify(base,s,m,t,KEY)
            a=reader.verify(base,s,m,t,KEY);self.assertEqual(a['location'],'PARTY');self.assertFalse(a['captureAuthority']);self.assertFalse(a['nativeRestartProven'])
            for change in (dict(stage='b'*64),dict(species='cobblemon:fraxure'),dict(realm='Articuno'),dict(entity=s.specimen),dict(saved_tick=401),dict(capture_lane='MANAGED_COMBAT_B')):
                q=replace(s,**change);w,tag=self.wire(q)
                with self.assertRaises(Refused):reader.verify(base,q,w,tag,KEY)
            with self.assertRaises(Refused):reader.verify(base,s,m,'0'*64,KEY)
            q=self.setup(base,party_bytes=party(field('Slot0',10,member(species=s.species,flag='uncatchable'))));w,tag=self.wire(q)
            with self.assertRaises(Refused):reader.verify(base,q,w,tag,KEY)
            q=self.setup(base,party_bytes=party(),pc_bytes=pc(field('Slot0',10,member(species=s.species))));w,tag=self.wire(q);self.assertEqual(reader.verify(base,q,w,tag,KEY)['location'],'PC')
if __name__=='__main__':unittest.main()
