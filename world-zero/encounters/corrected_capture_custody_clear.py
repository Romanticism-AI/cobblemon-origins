"""Persistent capture Pokémon custody marker, post-retirement clear source.
Candidate only until the exact native marker writer and pending roster union
are integrated. A successful capture remains blocked until actual primary
Party/PC marker-free saved bytes are independently forced and read back."""
from pathlib import Path
from uuid import UUID
import hmac,json,os,stat
from corrected_capture_population import *
from corrected_capture_saved_artifact import CorrectedCaptureSavedArtifact,STAGE
from saved_absence import read,MAX_NBT,MAX_REGION,region_scan,_finger
from selected_ordinary_saved_absence import entity_roster
from mode_capture_saved_absence import storage_roster,members,mon_id,verify_member,field
from mode_capture_online_saved import _copy_stable,_fsync_dir
MARKER='origins_corrected_capture_custody_v1'
CLEAR_PERMIT='ORIGINS-STAGE33-CORRECTED-CAPTURE-CUSTODY-CLEAR-PERMIT-V1'
CLEAR_STORE='ORIGINS-STAGE33-CORRECTED-CAPTURE-CUSTODY-CLEAR-STORE-V1'
CLEAR_SAVED='ORIGINS-STAGE33-CORRECTED-CAPTURE-CUSTODY-CLEAR-SAVED-V1'
CLEAR_ACK='ORIGINS-STAGE33-CORRECTED-CAPTURE-CUSTODY-CLEAR-ACK-V1'
def marker_fields(p,prepared):
    s=p['scope']
    return dict(schema=MARKER,deployment=s['deployment'],world=s['world'],stage=s['stage'],archive=s['archive'],packset=s['packset'],slot=p['slot'],generation=str(p['generation']),entity=p['entity'],pokemon=p['pokemon'],actor=p['actor'],session=p['session'],reservation=p['ballReservation'],preparedSha=prepared)
def exact_marker(n,p,prepared):
    data=field(n,'PersistentData',10);m=field(data,MARKER,10);expected=marker_fields(p,prepared)
    need(set(m)==set(expected) and all(field(m,k,8)==v for k,v in expected.items()),'wrong actual persisted captured original custody marker')
    return True
def marker_absent(n):
    return 'PersistentData' not in n or MARKER not in field(n,'PersistentData',10)
class Journal:
    def __init__(self,pop,artifact,permit_key,store_key,saved_key,*,explicit=False):
        need(explicit is True and type(pop)is CorrectedCapturePopulation and type(artifact)is CorrectedCaptureSavedArtifact and artifact.pop is pop,'exact corrected capture custody worker')
        independent=[permit_key,store_key,saved_key,artifact.stage_key,artifact.export_key,*pop.keys.values(),*pop.j.keys.values(),pop.j.deploy_key,pop.physical._key]
        need(all(type(k)is bytes and len(k)==32 and any(k) for k in independent) and len(set(independent))==len(independent),'independent exact clear marker proof keys')
        self.pop,self.artifact,self.permit_key,self.store_key,self.saved_key=pop,artifact,permit_key,store_key,saved_key
        need(getattr(pop,'custody',None) is None,'actual custody authority already attached')
        pop.j.db.executescript("""CREATE TABLE IF NOT EXISTS corrected_capture_custody_clear(slot TEXT NOT NULL,generation INTEGER NOT NULL,state TEXT NOT NULL,retirement_sha TEXT NOT NULL,permit BLOB,permit_mac TEXT,saved BLOB,saved_mac TEXT,PRIMARY KEY(slot,generation));
CREATE TABLE IF NOT EXISTS corrected_capture_custody_clear_permit(nonce TEXT PRIMARY KEY,slot TEXT NOT NULL,generation INTEGER NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_capture_custody_clear_storage(slot TEXT NOT NULL,generation INTEGER NOT NULL,store TEXT NOT NULL,permit_sha TEXT NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL,PRIMARY KEY(slot,generation,permit_sha,store));""")
        pop.custody=self
    def register_locked(self,slot,gen,retirement,now):
        """Call inside capture's same retirement transaction after the actual
        artifact review proved captured original marked. No release race."""
        self.pop._gate(now);r,p=self.pop._row(slot,gen);need(r[15]=='NATIVE_CAPTURE' and r[0]=='retired' and r[22]==retirement,'actual independently durable marked capture retirement required')
        self.pop.j.db.execute("INSERT INTO corrected_capture_custody_clear VALUES(?,?,'held',?,NULL,NULL,NULL,NULL)",(slot,gen,digest(retirement)))
    def pending_locked(self,now):
        self.pop._gate(now);result=[]
        for slot,gen,state,retirement,permit,permit_mac,saved,saved_mac in self.pop.j.db.execute("SELECT * FROM corrected_capture_custody_clear ORDER BY slot,generation"):
            r,p=self.pop._row(slot,gen);need(r[0]=='retired' and r[15]=='NATIVE_CAPTURE' and retirement==digest(r[22]) and state in ('held','requested','cleared'),'foreign captured clear custody')
            if state=='cleared':
                q=auth(permit,permit_mac,self.permit_key,CLEAR_PERMIT);v=auth(saved,saved_mac,self.saved_key,CLEAR_SAVED)
                need(v['scope']==self.pop.scope and v['slot']==slot and v['generation']==gen and v['pokemon']==p['pokemon'] and v['retirementSha']==retirement and v['permitSha']==digest(permit) and q['seat']['pokemon']==p['pokemon'] and v['outcome']=='ACTUAL_MARKER_FREE_NATIVE_OWNED_DURABLE','damaged actual clear durable authority');continue
            if state=='requested':auth(permit,permit_mac,self.permit_key,CLEAR_PERMIT)
            result.append(dict(slot=slot,generation=gen,actor=p['actor'],pokemon=p['pokemon'],state='clearing',preparedSha=digest(r[2]),boundSha=digest(r[5])))
        return result
    def permit(self,slot,gen,current_session,nonce,host,now):
        current_session=hexid(current_session);nonce=hexid(nonce)
        with self.pop.j.txn():
            self.pop._gate(now);r,p=self.pop._row(slot,gen);seat=self.pop._seat(r,p);c=self.pop.j.db.execute('SELECT state,retirement_sha,permit,permit_mac,saved,saved_mac FROM corrected_capture_custody_clear WHERE slot=? AND generation=?',(slot,gen)).fetchone()
            need(c is not None and c[0] in ('held','requested') and r[0]=='retired' and r[15]=='NATIVE_CAPTURE' and c[1]==digest(r[22]) and nonce not in [seat[k] for k in ('actor','session','entity','pokemon','ballReservation')]+[current_session] and stable(host.current_native_custody_clear_actor,seat,current_session,now) is True,'actual pending exact online owned marker custody')
            old=auth(c[2],c[3],self.permit_key,CLEAR_PERMIT) if c[2] is not None else None
            if old and old['currentSession']==current_session and old['nonce']==nonce and now<=old['expires']:return c[2],c[3]
            need(old is None or old['expires']+100<now and old['nonce']!=nonce,'prior native clear save still uncertain')
            need(self.pop.j.db.execute('SELECT 1 FROM corrected_capture_custody_clear_permit WHERE nonce=?',(nonce,)).fetchone() is None,'native clear nonce already retained')
            v=dict(seat=seat,preparedSha=digest(r[2]),terminalSerial=r[13],retirementSha=c[1],currentSession=current_session,nonce=nonce,species=p['species'],level=p['level'],observed=now,expires=now+20,recoverAbsent=old is not None)
            raw,tag=wrap(CLEAR_PERMIT,v,self.permit_key)
            self.pop.j.db.execute('INSERT INTO corrected_capture_custody_clear_permit VALUES(?,?,?,?,?)',(nonce,slot,gen,raw,tag))
            self.pop.j.db.execute("UPDATE corrected_capture_custody_clear SET state='requested',permit=?,permit_mac=? WHERE slot=? AND generation=?",(raw,tag,slot,gen));return raw,tag
    def store(self,raw,tag,now):
        v=raw_auth(raw,tag,self.store_key);need(type(v)is dict and set(v)=={'schema','scope','slot','generation','actor','entity','pokemon','session','nonce','permitSha','clearTick','location','store','presence','serializedPrimarySha'} and v['schema']==CLEAR_STORE and v['scope']==self.pop.scope,'wrong actual native marker-free store proof')
        with self.pop.j.txn():
            self.pop._gate(now);r,p=self.pop._row(v['slot'],v['generation']);c=self.pop.j.db.execute('SELECT state,permit,permit_mac FROM corrected_capture_custody_clear WHERE slot=? AND generation=?',(v['slot'],v['generation'])).fetchone()
            need(c is not None and c[0]=='requested','no actual custody clear request')
            q=auth(c[1],c[2],self.permit_key,CLEAR_PERMIT)
            need(v['permitSha']==digest(c[1]) and all(v[k]==q['seat'][k] for k in ('actor','entity','pokemon')) and (v['session'],v['nonce'])==(q['currentSession'],q['nonce']) and q['observed']<=ticks(v['clearTick'])<=min(q['expires'],now) and v['location'] in ('PARTY','PC') and v['store'] in ('PARTY','PC') and v['presence']==('PRESENT_CLEARED' if v['location']==v['store'] else 'ABSENT') and hashid(v['serializedPrimarySha']),'wrong actual cleared storage callback')
            old=self.pop.j.db.execute('SELECT permit_sha,raw,mac FROM corrected_capture_custody_clear_storage WHERE slot=? AND generation=? AND permit_sha=? AND store=?',(v['slot'],v['generation'],digest(c[1]),v['store'])).fetchone()
            if old is not None:need(old==(digest(c[1]),raw,macstr(tag)),'different actual clear storage completion');return digest(raw)
            self.pop.j.db.execute('INSERT INTO corrected_capture_custody_clear_storage VALUES(?,?,?,?,?,?)',(v['slot'],v['generation'],v['store'],digest(c[1]),raw,macstr(tag)))
        return digest(raw)
    def complete(self,slot,gen,live,output,stage_raw,stage_tag,now):
        """Worker durable readback both actual Party/PC primary hashes, exact
        original now marker-free, no loaded/saved alias, before release."""
        with self.pop.j.txn():
            self.pop._gate(now);r,p=self.pop._row(slot,gen);c=self.pop.j.db.execute('SELECT state,retirement_sha,permit,permit_mac,saved,saved_mac FROM corrected_capture_custody_clear WHERE slot=? AND generation=?',(slot,gen)).fetchone()
            need(c is not None and c[0] in ('requested','cleared') and c[1]==digest(r[22]),'actual retired clear custody missing')
            if c[0]=='cleared':return auth(c[4],c[5],self.saved_key,CLEAR_SAVED)
            q=auth(c[2],c[3],self.permit_key,CLEAR_PERMIT);rows=self.pop.j.db.execute('SELECT store,permit_sha,raw,mac FROM corrected_capture_custody_clear_storage WHERE slot=? AND generation=? AND permit_sha=? ORDER BY store',(slot,gen,digest(c[2]))).fetchall()
            need({x[0] for x in rows}=={'PARTY','PC'} and all(x[1]==digest(c[2]) for x in rows),'both actual native clear storage callbacks required')
            proofs=[raw_auth(x[2],x[3],self.store_key) for x in rows];need(len({(x['clearTick'],x['location']) for x in proofs})==1,'different native clear save batch')
        s=auth(stage_raw,stage_tag,self.artifact.stage_key,STAGE);need(set(s)=={'scope','boot','policySha','rootPathSha','rootDevice','rootInode','issuedTick','expiresTick','nativeInstallationProofSha'} and s['scope']==self.pop.scope and s['policySha']==self.pop.a['policySha'] and hashid(s['nativeInstallationProofSha']) and hexid(s['boot']) and ticks(s['issuedTick'])<=now<=ticks(s['expiresTick'])<=s['issuedTick']+1200,'actual current corrected live stage')
        need(type(live)is type(Path()) and live.is_absolute() and live.resolve(strict=True)==live and type(output)is type(Path()) and output.is_absolute() and not output.exists() and output.parent.resolve(strict=True)==output.parent and live not in output.parents,'separate private actual clear export')
        st=live.stat();need(st.st_uid==os.geteuid() and str(st.st_dev)==s['rootDevice'] and str(st.st_ino)==s['rootInode'] and digest(str(live).encode())==s['rootPathSha'],'wrong actual live clear root')
        regions,dirs=entity_roster(live);storage=storage_roster(live);actor=q['seat']['actor'];need(all((actor,k) in storage for k in ('playerpartystore','pcstore')),'actual native owner storage absent')
        output.mkdir(mode=0o700);pins={};hashes={}
        for name in sorted(regions|set(storage.values())):hashes[name],pins[name]=_copy_stable(live/name,output/name,MAX_REGION if name in regions else MAX_NBT)
        aliases={bytes.fromhex(q['seat'][k]) for k in ('entity','pokemon')}
        for name in regions:region_scan(read(output,name,MAX_REGION),name,aliases)
        seen=set();locations=[]
        for (account,kind),name in storage.items():
            raw=read(output,name,MAX_NBT)
            if account==actor:
                label='PARTY' if kind=='playerpartystore' else 'PC';proof=next(x for x in proofs if x['store']==label);need(digest(raw)==proof['serializedPrimarySha'],'wrong actual native clear saved primary bytes')
            for loc,d in members(raw,kind):
                uid=mon_id(d).hex;need(uid not in seen and uid!=p['entity'],'duplicate native stored Pokémon alias');seen.add(uid)
                if uid==p['pokemon']:
                    need(account==actor and marker_absent(d),'still marked or foreign native stored original')
                    verify_member(d,dict(species=p['species'],level=p['level'],capture_actor=actor),loc);locations.append(loc)
        need(locations==[proofs[0]['location']],'actual marker-free owned original absent or misplaced')
        need(entity_roster(live)==(regions,dirs) and storage_roster(live)==storage and all(_finger((live/name).stat())==pin for name,pin in pins.items()) and (live.stat().st_dev,live.stat().st_ino)==(st.st_dev,st.st_ino),'actual live clear source still changing')
        for base in (live,output):
            paths={base}
            for name in pins:
                folder=(base/name).parent
                while folder!=base:paths.add(folder);folder=folder.parent
            for folder in sorted(paths,key=lambda d:len(d.parts),reverse=True):_fsync_dir(folder)
        _fsync_dir(output.parent)
        v=dict(scope=self.pop.scope,slot=slot,generation=gen,pokemon=p['pokemon'],retirementSha=c[1],permitSha=digest(c[2]),stageSha=digest(stage_raw+macstr(stage_tag).encode()),nativeStoreProofs=[digest(x[2]) for x in rows],savedPrimariesSha=digest(canonical({name:hashes[name] for name in storage.values()})),savedEntityRegionsSha=digest(canonical({name:hashes[name] for name in regions})),ownerPrimaries={kind:hashes[name] for (account,kind),name in storage.items() if account==actor},storageCount=len(storage),entityRegionCount=len(regions),observed=now,outcome='ACTUAL_MARKER_FREE_NATIVE_OWNED_DURABLE')
        raw,tag=wrap(CLEAR_SAVED,v,self.saved_key)
        with self.pop.j.txn():
            self.pop._gate(now);need(self.pop._row(slot,gen)==(r,p) and self.pop.j.db.execute('SELECT state,retirement_sha,permit,permit_mac,saved,saved_mac FROM corrected_capture_custody_clear WHERE slot=? AND generation=?',(slot,gen)).fetchone()==c and self.pop.j.db.execute('SELECT store,permit_sha,raw,mac FROM corrected_capture_custody_clear_storage WHERE slot=? AND generation=? ORDER BY store',(slot,gen)).fetchall()==rows,'actual retained clear proof changed')
            self.pop.j.db.execute("UPDATE corrected_capture_custody_clear SET state='cleared',saved=?,saved_mac=? WHERE slot=? AND generation=?",(raw,tag,slot,gen))
        return v

    def ack(self,slot,gen,now):
        with self.pop.j.txn():
            self.pop._gate(now);r,p=self.pop._row(slot,gen);c=self.pop.j.db.execute('SELECT state,retirement_sha,permit,permit_mac,saved,saved_mac FROM corrected_capture_custody_clear WHERE slot=? AND generation=?',(slot,gen)).fetchone()
            need(c is not None and c[0]=='cleared' and c[1]==digest(r[22]),'no actual marker-free native durable ownership')
            q=auth(c[2],c[3],self.permit_key,CLEAR_PERMIT);v=auth(c[4],c[5],self.saved_key,CLEAR_SAVED)
            need(v['permitSha']==digest(c[2]) and v['retirementSha']==c[1] and v['pokemon']==p['pokemon'] and v['outcome']=='ACTUAL_MARKER_FREE_NATIVE_OWNED_DURABLE','changed exact marked ownership clearance')
            return wrap(CLEAR_ACK,dict(scope=self.pop.scope,slot=slot,generation=gen,actor=p['actor'],pokemon=p['pokemon'],nonce=q['nonce'],permitSha=digest(c[2]),savedSha=digest(c[4]),issued=now,expires=now+20),self.saved_key)
