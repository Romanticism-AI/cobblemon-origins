"""Selected failed native guardian retirement requires actual native flush and
independent complete stopped-world snapshot, no live chunk-only absence claim."""
import os,sys,stat,json,hmac
from pathlib import Path
from native_stage33_scheduler import canonical,digest,signed,need,hashid,hexid,ticks
from selected_guardian_journal import SelectedJournal,RETIRE
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'wildlife/renewable_population'))
from saved_absence import roster,read,region_scan,MAX_NBT,MAX_REGION,decode,field,_finger
FLUSH='ORIGINS-STAGE33-SELECTED-GUARDIAN-RETIRE-FLUSH-V1'
SNAPSHOT='ORIGINS-STAGE33-SELECTED-GUARDIAN-STOPPED-EXPORT-V1'
class Retirement:
    def __init__(self,journal,flush_key,snapshot_key,*,explicit=False):
        need(explicit is True and type(journal) is SelectedJournal and 'completion' in journal.keys and all(type(k) is bytes and len(k)==32 and any(k) for k in (flush_key,snapshot_key)) and len({flush_key,snapshot_key,journal.deploy_key,*journal.keys.values()})==3+len(journal.keys),'independent exact retirement proofs')
        self.journal=journal;self.flush_key=flush_key;self.snapshot_key=snapshot_key
    def authorize(self,root,flush,flush_tag,manifest,manifest_tag,now):
        v=signed(flush,flush_tag,self.flush_key,FLUSH)
        need(set(v)=={'scope','run','nonce','permitSha','reason','seats','specimens','removed','saved','boot','safeOriginalSeatsSha'} and v['scope']==self.journal.scope and v['reason'] in ('cancelled','loss','fled','disconnect','uncertain-cleanup') and ticks(v['removed'])<=ticks(v['saved'])<=ticks(now) and hexid(v['boot']) not in (v['scope']['world'],v['scope']['deployment']) ,'wrong actual selected native flush')
        hashid(v['safeOriginalSeatsSha'])
        need(type(manifest) is bytes and 0<len(manifest)<2_000_000 and type(manifest_tag) is str and hmac.compare_digest(hmac.digest(self.snapshot_key,manifest,'sha256').hex(),manifest_tag),'wrong independent stopped export signature')
        m=json.loads(manifest);need(canonical(m)==manifest and set(m)=={'schema','scope','flushSha','levelSha256','entityRegions'} and m['schema']==SNAPSHOT and m['scope']==v['scope'] and m['flushSha']==digest(flush),'wrong exact selected export')
        need(isinstance(root,Path) and root.is_absolute() and root.resolve(strict=True)==root,'private actual immutable snapshot root')
        before=root.stat();need(stat.S_ISDIR(before.st_mode) and stat.S_IMODE(before.st_mode)==0o700 and before.st_uid==os.geteuid(),'private snapshot root')
        files=roster(root);regions=m['entityRegions'];need(type(regions) is dict and set(regions)==files,'incomplete selected saved entity roster')
        raw=read(root,'level.dat',MAX_NBT);need(digest(raw)==hashid(m['levelSha256']),'wrong saved level bytes')
        data=field(decode(raw),'Data',10);need(field(data,'DataVersion',3)==3955 and field(data,'Time',4)==v['saved'],'wrong exact saved native clock')
        aliases={bytes.fromhex(hexid(x)) for row in v['specimens'] for x in row};total=0
        for name in sorted(files):
            raw=read(root,name,MAX_REGION);need(digest(raw)==hashid(regions[name]),'wrong exact saved entity region')
            count,_=region_scan(raw,name,aliases);total+=count
        need(total>0 and roster(root)==files and _finger(before)==_finger(root.stat()),'empty or changed complete native export')
        with self.journal.txn():
            self.journal._gate(now);p,row=self.journal._row(v['run'],now)
            need(row[4] not in ('terminal','complete','retired') and all(v[x]==p[x] for x in ('scope','run','nonce','seats')) and v['permitSha']==digest(row[0]),'wrong exact failed selected run')
            need(row[5] is not None,'missing selected native prepared specimens')
            prepared=self.journal._part(p,row[5],row[6],'prepared',now);need(v['specimens']==prepared['specimens'] and self.journal._burns(v['run'],prepared),'wrong native saved specimen identities')
            value=dict(scope=self.journal.scope,run=p['run'],nonce=p['nonce'],seats=p['seats'],permitSha=v['permitSha'],reason=v['reason'],observed=now,nativeAbsenceSha=digest(canonical([digest(flush),digest(manifest),v['specimens'],v['saved']])),safeOriginalSeatsSha=v['safeOriginalSeatsSha'])
            raw=canonical([RETIRE,value]);return raw,hmac.digest(self.journal.keys['completion'],raw,'sha256').hex()
