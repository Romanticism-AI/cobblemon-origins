"""Actual corrected capture native saved artifact verifier. Pure native NBT
codecs reused, historical activation/retirement authority is not reused.
Worker reads/fsyncs/copies complete native world and storage primaries; actual
captured original or genuine absence independently derived before rearm.
"""
from pathlib import Path
from dataclasses import dataclass
from hashlib import sha256
import json,hmac,os,stat,sys
from native_stage33_scheduler import canonical,digest,signed,need,hexid,hashid,ticks
from corrected_capture_population import CorrectedCapturePopulation,FLUSH,STORE,SAVED,raw_auth,auth,wrap,macstr
from selected_ordinary_saved_absence import entity_roster
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'wildlife/renewable_population'))
from saved_absence import read,region_scan,MAX_REGION,MAX_NBT,_finger
from mode_capture_saved_absence import storage_roster,members,mon_id,verify_member,decode,field
from mode_capture_online_saved import _copy_stable,_fsync_dir
STAGE='ORIGINS-STAGE33-CORRECTED-CAPTURE-ACTUAL-LIVE-STAGE-V1'
EXPORT='ORIGINS-STAGE33-CORRECTED-CAPTURE-ONLINE-EXPORT-V1'
@dataclass(frozen=True)
class Snapshot:
    root:Path;flush:bytes;flush_tag:str;stage:bytes;stage_tag:str;manifest:bytes;manifest_tag:str
class CorrectedCaptureSavedArtifact:
    def __init__(self,population,stage_key,export_key,*,explicit=False):
        need(explicit is True and type(population)is CorrectedCapturePopulation,'explicit actual corrected capture artifact worker')
        independent=[stage_key,export_key,*population.keys.values(),population.j.deploy_key,*population.j.keys.values(),population.physical._key]
        need(all(type(k)is bytes and len(k)==32 and any(k) for k in independent) and len(set(independent))==len(independent),'independent actual stage/export/native receipt keys')
        self.pop=population;self.stage_key=stage_key;self.export_key=export_key
    def _flush(self,raw,tag,now):
        f=auth(raw,tag,self.pop.keys['flush'],FLUSH)
        with self.pop.j.txn():
            self.pop._gate(now);r,p=self.pop._row(f['slot'],f['generation']);seat=self.pop._seat(r,p)
            need(r[20]==raw and r[21]==macstr(tag) and f['scope']==self.pop.scope and (f['terminalSerial'],f['terminalTick'],f['reason'])==(r[13],r[14],r[15]) and all(f[k]==seat[k] for k in ('entity','pokemon','actor','session','ballReservation')) and f['terminalTick']<ticks(f['flushTick'])<=now,'wrong retained actual native capture flush')
        return f
    def _stage(self,raw,tag,f,now):
        s=auth(raw,tag,self.stage_key,STAGE)
        need(set(s)=={'scope','boot','policySha','rootPathSha','rootDevice','rootInode','issuedTick','expiresTick','nativeInstallationProofSha'} and s['scope']==self.pop.scope and s['boot']==f['boot'] and s['policySha']==self.pop.a['policySha'] and ticks(s['issuedTick'])<=f['flushTick']<=now<=ticks(s['expiresTick'])<=s['issuedTick']+1200 and all(type(s[k])is str and s[k].isdigit() for k in ('rootDevice','rootInode')) and hashid(s['rootPathSha'])!=hashid(s['nativeInstallationProofSha']),'wrong independently current actual live stage')
        return s
    def export(self,live,output,flush,flush_tag,stage,stage_tag,now):
        flush_tag=macstr(flush_tag);stage_tag=macstr(stage_tag);f=self._flush(flush,flush_tag,now);s=self._stage(stage,stage_tag,f,now)
        need(type(live)is type(Path()) and live.is_absolute() and live.resolve(strict=True)==live and type(output)is type(Path()) and output.is_absolute() and not output.exists() and output.parent.resolve(strict=True)==output.parent and live not in output.parents,'separate private live export')
        st=live.stat();need(st.st_uid==os.geteuid() and stat.S_ISDIR(st.st_mode) and digest(str(live).encode())==s['rootPathSha'] and str(st.st_dev)==s['rootDevice'] and str(st.st_ino)==s['rootInode'],'wrong actual live root')
        regions,dirs=entity_roster(live);storage=storage_roster(live);output.mkdir(mode=0o700);pins={};hashes={}
        for d in sorted(dirs):(output/d).mkdir(parents=True,exist_ok=True)
        for n in sorted(regions|{'level.dat'}|set(storage.values())):hashes[n],pins[n]=_copy_stable(live/n,output/n,MAX_REGION if n in regions else MAX_NBT)
        need(entity_roster(live)==(regions,dirs) and storage_roster(live)==storage and all(_finger((live/n).stat())==x for n,x in pins.items()) and (live.stat().st_dev,live.stat().st_ino)==(st.st_dev,st.st_ino) and not any(p.name.startswith('level') and p.name.endswith('.dat') and p.name!='level.dat' for p in live.iterdir()),'actual live save still changing')
        for base in (live,output):
            paths={base}
            for n in set(pins)|dirs:
                p=base/n
                if n not in dirs:p=p.parent
                while p!=base:paths.add(p);p=p.parent
            for p in sorted(paths,key=lambda d:len(d.parts),reverse=True):_fsync_dir(p)
        _fsync_dir(output.parent)
        m=dict(scope=self.pop.scope,boot=f['boot'],flushSha=digest(flush),stageSha=digest(stage+stage_tag.encode()),levelSha256=hashes['level.dat'],entityRegions={n:hashes[n] for n in regions},entityDirectories=sorted(dirs),storagePrimaries={n:hashes[n] for n in storage.values()},observed=now,durability='FSYNC_FILE_AND_DIRECTORY_STABLE_READBACK')
        raw=canonical([EXPORT,m]);return Snapshot(output,flush,flush_tag,stage,stage_tag,raw,hmac.digest(self.export_key,raw,'sha256').hex())
    def review(self,x,now):
        need(type(x)is Snapshot,'actual independently exported native capture world')
        f=self._flush(x.flush,x.flush_tag,now);s=self._stage(x.stage,x.stage_tag,f,now)
        need(type(x.manifest)is bytes and 0<len(x.manifest)<4_000_000 and type(x.manifest_tag)is str and hmac.compare_digest(hmac.digest(self.export_key,x.manifest,'sha256').hex(),x.manifest_tag),'wrong actual capture world export HMAC')
        domain,m=json.loads(x.manifest);need(domain==EXPORT and canonical([domain,m])==x.manifest and set(m)=={'scope','boot','flushSha','stageSha','levelSha256','entityRegions','entityDirectories','storagePrimaries','observed','durability'} and m['scope']==self.pop.scope and m['boot']==f['boot'] and m['flushSha']==digest(x.flush) and m['stageSha']==digest(x.stage+x.stage_tag.encode()) and f['flushTick']<=ticks(m['observed'])<=now<=s['expiresTick'] and m['durability']=='FSYNC_FILE_AND_DIRECTORY_STABLE_READBACK','wrong actual capture export manifest')
        root=x.root;need(type(root)is type(Path()) and root.is_absolute() and root.resolve(strict=True)==root,'wrong private native export root');before=root.stat();need(stat.S_ISDIR(before.st_mode) and stat.S_IMODE(before.st_mode)==0o700 and before.st_uid==os.geteuid(),'private actual native snapshot')
        regions,dirs=entity_roster(root);storage=storage_roster(root);need(set(m['entityRegions'])==regions and m['entityDirectories']==sorted(dirs) and set(m['storagePrimaries'])==set(storage.values()) and all((f['actor'],k) in storage for k in ('playerpartystore','pcstore')),'incomplete actual Anvil/storage roster')
        level=read(root,'level.dat',MAX_NBT);need(digest(level)==hashid(m['levelSha256']),'wrong actual level file');data=field(decode(level),'Data',10);need(field(data,'DataVersion',3)==3955 and field(data,'Time',4)==f['flushTick'],'wrong actual saved native world clock')
        aliases={bytes.fromhex(f[k]) for k in ('entity','pokemon')};fingerprints={'level.dat':_finger((root/'level.dat').stat())}
        for n in sorted(regions):
            raw=read(root,n,MAX_REGION);need(digest(raw)==hashid(m['entityRegions'][n]),'changed actual entity region');region_scan(raw,n,aliases);fingerprints[n]=_finger((root/n).stat())
        success=f['reason']=='NATIVE_CAPTURE';seen=set();matched=[];where='ABSENT'
        with self.pop.j.txn():
            self.pop._gate(now);r,p=self.pop._row(f['slot'],f['generation'])
            if success:
                terminal=raw_auth(r[11],r[12],self.pop.keys['outcome'])[3];where=terminal['location'];stores=self.pop.j.db.execute('SELECT store,raw,mac FROM corrected_capture_storage WHERE slot=? AND generation=?',(f['slot'],f['generation'])).fetchall()
                need({x[0] for x in stores}=={'PARTY','PC'},'missing actual native Party/PC save completions')
                queued=None
                for store,raw,tag in stores:
                    v=raw_auth(raw,tag,self.pop.keys['store']);kind='playerpartystore' if store=='PARTY' else 'pcstore';n=storage[(f['actor'],kind)]
                    need(v['schema']==STORE and v['terminalSerial']==f['terminalSerial'] and v['terminalTick']==f['terminalTick'] and v['location']==where and v['store']==store and v['presence']==('PRESENT' if where==store else 'ABSENT') and f['terminalTick']<=v['queuedTick']<=f['flushTick'] and v['serializedPrimarySha']==m['storagePrimaries'][n],'actual storage completion bytes differ from fsynced primary')
                    if queued is None:queued=v['queuedTick']
                    need(queued==v['queuedTick'],'different native storage save batches')
            else:need(r[18] is not None and r[0]=='removed','missing actual native failed/missed original removal')
            site=dict(species=p['species'],level=p['level'],capture_actor=f['actor'])
        for (account,kind),n in sorted(storage.items()):
            raw=read(root,n,MAX_NBT);need(digest(raw)==hashid(m['storagePrimaries'][n]),'changed actual native storage primary');fingerprints[n]=_finger((root/n).stat())
            for loc,d in members(raw,kind):
                uid=mon_id(d).hex;need(uid not in seen and uid!=f['entity'],'duplicate storage UID or entity alias');seen.add(uid)
                if uid==f['pokemon']:
                    need(success and account==f['actor'],'foreign owner or failed/missed stored alias');verify_member(d,site,loc)
                    if self.pop.custody is not None:
                        from corrected_capture_custody_clear import exact_marker
                        exact_marker(d,p,digest(r[2]))
                    matched.append(loc)
                need(len(seen)<=300_000,'unbounded storage members')
        need(matched==([where] if success else []),'actual saved owned original/absence mismatch')
        need(entity_roster(root)==(regions,dirs) and storage_roster(root)==storage and all(_finger((root/n).stat())==p for n,p in fingerprints.items()) and (root.stat().st_dev,root.stat().st_ino)==(before.st_dev,before.st_ino),'immutable native artifact changed during review')
        world_sha=digest(x.manifest+x.manifest_tag.encode());owned_sha=digest(canonical([EXPORT,self.pop.scope,f['terminalSerial'],m['storagePrimaries'],where]))
        site_policy=self.pop.sites[f['slot']];lo,hi=site_policy['cooldownMinTicks'],site_policy['cooldownMaxTicks'];ready=now+lo+int(digest(canonical([self.pop.scope,f['slot'],f['generation'],f['terminalSerial'],world_sha])),16)%(hi-lo+1)
        return dict(scope=self.pop.scope,slot=f['slot'],generation=f['generation'],entity=f['entity'],pokemon=f['pokemon'],terminalSerial=f['terminalSerial'],reason=f['reason'],flushSha=digest(x.flush),worldExportSha=world_sha,ownedStorageSha=owned_sha,observed=now,readyAt=ready,outcome='EXACT_NATIVE_SAVED_ABSENCE_AND_OWNED_CUSTODY')
    def retire(self,x,now):
        v=self.review(x,now);raw,tag=wrap(SAVED,v,self.pop.keys['saved']);authority=self
        class Host:
            def exact_verified_capture_saved_artifact(self,body,flush,t):
                return body==v and body['flushSha']==digest(x.flush) and authority.review(x,t)==v
        return self.pop.retire(raw,tag,Host(),now)
