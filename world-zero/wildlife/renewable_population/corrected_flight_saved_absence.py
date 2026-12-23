"""OFF independent native flight flush and stable actual live-world/entity/storage absence scan.
No ordinary, capture, field, guardian or reward source is produced here.
"""
from dataclasses import dataclass
from pathlib import Path
import hmac,json,os,stat
from native_stage33_scheduler import canonical,digest,signed,need,hexid,hashid,ticks
from selected_ordinary_saved_absence import entity_roster,read,region_scan,MAX_REGION,MAX_NBT,_finger,decode,field,_copy_stable,_fsync_dir
from corrected_flight_lifecycle_journal import Journal,FLUSH,ABSENCE,POLICY,MODE,SLOT
from mode_capture_saved_absence import storage_roster,members
from capture_save_artifact import mon_id
STAGE='ORIGINS-CORRECTED-FLIGHT-ACTUAL-LIVE-STAGE-V1'
EXPORT='ORIGINS-CORRECTED-FLIGHT-ONLINE-ENTITY-EXPORT-V1'
@dataclass(frozen=True)
class Snapshot:
    root:Path;flush:bytes;flushTag:str;stage:bytes;stageTag:str;manifest:bytes;manifestTag:str
class FlightSavedAbsence:
    def __init__(self,journal,stage_key,export_key,*,explicit=False):
        need(explicit is True and type(journal)is Journal,'explicit independent flight file absence authority')
        allkeys=[stage_key,export_key,journal.key,*journal.keys.values(),journal.p._key,journal.j.deploy_key,*journal.j.keys.values()]
        need(all(type(k)is bytes and len(k)==32 and any(k) for k in allkeys) and len(set(allkeys))==len(allkeys) and all(digest(k) not in (journal.approval[2],journal.p.approval[2]) for k in allkeys),'independent flight stage/export/native keys')
        self.flight=journal;self.stage_key=stage_key;self.export_key=export_key
    def _flush(self,raw,tag,now):
        f=signed(raw,tag,self.flight.keys['flush'],FLUSH)
        with self.flight.j.txn():
            self.flight._gate(now);v=self.flight._latest();need(v and v['phase']!='RETIRED' and v['removeSha'],'no retained signed flight removal')
            want=dict(**self.flight._common(v),boundSha=v['boundSha'],dueSha=v['dueSha'],armSha=v['armSha'],endSha=v['endSha'],removeSha=v['removeSha'],observed=f['observed'],flushTick=f['flushTick'],boot=f['boot'],actualRemoval=True,explicitFlush=True,loadedAbsence=True)
            need(f==want and hexid(f['boot']) not in (self.flight.j.scope['world'],self.flight.j.scope['deployment'],v['entity'],v['pokemon']) and v['observed']<=ticks(f['observed'])<=v['removeExpires'] and f['observed']<=ticks(f['flushTick'])<=now,'wrong true-flush flight generation boundary')
        return f
    def _stage(self,raw,tag,f,now):
        s=signed(raw,tag,self.stage_key,STAGE)
        need(set(s)=={'scope','boot','flightPolicy','rootPathSha','rootDevice','rootInode','issuedTick','expiresTick','nativeInstallationProofSha'} and s['scope']==self.flight.j.scope and s['boot']==f['boot'] and s['flightPolicy']==POLICY and ticks(s['issuedTick'])<=f['flushTick']<=now<=ticks(s['expiresTick'])<=s['issuedTick']+1200 and all(type(s[k])is str and s[k].isdigit() for k in ('rootDevice','rootInode')),'wrong independently admitted flight live stage')
        need(hashid(s['rootPathSha'])!=hashid(s['nativeInstallationProofSha']),'invalid stage alias')
        return s
    def export(self,live,output,flush,flush_tag,stage,stage_tag,now):
        f=self._flush(flush,flush_tag,now);s=self._stage(stage,stage_tag,f,now)
        need(type(live)is type(Path()) and live.is_absolute() and live.resolve(strict=True)==live and type(output)is type(Path()) and output.is_absolute() and not output.exists() and output.parent.resolve(strict=True)==output.parent and live not in output.parents,'separate private flight native export')
        st=live.stat();need(st.st_uid==os.geteuid() and stat.S_ISDIR(st.st_mode) and digest(str(live).encode())==s['rootPathSha'] and str(st.st_dev)==s['rootDevice'] and str(st.st_ino)==s['rootInode'],'wrong independently approved flight root')
        regions,dirs=entity_roster(live);stores=storage_roster(live);output.mkdir(mode=0o700);hashes={};pins={}
        for d in sorted(dirs|{'pokemon/playerpartystore','pokemon/pcstore'}):(output/d).mkdir(parents=True,exist_ok=True)
        for n in stores.values():(output/n).parent.mkdir(parents=True,exist_ok=True)
        for n in sorted(regions|{'level.dat'}|set(stores.values())):hashes[n],pins[n]=_copy_stable(live/n,output/n,MAX_REGION if n in regions else MAX_NBT)
        need(entity_roster(live)==(regions,dirs) and storage_roster(live)==stores and all(_finger((live/n).stat())==p for n,p in pins.items()) and (live.stat().st_dev,live.stat().st_ino)==(st.st_dev,st.st_ino) and not any(p.name.startswith('level') and p.name.endswith('.dat') and p.name!='level.dat' for p in live.iterdir()),'flight actual live save changed during stable export')
        for base in (live,output):
            paths={base}
            for n in set(pins)|dirs:
                p=base/n
                if n not in dirs:p=p.parent
                while p!=base:paths.add(p);p=p.parent
            for q in sorted(paths,key=lambda d:len(d.parts),reverse=True):_fsync_dir(q)
        _fsync_dir(output.parent)
        m=dict(scope=self.flight.j.scope,boot=f['boot'],flightPolicy=POLICY,flushSha=digest(flush),stageSha=digest(stage+stage_tag.encode()),levelSha256=hashes['level.dat'],entityRegions={n:hashes[n] for n in regions},entityDirectories=sorted(dirs),storagePrimaries={n:hashes[n] for n in stores.values()},observed=now,durability='FSYNC_FILE_AND_DIRECTORY_STABLE_READBACK')
        raw=canonical([EXPORT,m]);tag=hmac.digest(self.export_key,raw,'sha256').hex();return Snapshot(output,flush,flush_tag,stage,stage_tag,raw,tag)
    def issue(self,x,now):
        need(type(x)is Snapshot,'private stable actual flight export required');f=self._flush(x.flush,x.flushTag,now);s=self._stage(x.stage,x.stageTag,f,now)
        need(type(x.manifest)is bytes and 0<len(x.manifest)<2_000_000 and type(x.manifestTag)is str and hmac.compare_digest(hmac.digest(self.export_key,x.manifest,'sha256').hex(),x.manifestTag),'invalid independent flight export tag')
        domain,m=json.loads(x.manifest);need(domain==EXPORT and canonical([EXPORT,m])==x.manifest and set(m)=={'scope','boot','flightPolicy','flushSha','stageSha','levelSha256','entityRegions','entityDirectories','storagePrimaries','observed','durability'} and m['scope']==self.flight.j.scope and m['boot']==f['boot'] and m['flightPolicy']==POLICY and m['flushSha']==digest(x.flush) and m['stageSha']==digest(x.stage+x.stageTag.encode()) and f['flushTick']<=ticks(m['observed'])<=now<=s['expiresTick'] and m['durability']=='FSYNC_FILE_AND_DIRECTORY_STABLE_READBACK','wrong exact flight live export')
        root=x.root;need(type(root)is type(Path()) and root.is_absolute() and root.resolve(strict=True)==root,'wrong actual exported flight root')
        before=root.stat();need(stat.S_ISDIR(before.st_mode) and stat.S_IMODE(before.st_mode)==0o700 and before.st_uid==os.geteuid(),'private actual flight export')
        files,dirs=entity_roster(root);need(type(m['entityRegions'])is dict and set(m['entityRegions'])==files and m['entityDirectories']==sorted(dirs),'incomplete flight entity region roster')
        fingerprints={'level.dat':_finger((root/'level.dat').stat())};level=read(root,'level.dat',MAX_NBT);need(digest(level)==hashid(m['levelSha256']),'wrong actual native flight level.dat');data=field(decode(level),'Data',10)
        need(field(data,'DataVersion',3)==3955 and field(data,'Time',4)==f['flushTick'],'native saved field clock mismatch')
        aliases={bytes.fromhex(f[k]) for k in ('entity','pokemon')};scan=[]
        for n in sorted(files):
            fingerprints[n]=_finger((root/n).stat());raw=read(root,n,MAX_REGION);need(digest(raw)==hashid(m['entityRegions'][n]),'wrong actual flight region bytes');chunks,count=region_scan(raw,n,aliases);scan.append([n,chunks,count,m['entityRegions'][n]])
        stores=storage_roster(root);sp=m['storagePrimaries'];need(type(sp)is dict and set(sp)==set(stores.values()),'incomplete primary Cobblemon storage roster')
        seen=set()
        for (account,kind),n in sorted(stores.items()):
            fingerprints[n]=_finger((root/n).stat());raw=read(root,n,MAX_NBT);need(digest(raw)==hashid(sp[n]),'wrong stored primary bytes')
            for _,doc in members(raw,kind):
                ident=mon_id(doc).hex;need(ident not in seen and ident not in (f['entity'],f['pokemon']),'actual flight UUID remains in native owned storage')
                seen.add(ident);need(len(seen)<=300000,'bounded primary storage member roster')
        need(entity_roster(root)==(files,dirs) and storage_roster(root)==stores and all(_finger((root/n).stat())==pin for n,pin in fingerprints.items()) and _finger(before)==_finger(root.stat()),'actual flight export changed during scan')
        # Bind full original flush, export manifest, exact level file and complete entity region scan.
        entity_scan=digest(canonical([EXPORT,digest(x.manifest+x.manifestTag.encode()),m['levelSha256'],m['entityDirectories'],scan,sp,sorted(hexid(f[k]) for k in ('entity','pokemon'))]))
        v={k:f[k] for k in ('scope','mode','policy','slot','generation','entity','pokemon','boundSha','dueSha','armSha','endSha','removeSha','observed','flushTick','boot','actualRemoval','explicitFlush','loadedAbsence')};v.update(flushSha=digest(x.flush),entityFileSha=entity_scan,durableNativeAbsence=True,flightOnly=True,rewardDelivered=False)
        raw=canonical([ABSENCE,v]);return raw,hmac.digest(self.flight.keys['absence'],raw,'sha256').hex()
