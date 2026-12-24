"""Synthetic complete stopped export fixtures only, not a native cleanup."""
from test_selected_guardian_journal import Test as SelectedFixture,uid,key,sign
from selected_guardian_retirement import *
from test_saved_absence import root,compound,integer,long,region,ordinary,pokemon
from uuid import UUID
import tempfile,gzip,unittest
class Test(SelectedFixture):
    def test_complete_absence_and_retirement(self):
        v=self.prepare('reedglass','solo');now=v['started']+5
        authority=Retirement(self.j,key(81),key(82),explicit=True)
        flush=dict(scope=self.scope,run=v['run'],nonce=v['nonce'],permitSha=v['permitSha'],reason='loss',seats=v['seats'],specimens=v['specimens'],removed=now-1,saved=now,boot=uid(900000),safeOriginalSeatsSha='a'*64)
        raw,tag=sign(FLUSH,flush,key(81))
        with tempfile.TemporaryDirectory() as t:
            path=Path(t);path.chmod(0o700);(path/'entities').mkdir();f=path/'entities/r.0.0.mca'
            level=gzip.compress(root(compound('Data',integer('DataVersion',3955)+long('Time',now))));(path/'level.dat').write_bytes(level)
            def snap(rows):
                f.write_bytes(region(rows));m=canonical(dict(schema=SNAPSHOT,scope=self.scope,flushSha=digest(raw),levelSha256=digest(level),entityRegions={'entities/r.0.0.mca':digest(f.read_bytes())}))
                return m,hmac.digest(key(82),m,'sha256').hex()
            bad=snap([pokemon(UUID(int=77),UUID(hex=v['specimens'][0][1]))])
            with self.assertRaises(ValueError):authority.authorize(path,raw,tag,*bad,now)
            good=snap([ordinary(UUID(int=77))])
            r,rt=authority.authorize(path,raw,tag,*good,now)
            self.assertEqual(self.j.retire(r,rt,now),'retired')
    def test_online_native_flush_alias_and_empty_complete_roster(self):
        from selected_guardian_online_retirement import OnlineRetirement,STAGE
        v=self.prepare('reedglass','solo');now=v['started']+5
        authority=OnlineRetirement(self.j,key(81),key(82),key(83),explicit=True)
        flush=dict(scope=self.scope,run=v['run'],nonce=v['nonce'],permitSha=v['permitSha'],reason='loss',seats=v['seats'],specimens=v['specimens'],removed=now-1,saved=now,boot=uid(900000),safeOriginalSeatsSha='a'*64);fr,ft=sign(FLUSH,flush,key(81))
        live=self.path.parent/'live';live.mkdir(mode=0o700);(live/'entities').mkdir()
        (live/'level.dat').write_bytes(gzip.compress(root(compound('Data',integer('DataVersion',3955)+long('Time',now)))))
        st=live.stat();stage=dict(scope=self.scope,boot=flush['boot'],rootPathSha=digest(str(live).encode()),rootDevice=str(st.st_dev),rootInode=str(st.st_ino),issuedTick=now-1,expiresTick=now+100,nativeInstallationProofSha='b'*64);sr,st=sign(STAGE,stage,key(82))
        p=live/'entities/r.0.0.mca';p.write_bytes(region([pokemon(UUID(int=77),UUID(hex=v['specimens'][0][1]))]))
        bad=authority.export(live,self.path.parent/'bad',fr,ft,sr,st,now)
        with self.assertRaises(ValueError):authority.issue(bad,now)
        p.unlink();good=authority.export(live,self.path.parent/'good',fr,ft,sr,st,now)
        raw,tag=authority.issue(good,now);self.assertEqual(self.j.retire(raw,tag,now),'retired')
    def test_later_native_save_manifest_clock_and_aliases_detached(self):
        # Synthetic NBT wall-clock fixture validates the new wire/policy,
        # independent of the real stock native later-save regression runner.
        from selected_guardian_online_retirement import OnlineRetirement,STAGE,EXPORT_LATER
        from dataclasses import replace
        v=self.prepare('reedglass','solo');saved=v['started']+5;now=saved+20
        authority=OnlineRetirement(self.j,key(81),key(82),key(83),explicit=True)
        flush=dict(scope=self.scope,run=v['run'],nonce=v['nonce'],permitSha=v['permitSha'],reason='loss',seats=v['seats'],specimens=v['specimens'],removed=saved-1,saved=saved,boot=uid(900000),safeOriginalSeatsSha='a'*64);fr,ft=sign(FLUSH,flush,key(81))
        live=self.path.parent/'later-live';live.mkdir(mode=0o700);(live/'entities').mkdir();st=live.stat()
        stage=dict(scope=self.scope,boot=flush['boot'],rootPathSha=digest(str(live).encode()),rootDevice=str(st.st_dev),rootInode=str(st.st_ino),issuedTick=saved-1,expiresTick=now+100,nativeInstallationProofSha='b'*64);sr,st=sign(STAGE,stage,key(82))
        def level(t):(live/'level.dat').write_bytes(gzip.compress(root(compound('Data',integer('DataVersion',3955)+long('Time',t)))))
        level(now+1)
        with self.assertRaises(ValueError):authority.export(live,self.path.parent/'future',fr,ft,sr,st,now)
        level(saved-1)
        with self.assertRaises(ValueError):authority.export(live,self.path.parent/'regressed',fr,ft,sr,st,now)
        level(saved+10);p=live/'entities/r.0.0.mca';p.write_bytes(region([pokemon(UUID(int=77),UUID(hex=v['specimens'][0][1]))]))
        bad=authority.export(live,self.path.parent/'later-alias',fr,ft,sr,st,now)
        with self.assertRaises(ValueError):authority.issue(bad,now)
        p.write_bytes(region([ordinary(UUID(int=77))]));good=authority.export(live,self.path.parent/'later-good',fr,ft,sr,st,now)
        domain,manifest=json.loads(good.manifest);self.assertEqual((domain,manifest['nativeSavedTick']),(EXPORT_LATER,saved+10))
        wrong,wt=sign(EXPORT_LATER,dict(manifest,nativeSavedTick=saved+11),key(83))
        with self.assertRaises(ValueError):authority.issue(replace(good,manifest=wrong,manifest_tag=wt),now)
        raw,tag=authority.issue(good,now);self.assertEqual(self.j.retire(raw,tag,now),'retired')
if __name__=='__main__':unittest.main()
