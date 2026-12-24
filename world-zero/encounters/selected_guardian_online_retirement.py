"""Actual signed guardian native flush + stable live export verifier (OFF).
No loaded-only absence and no seat/reward mutation during export."""
from pathlib import Path
from dataclasses import dataclass
import hmac,json,os,stat
from hashlib import sha256
from native_stage33_scheduler import canonical,digest,signed,need,hexid,hashid,ticks
from selected_guardian_journal import SelectedJournal,RETIRE,ABANDON,CONTACTS
from selected_guardian_retirement import FLUSH
from selected_ordinary_saved_absence import entity_roster,read,region_scan,MAX_NBT,MAX_REGION,_finger,_fsync_dir,decode,field
STAGE='ORIGINS-CORRECTED-GUARDIAN-ACTUAL-LIVE-STAGE-V1'
EXPORT='ORIGINS-CORRECTED-GUARDIAN-ONLINE-EXPORT-V1'
EXPORT_LATER='ORIGINS-CORRECTED-GUARDIAN-ONLINE-EXPORT-LATER-NATIVE-SAVE-V2'
EXPORT_ZERO='ORIGINS-CORRECTED-GUARDIAN-ONLINE-EXPORT-EXACT-EMPTY-REGIONS-V3'
from mode_capture_saved_absence import exact_entity_region
def _copy_guardian_live(src,dst,limit,allow_empty):
    # Actual stock entity-region creation may leave a zero-byte placeholder.
    # Preserve its exact signed path and digest, never silently omit it. No
    # other empty file, symlink, hard link, foreign owner or special file.
    need(src.resolve(strict=True)==src,'unsafe actual guardian live source')
    fd=os.open(src,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    try:
        before=os.fstat(fd);need(stat.S_ISREG(before.st_mode) and before.st_uid==os.geteuid() and before.st_nlink==1 and (0 if allow_empty else 1)<=before.st_size<=limit,'unsafe exact native live file')
        os.fsync(fd);h=sha256();total=0;dst.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        outfd=os.open(dst,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        with os.fdopen(outfd,'wb') as out:
            while True:
                chunk=os.read(fd,1<<20)
                if not chunk:break
                total+=len(chunk);need(total<=limit,'growing native live file exceeds bound');h.update(chunk);out.write(chunk)
            out.flush();os.fsync(out.fileno())
        need(total==before.st_size and _finger(os.fstat(fd))==_finger(before)==_finger(src.lstat()),'native live file changed during exact fsynced copy')
        _fsync_dir(src.parent);_fsync_dir(dst.parent)
        return h.hexdigest(),_finger(before)
    finally:os.close(fd)

@dataclass(frozen=True)
class Snapshot:
    root:Path;flush:bytes;flush_tag:str;stage:bytes;stage_tag:str;manifest:bytes;manifest_tag:str
class OnlineRetirement:
    def __init__(self,j,flush_key,stage_key,export_key,*,explicit=False):
        keys=[flush_key,stage_key,export_key,j.deploy_key,*j.keys.values()]
        need(explicit is True and type(j) is SelectedJournal and 'completion' in j.keys and all(type(k)is bytes and len(k)==32 and any(k) for k in keys) and len(set(keys))==len(keys),'independent native corrected guardian retirement/export signers')
        self.j,self.flush_key,self.stage_key,self.export_key=j,flush_key,stage_key,export_key
    def _flush(self,raw,tag,now):
        v=signed(raw,tag,self.flush_key,FLUSH);base={'scope','run','nonce','permitSha','reason','seats','specimens','removed','saved','boot','safeOriginalSeatsSha'}
        abandon=v['reason']=='return-window-expired';need(set(v)==base|({'terminalSha','terminalTick','deadline'} if abandon else set()) and v['scope']==self.j.scope and (abandon or v['reason'] in ('cancelled','loss','fled','disconnect','uncertain-cleanup')) and ticks(v['removed'])<=ticks(v['saved'])<=now and hexid(v['boot']) not in (v['scope']['world'],v['scope']['deployment']),'exact current native guardian flush')
        hashid(v['safeOriginalSeatsSha'])
        with self.j.txn():
            self.j._gate(now);p,row=self.j._row(v['run'],now)
            need(all(p[k]==v[k] for k in ('scope','run','nonce','seats')) and v['permitSha']==digest(row[0]) and p['issued']<=v['removed'] and row[5] is not None and v['boot'] not in ({p['run'],p['nonce']}|{x for a in p['seats'] for x in a}|{x for a in v['specimens'] for x in a}),'wrong exact selected original run or native boot alias')
            prepared=self.j._part(p,row[5],row[6],'prepared',now);need(prepared['specimens']==v['specimens'] and self.j._burns(v['run'],prepared),'wrong exact native guardian specimens')
            if abandon:
                need(row[4]=='terminal' and v['terminalSha']==row[13]==digest(row[11]),'wrong actual unreturned terminal')
                t,deadline=self.j._unreturned_context(p,row,now)
                need(v['terminalTick']==t['observed'] and v['deadline']==deadline and deadline<=v['removed'],'unreturned original seat windows remain open')
            else:need(row[4] not in ('terminal','complete','retired','abandoned-unreturned'),'cannot failure-retire successful terminal')
        return v
    def _stage(self,raw,tag,f,now):
        s=signed(raw,tag,self.stage_key,STAGE)
        need(set(s)=={'scope','boot','rootPathSha','rootDevice','rootInode','issuedTick','expiresTick','nativeInstallationProofSha'} and s['scope']==self.j.scope and s['boot']==f['boot'] and ticks(s['issuedTick'])<=f['saved']<=now<=ticks(s['expiresTick'])<=s['issuedTick']+1200 and all(type(s[k])is str and s[k].isdigit() for k in ('rootDevice','rootInode')) and hashid(s['rootPathSha'])!=hashid(s['nativeInstallationProofSha']),'wrong exact independently signed guardian live root')
        return s
    def export(self,live,output,flush,flush_tag,stage,stage_tag,now):
        f=self._flush(flush,flush_tag,now);s=self._stage(stage,stage_tag,f,now)
        need(isinstance(live,Path) and live==live.resolve(strict=True) and isinstance(output,Path) and output.is_absolute() and not output.exists() and output.parent.resolve(strict=True)==output.parent and live not in output.parents,'separate private native guardian export')
        st=live.stat();need(st.st_uid==os.geteuid() and stat.S_ISDIR(st.st_mode) and digest(str(live).encode())==s['rootPathSha'] and str(st.st_dev)==s['rootDevice'] and str(st.st_ino)==s['rootInode'],'wrong actual live guardian root')
        files,dirs=entity_roster(live);output.mkdir(mode=0o700);pins={};hashes={}
        for d in sorted(dirs):(output/d).mkdir(parents=True,exist_ok=True)
        for n in sorted(files|{'level.dat'}):hashes[n],pins[n]=_copy_guardian_live(live/n,output/n,MAX_REGION if n in files else MAX_NBT,n in files)
        need(entity_roster(live)==(files,dirs) and all(_finger((live/n).stat())==p for n,p in pins.items()) and (live.stat().st_dev,live.stat().st_ino)==(st.st_dev,st.st_ino) and not any(p.name.startswith('level') and p.name.endswith('.dat') and p.name!='level.dat' for p in live.iterdir()),'native live save still changing')
        for base in (live,output):
            paths={base}
            for n in files|dirs|{'level.dat'}:
                p=base/n
                if n not in dirs:p=p.parent
                while p!=base:paths.add(p);p=p.parent
            for p in sorted(paths,key=lambda d:len(d.parts),reverse=True):_fsync_dir(p)
        _fsync_dir(output.parent)
        m=dict(scope=self.j.scope,boot=f['boot'],flushSha=digest(flush),stageSha=digest(stage+stage_tag.encode()),levelSha256=hashes['level.dat'],entityRegions={n:hashes[n] for n in files},entityDirectories=sorted(dirs),observed=now,durability='FSYNC_FILE_AND_DIRECTORY_STABLE_READBACK')
        level=read(output,'level.dat',MAX_NBT);need(digest(level)==m['levelSha256'],'changed exact copied native level')
        data=field(decode(level),'Data',10);native_save=ticks(field(data,'Time',4))
        need(field(data,'DataVersion',3)==3955 and f['saved']<=native_save<=now,'actual native saved guardian world clock outside original flush/current clock')
        # Keep historical V1 bytes unchanged when the exact original flush
        # still owns the saved world. A later native save uses a distinct
        # signed schema with the actual decoded disk clock.
        zero=sorted(n for n in files if pins[n][5]==0)
        domain=EXPORT_ZERO if zero else EXPORT if native_save==f['saved'] else EXPORT_LATER
        if domain!=EXPORT:m['nativeSavedTick']=native_save
        if zero:m['zeroRegionPaths']=zero
        raw=canonical([domain,m]);return Snapshot(output,flush,flush_tag,stage,stage_tag,raw,hmac.digest(self.export_key,raw,'sha256').hex())
    def issue(self,x,now):
        need(type(x)is Snapshot,'exact independently exported guardian snapshot')
        f=self._flush(x.flush,x.flush_tag,now);s=self._stage(x.stage,x.stage_tag,f,now)
        need(type(x.manifest)is bytes and 0<len(x.manifest)<2_000_000 and isinstance(x.manifest_tag,str) and hmac.compare_digest(hmac.digest(self.export_key,x.manifest,'sha256').hex(),x.manifest_tag),'invalid guardian export signature')
        domain,m=json.loads(x.manifest);base={'scope','boot','flushSha','stageSha','levelSha256','entityRegions','entityDirectories','observed','durability'}
        fields=base|({'nativeSavedTick','zeroRegionPaths'} if domain==EXPORT_ZERO else {'nativeSavedTick'} if domain==EXPORT_LATER else set())
        need(domain in (EXPORT,EXPORT_LATER,EXPORT_ZERO) and canonical([domain,m])==x.manifest and set(m)==fields and m['scope']==self.j.scope and m['boot']==f['boot'] and m['flushSha']==digest(x.flush) and m['stageSha']==digest(x.stage+x.stage_tag.encode()) and f['saved']<=ticks(m['observed'])<=now<=s['expiresTick'] and m['durability']=='FSYNC_FILE_AND_DIRECTORY_STABLE_READBACK','wrong exact guardian online manifest')
        expected_saved=f['saved'] if domain==EXPORT else ticks(m['nativeSavedTick'])
        need(domain==EXPORT or (f['saved']<expected_saved if domain==EXPORT_LATER else f['saved']<=expected_saved) and expected_saved<=m['observed'],'later native save is not inside exact independently observed clock')
        root=x.root;need(isinstance(root,Path) and root==root.resolve(strict=True),'exact private immutable guardian export');before=root.stat();need(stat.S_ISDIR(before.st_mode) and stat.S_IMODE(before.st_mode)==0o700 and before.st_uid==os.geteuid(),'private guardian export directory')
        files,dirs=entity_roster(root);need(set(m['entityRegions'])==files and m['entityDirectories']==sorted(dirs),'incomplete guardian entity roster')
        level=read(root,'level.dat',MAX_NBT);need(digest(level)==hashid(m['levelSha256']),'wrong exact native level save');data=field(decode(level),'Data',10);need(field(data,'DataVersion',3)==3955 and field(data,'Time',4)==expected_saved,'actual saved guardian world clock mismatch')
        ids={bytes.fromhex(hexid(i)) for r in f['specimens'] for i in r};scan=[];zero=[];region_pins={}
        for n in sorted(files):
            if domain==EXPORT_ZERO:
                chunks,count,pin=exact_entity_region(root,n,ids,hashid(m['entityRegions'][n]));region_pins[n]=pin
                if pin[5]==0:zero.append(n)
            else:
                raw=read(root,n,MAX_REGION);need(digest(raw)==hashid(m['entityRegions'][n]),'wrong actual native guardian region bytes');chunks,count=region_scan(raw,n,ids)
            scan.append([n,chunks,count,m['entityRegions'][n]])
        if domain==EXPORT_ZERO:need(zero and m['zeroRegionPaths']==zero and all(_finger((root/n).lstat())==pin for n,pin in region_pins.items()),'exact explicit zero-byte native region roster changed')
        need(entity_roster(root)==(files,dirs) and _finger(before)==_finger(root.stat()),'guardian export changed during native region scan')
        proof=[domain,digest(x.flush+x.flush_tag.encode()),digest(x.manifest+x.manifest_tag.encode()),scan,sorted(i.hex() for i in ids),f['saved']]
        if domain!=EXPORT:proof.append(expected_saved)
        if domain==EXPORT_ZERO:proof.append(zero)
        absence=digest(canonical(proof))
        v={k:f[k] for k in ('scope','run','nonce','seats','permitSha','reason','safeOriginalSeatsSha')};v.update(observed=now,nativeAbsenceSha=absence)
        domain=RETIRE
        if f['reason']=='return-window-expired':domain=ABANDON;v.update({k:f[k] for k in ('terminalSha','terminalTick','deadline')})
        raw=canonical([domain,v]);return raw,hmac.digest(self.j.keys['completion'],raw,'sha256').hex()
