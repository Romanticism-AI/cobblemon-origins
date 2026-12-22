"""Independent native corrected ordinary save-flush + stable live-world export.
No server mutation. Full native entity-region scan precedes signed retirement;
complete empty entity directory is valid only under actual signed native flush
and exact independently reviewed live world/file identity.
"""
from dataclasses import dataclass
from pathlib import Path
from hashlib import sha256
import hmac,json,os,re,stat,sys
from native_stage33_scheduler import canonical,digest,signed,need,hexid,hashid,ticks
from selected_ordinary_population import SelectedOrdinaryPopulation,ABSENCE
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'wildlife/renewable_population'))
from saved_absence import read,region_scan,MAX_REGION,MAX_NBT,_finger
from capture_save_artifact import decode,field
from mode_capture_online_saved import _copy_stable,_fsync_dir
FLUSH='ORIGINS-STAGE33-CORRECTED-ORDINARY-NATIVE-FLUSH-V1'
STAGE='ORIGINS-STAGE33-CORRECTED-ORDINARY-ACTUAL-LIVE-STAGE-V1'
EXPORT='ORIGINS-STAGE33-CORRECTED-ORDINARY-ONLINE-EXPORT-V1'
@dataclass(frozen=True)
class Snapshot:
    root:Path;flush:bytes;flush_tag:str;stage:bytes;stage_tag:str;manifest:bytes;manifest_tag:str
def entity_roster(root):
    files=set();dirs_seen=set()
    need((root/'entities').is_dir() and not (root/'entities').is_symlink(),'actual overworld entity directory required')
    for d,dirs,names in os.walk(root,followlinks=False):
        p=Path(d);need(p.resolve(strict=True)==p and p.stat().st_uid==os.geteuid(),'unsafe native entity directory')
        for n in dirs:need(not (p/n).is_symlink(),'native directory alias')
        if p.name!='entities':continue
        need(not dirs,'unexpected entity region subdirectory');dirs_seen.add(p.relative_to(root).as_posix())
        for n in names:
            need(bool(re.fullmatch(r'r\.-?[0-9]+\.-?[0-9]+\.mca',n)),'unknown/external entity region file')
            files.add((p/n).relative_to(root).as_posix())
    need('entities' in dirs_seen and len(files)<=4096 and len(dirs_seen)<=32,'bounded complete entity roster')
    return files,dirs_seen
class CorrectedOrdinarySavedAbsence:
    def __init__(self,population,flush_key,stage_key,export_key,absence_key,*,explicit=False):
        need(explicit is True and type(population) is SelectedOrdinaryPopulation and absence_key==population.keys['absence'],'exact independent corrected absence authority')
        allkeys=[flush_key,stage_key,export_key,*population.keys.values(),population.j.deploy_key,*population.j.keys.values()]
        need(all(type(x) is bytes and len(x)==32 and any(x) for x in allkeys) and len(set(allkeys))==len(allkeys),'independent flush/live-stage/export/retirement authorities')
        self.pop=population;self.flush_key=flush_key;self.stage_key=stage_key;self.export_key=export_key;self.absence_key=absence_key
    def _flush(self,raw,tag,now):
        v=signed(raw,tag,self.flush_key,FLUSH)
        need(set(v)=={'scope','slot','generation','entity','pokemon','terminalSha','terminalTick','flushTick','boot'} and v['scope']==self.pop.j.scope and ticks(v['terminalTick'])<ticks(v['flushTick'])<=now and hexid(v['boot']) not in (v['scope']['world'],v['scope']['deployment'],v['entity'],v['pokemon']),'wrong exact corrected native flush')
        with self.pop.j.txn():
            self.pop._gate(now);r=self.pop._row(v['slot'],v['generation'])
            need(r[0]=='terminal' and (r[1],r[2],digest(r[13]),json.loads(r[13])[1]['observed'])==(hexid(v['entity']),hexid(v['pokemon']),hashid(v['terminalSha']),v['terminalTick']),'wrong retained native terminal for save')
        return v
    def _stage(self,raw,tag,f,now):
        s=signed(raw,tag,self.stage_key,STAGE)
        need(set(s)=={'scope','boot','policySha','rootPathSha','rootDevice','rootInode','issuedTick','expiresTick','nativeInstallationProofSha'} and s['scope']==self.pop.j.scope and s['boot']==f['boot'] and s['policySha']==self.pop.a['policySha'] and ticks(s['issuedTick'])<=f['flushTick']<=now<=ticks(s['expiresTick'])<=s['issuedTick']+1200 and all(type(s[k]) is str and s[k].isdigit() for k in ('rootDevice','rootInode')),'wrong independently current corrected live stage')
        need(hashid(s['rootPathSha'])!=hashid(s['nativeInstallationProofSha']),'wrong actual root/stage proof alias')
        return s
    def export(self,live,output,flush,flush_tag,stage,stage_tag,now):
        f=self._flush(flush,flush_tag,now);s=self._stage(stage,stage_tag,f,now)
        need(type(live) is type(Path()) and live.is_absolute() and live.resolve(strict=True)==live and type(output) is type(Path()) and output.is_absolute() and not output.exists() and output.parent.resolve(strict=True)==output.parent and live not in output.parents,'separate private actual world export')
        st=live.stat();need(st.st_uid==os.geteuid() and stat.S_ISDIR(st.st_mode) and digest(str(live).encode())==s['rootPathSha'] and str(st.st_dev)==s['rootDevice'] and str(st.st_ino)==s['rootInode'],'wrong actual live root identity')
        regions,dirs=entity_roster(live);output.mkdir(mode=0o700);pins={};hashes={}
        for d in sorted(dirs): (output/d).mkdir(parents=True,exist_ok=True)
        for n in sorted(regions|{'level.dat'}):hashes[n],pins[n]=_copy_stable(live/n,output/n,MAX_REGION if n in regions else MAX_NBT)
        need(entity_roster(live)==(regions,dirs) and all(_finger((live/n).stat())==p for n,p in pins.items()) and (live.stat().st_dev,live.stat().st_ino)==(st.st_dev,st.st_ino) and not any(p.name.startswith('level') and p.name.endswith('.dat') and p.name!='level.dat' for p in live.iterdir()),'actual live save still changing')
        for base in (live,output):
            paths={base}
            for n in set(pins)|dirs:
                p=base/n
                if n not in dirs:p=p.parent
                while p!=base:paths.add(p);p=p.parent
            for p in sorted(paths,key=lambda d:len(d.parts),reverse=True):_fsync_dir(p)
        _fsync_dir(output.parent)
        m=dict(scope=self.pop.j.scope,boot=f['boot'],flushSha=digest(flush),stageSha=digest(stage+stage_tag.encode()),levelSha256=hashes['level.dat'],entityRegions={n:hashes[n] for n in regions},entityDirectories=sorted(dirs),observed=now,durability='FSYNC_FILE_AND_DIRECTORY_STABLE_READBACK')
        raw=canonical([EXPORT,m]);tag=hmac.digest(self.export_key,raw,'sha256').hex();return Snapshot(output,flush,flush_tag,stage,stage_tag,raw,tag)
    def issue(self,x,now):
        need(type(x) is Snapshot,'actual independently exported native world snapshot')
        f=self._flush(x.flush,x.flush_tag,now);s=self._stage(x.stage,x.stage_tag,f,now)
        need(type(x.manifest) is bytes and 0<len(x.manifest)<2_000_000 and type(x.manifest_tag) is str and hmac.compare_digest(hmac.digest(self.export_key,x.manifest,'sha256').hex(),x.manifest_tag),'wrong independently authenticated native export')
        domain,m=json.loads(x.manifest);need(domain==EXPORT and canonical([domain,m])==x.manifest and set(m)=={'scope','boot','flushSha','stageSha','levelSha256','entityRegions','entityDirectories','observed','durability'} and m['scope']==self.pop.j.scope and m['boot']==f['boot'] and m['flushSha']==digest(x.flush) and m['stageSha']==digest(x.stage+x.stage_tag.encode()) and f['flushTick']<=ticks(m['observed'])<=now<=s['expiresTick'] and m['durability']=='FSYNC_FILE_AND_DIRECTORY_STABLE_READBACK','wrong exact actual corrected export manifest')
        root=x.root;need(type(root) is type(Path()) and root.is_absolute() and root.resolve(strict=True)==root,'wrong private exported root')
        before=root.stat();need(stat.S_ISDIR(before.st_mode) and stat.S_IMODE(before.st_mode)==0o700 and before.st_uid==os.geteuid(),'private immutable actual export')
        files,dirs=entity_roster(root);regions=m['entityRegions'];need(type(regions) is dict and set(regions)==files and m['entityDirectories']==sorted(dirs),'incomplete entity roster in actual export')
        level=read(root,'level.dat',MAX_NBT);need(digest(level)==hashid(m['levelSha256']),'wrong actual level save bytes');data=field(decode(level),'Data',10)
        need(field(data,'DataVersion',3)==3955 and field(data,'Time',4)==f['flushTick'],'actual native saved world clock mismatch')
        aliases={bytes.fromhex(f[k]) for k in ('entity','pokemon')};scan=[]
        for n in sorted(files):
            raw=read(root,n,MAX_REGION);need(digest(raw)==hashid(regions[n]),'wrong actual region bytes')
            chunks,count=region_scan(raw,n,aliases);scan.append([n,chunks,count,regions[n]])
        need(entity_roster(root)==(files,dirs) and _finger(before)==_finger(root.stat()),'native export changed during actual full scan')
        # No live entity or Pokémon UUID alias across any exact current saved dimension.
        entity_scan=digest(canonical([EXPORT,m['entityDirectories'],scan,sorted(hexid(f[k]) for k in ('entity','pokemon'))]))
        v={k:f[k] for k in ('scope','slot','generation','entity','pokemon','terminalSha','flushTick')};v.update(observed=m['observed'],worldSnapshotSha=digest(x.manifest+x.manifest_tag.encode()),entityScanSha=entity_scan,nativeFlushSha=digest(x.flush+x.flush_tag.encode()))
        raw=canonical([ABSENCE,v]);return raw,hmac.digest(self.absence_key,raw,'sha256').hex()
