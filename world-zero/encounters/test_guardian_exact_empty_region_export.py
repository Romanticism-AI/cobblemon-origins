"""Detached exact empty native entity region placeholder export. This fixture
tests strict handling of native-shaped zero-byte files, not an actual server
save or authenticated completion. Stock capture naturally observed such files
in a distinct recorded native GameTest."""
import gzip,json,os,unittest
from dataclasses import replace
from uuid import UUID
from test_selected_guardian_journal import Test as Fixture,uid,key,sign
from selected_guardian_online_retirement import OnlineRetirement,STAGE,EXPORT_ZERO,EXPORT_LATER,EXPORT
from selected_guardian_retirement import FLUSH
from selected_guardian_journal import digest
from test_saved_absence import root,compound,integer,long,region,ordinary,pokemon

class Test(Fixture):
    def test_explicit_zero_region_and_single_link_copy(self):
        v=self.prepare('reedglass','solo');saved=v['started']+5;now=saved+10
        a=OnlineRetirement(self.j,key(81),key(82),key(83),explicit=True)
        f=dict(scope=self.scope,run=v['run'],nonce=v['nonce'],permitSha=v['permitSha'],reason='loss',seats=v['seats'],specimens=v['specimens'],removed=saved-1,saved=saved,boot=uid(900000),safeOriginalSeatsSha='a'*64)
        fr,ft=sign(FLUSH,f,key(81));live=self.path.parent/'live';live.mkdir(mode=0o700);(live/'entities').mkdir(mode=0o700)
        st=live.stat();stage=dict(scope=self.scope,boot=f['boot'],rootPathSha=digest(str(live).encode()),rootDevice=str(st.st_dev),rootInode=str(st.st_ino),issuedTick=saved-1,expiresTick=now+100,nativeInstallationProofSha='b'*64);sr,stag=sign(STAGE,stage,key(82))
        level=live/'level.dat';level.write_bytes(gzip.compress(root(compound('Data',integer('DataVersion',3955)+long('Time',now)))))
        empty=live/'entities/r.1.0.mca';empty.write_bytes(b'')
        other=live/'entities/r.0.0.mca';other.write_bytes(region([ordinary(UUID(int=77))]))
        os.link(other,live/'entities/r.2.0.mca')
        with self.assertRaises(ValueError):a.export(live,self.path.parent/'linked',fr,ft,sr,stag,now)
        (live/'entities/r.2.0.mca').unlink()
        level.write_bytes(b'')
        with self.assertRaises(ValueError):a.export(live,self.path.parent/'empty-level',fr,ft,sr,stag,now)
        level.write_bytes(gzip.compress(root(compound('Data',integer('DataVersion',3955)+long('Time',saved)))))
        same=a.export(live,self.path.parent/'same-clock-zero',fr,ft,sr,stag,now)
        self.assertEqual(json.loads(same.manifest)[1]['nativeSavedTick'],saved);a.issue(same,now)
        level.write_bytes(gzip.compress(root(compound('Data',integer('DataVersion',3955)+long('Time',now)))))
        later=a.export(live,self.path.parent/'zero',fr,ft,sr,stag,now);domain,m=json.loads(later.manifest)
        self.assertEqual((domain,m['zeroRegionPaths'],m['nativeSavedTick'],m['entityRegions']['entities/r.1.0.mca']),(EXPORT_ZERO,['entities/r.1.0.mca'],now,digest(b'')))
        self.assertEqual((later.root/'entities/r.1.0.mca').stat().st_size,0)
        # Manifest cannot omit a real placeholder, list a nonempty file as
        # empty, sign as historical V1/V2, or infer a missing file as absence.
        for changed in (dict(m,zeroRegionPaths=[]),dict(m,zeroRegionPaths=['entities/r.0.0.mca']),dict(m,entityRegions={'entities/r.0.0.mca':m['entityRegions']['entities/r.0.0.mca']})):
            raw,tag=sign(EXPORT_ZERO,changed,key(83))
            with self.assertRaises(ValueError):a.issue(replace(later,manifest=raw,manifest_tag=tag),now)
        changed={k:b for k,b in m.items() if k!='zeroRegionPaths'};raw,tag=sign(EXPORT_LATER,changed,key(83))
        with self.assertRaises(ValueError):a.issue(replace(later,manifest=raw,manifest_tag=tag),now)
        (later.root/'entities/r.1.0.mca').unlink()
        with self.assertRaises(ValueError):a.issue(later,now)
        # Exact original UUID alias still forbidden in any nonempty region,
        # even if another actual placeholder is present.
        other.write_bytes(region([pokemon(UUID(int=77),UUID(hex=v['specimens'][0][1]))]))
        alias=a.export(live,self.path.parent/'alias',fr,ft,sr,stag,now)
        with self.assertRaises(ValueError):a.issue(alias,now)
        other.write_bytes(region([ordinary(UUID(int=77))]))
        good=a.export(live,self.path.parent/'good',fr,ft,sr,stag,now);raw,tag=a.issue(good,now)
        self.assertEqual(self.j.retire(raw,tag,now),'retired')
if __name__=='__main__':unittest.main()
