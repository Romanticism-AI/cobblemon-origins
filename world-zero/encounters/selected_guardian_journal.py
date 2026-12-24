"""Separate corrected-install selected Guardian native terminal journal.

Never imports old stage33 clears, grants progression, eggs or rewards, or
pretends the 33-pack historical deployment is the corrected installation.
A future corrected-scope scheduler must independently consume these proofs.
"""
from pathlib import Path
from contextlib import contextmanager
import json,hmac,sqlite3,stat
from stage33_return_routes import ROUTES,CATALOG_SHA,GEOMETRY_PROOF_SHA,valid_marks
from stage33_egg_contacts import CONTACTS,CONTACTS_SHA,CONTACT_GEOMETRY_SHA
from native_stage33_scheduler import canonical,digest,need,hexid,hashid,ticks,signed,profile,POLICY,GEOMETRY
PACKSET='ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390'
PAIR='ee966285b6d20f836d5dcadddf54b662158964a1f21cd4f612517b313c651af1'
SOLO='cdb955c8a9795a2ffd6d2b4ad89c040b34deb0c2667c0a81c058992cd80e4b09'
GEOS={'pair':'cd2d52ad92b1693426a4cf3f20204461dd5ab0f7e0d75ae4cde488f96b7ab12d','reed-pair':'bf9b66ed3b5122c2945f2461b8383ab8bec8a286db79e36c9864eaaafcbb868b','solo':'db3a992fc9eb2036a45e9414816ff66fde8cfda6f21e1c55b97b0bd18e0544c3','reed-solo':'de02eab6d7ef39d49552aac3a0bfcef01fe82feaffbb6a40be8721f6580f1016'}
SITES={x:(r,l) for r,rows in (('articuno',('moraine','iceglass','whiteout')),('zapdos',('reedglass','fulgar','thunderhead')),('moltres',('cinderline','blackglass','ashencrown'))) for x,l in zip(rows,(3,6,10))}
DEPLOYMENT='ORIGINS-STAGE33-SELECTED-GUARDIAN-DEPLOYMENT-V1'
ADMISSION='ORIGINS-STAGE33-SELECTED-GUARDIAN-ADMISSION-V1'
PERMIT='ORIGINS-STAGE33-SELECTED-GUARDIAN-PERMIT-V1'
TERMINAL='ORIGINS-STAGE33-SELECTED-GUARDIAN-TERMINAL-V1'
EGG='ORIGINS-STAGE33-SELECTED-GUARDIAN-EGG-V1'
RETURN='ORIGINS-STAGE33-SELECTED-GUARDIAN-RETURN-V1'
RETIRE='ORIGINS-STAGE33-SELECTED-GUARDIAN-RETIRE-V1'
ABANDON='ORIGINS-STAGE33-SELECTED-GUARDIAN-UNRETURNED-ABANDON-V1'
PARTS={'prepared':'ORIGINS-STAGE33-SELECTED-GUARDIAN-PREPARED-V1','bound':'ORIGINS-STAGE33-SELECTED-GUARDIAN-BOUND-V1'}
SCHEMA="""
CREATE TABLE IF NOT EXISTS selected_scope(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL,pin TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS selected_run(run TEXT PRIMARY KEY,nonce TEXT UNIQUE NOT NULL,permit BLOB NOT NULL,permit_mac TEXT NOT NULL,admission BLOB NOT NULL,admission_mac TEXT NOT NULL,state TEXT NOT NULL,prepared BLOB,prepared_mac TEXT,bound BLOB,bound_mac TEXT,insert_tick INTEGER,dispatch_tick INTEGER,terminal BLOB,terminal_mac TEXT,terminal_sha TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS selected_specimen(id TEXT PRIMARY KEY,run TEXT NOT NULL,kind TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS selected_battle(id TEXT PRIMARY KEY,run TEXT NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS selected_active_seat(actor TEXT PRIMARY KEY,session TEXT UNIQUE NOT NULL,lead TEXT UNIQUE NOT NULL,run TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS selected_egg(run TEXT PRIMARY KEY,raw BLOB NOT NULL,mac TEXT NOT NULL,sha TEXT UNIQUE NOT NULL);
CREATE TABLE IF NOT EXISTS selected_return(run TEXT NOT NULL,role INTEGER NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL,sha TEXT UNIQUE NOT NULL,PRIMARY KEY(run,role));
CREATE TABLE IF NOT EXISTS selected_milestone(actor TEXT NOT NULL,site TEXT NOT NULL,run TEXT NOT NULL,completed INTEGER NOT NULL,PRIMARY KEY(actor,site));
CREATE TABLE IF NOT EXISTS selected_native_survey(run TEXT PRIMARY KEY,nonce TEXT UNIQUE NOT NULL,native_nonce INTEGER UNIQUE NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL,sha TEXT UNIQUE NOT NULL);
CREATE TABLE IF NOT EXISTS selected_abandoned_unreturned(run TEXT PRIMARY KEY,raw BLOB NOT NULL,mac TEXT NOT NULL,sha TEXT UNIQUE NOT NULL);
CREATE TABLE IF NOT EXISTS selected_retire(run TEXT PRIMARY KEY,raw BLOB NOT NULL,mac TEXT NOT NULL,sha TEXT UNIQUE NOT NULL);
"""
def scope(v):
    need(type(v) is dict and set(v)=={'deployment','world','archive','stage','packset','policy','geometryBasis','pairSelection','soloSelection'},'exact selected deployment scope')
    need(hexid(v['deployment'])!=hexid(v['world']) and v['packset']==PACKSET and v['policy']==POLICY and v['geometryBasis']==GEOMETRY and v['pairSelection']==PAIR and v['soloSelection']==SOLO,'historical or foreign deployment')
    need(hashid(v['archive'])!='0'*64 and hashid(v['stage'])!='0'*64,'nonzero exact selected world/stage pin');return v
def _signed_large(raw,tag,key,domain):
    need(type(raw) is bytes and 0<len(raw)<=262144 and isinstance(tag,str) and hmac.compare_digest(hmac.digest(key,raw,'sha256').hex(),tag),'wrong exact selected terminal signature')
    d=json.loads(raw);need(type(d) is list and len(d)==2 and d[0]==domain and type(d[1]) is dict and canonical(d)==raw,'noncanonical selected terminal')
    return d[1]
class SelectedJournal:
    def __init__(self,path,approval,mac,deploy_key,keys,now,*,explicit=False):
        need(explicit is True and set(keys) in ({'permit','admission','spawn','terminal'},{'permit','admission','spawn','terminal','completion'},{'permit','admission','spawn','terminal','completion','survey'}) and len(set([deploy_key,*keys.values()]))==1+len(keys) and all(type(x) is bytes and len(x)==32 and any(x) for x in [deploy_key,*keys.values()]),'independent explicit keys')
        a=signed(approval,mac,deploy_key,DEPLOYMENT);self.scope=scope(a['scope'])
        if 'survey' in keys:need(self.scope['archive']=='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba' and self.scope['stage']=='cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65','exact corrected Woodland survey scope')
        need(set(a)=={'scope','keys','issued','expires','review','installationProofSha','rawWitnessRetentionSha','puzzleInstallationSha','nativeHostProofSha'} and a['review']=='explicit-selected-corrected-native-guardian-terminal-no-reward' and a['keys']=={k:digest(v) for k,v in keys.items()} and len({hashid(a[x]) for x in ('installationProofSha','rawWitnessRetentionSha','puzzleInstallationSha','nativeHostProofSha')})==4 and ticks(a['issued'])<=ticks(now)<ticks(a['expires']) and a['expires']-a['issued']<=1440000,'exact independently reviewed selected deployment')
        self.a,self.approval,self.mac,self.keys,self.deploy_key=a,approval,mac,dict(keys),deploy_key
        path=Path(path).absolute();need(path.parent==path.parent.resolve(strict=True) and stat.S_IMODE(path.parent.stat().st_mode)==0o700 and (not path.exists() or path.is_file() and path==path.resolve(strict=True)),'private separate selected journal')
        self.db=sqlite3.connect(path,isolation_level=None);self.db.execute('PRAGMA synchronous=EXTRA')
        tables={r[0] for r in self.db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        need(not tables or {'selected_scope','selected_run','selected_specimen','selected_battle'}<=tables,'historical DB cannot be adopted')
        self.db.executescript(SCHEMA)
        with self.txn():
            self.db.execute('INSERT OR IGNORE INTO selected_scope VALUES(1,?,?,?)',(approval,mac,digest(deploy_key)))
            need(self.db.execute('SELECT raw,mac,pin FROM selected_scope').fetchone()==(approval,mac,digest(deploy_key)),'changed selected deployment')
    def close(self):self.db.close()
    @contextmanager
    def txn(self):
        self.db.execute('BEGIN IMMEDIATE')
        try:yield;self.db.execute('COMMIT')
        except BaseException:
            if self.db.in_transaction:self.db.execute('ROLLBACK')
            raise
    def _gate(self,now):
        need(self.a['issued']<=ticks(now)<self.a['expires'] and self.db.execute('SELECT raw,mac,pin FROM selected_scope').fetchone()==(self.approval,self.mac,digest(self.deploy_key)) and signed(self.approval,self.mac,self.deploy_key,DEPLOYMENT)==self.a,'inactive selected deployment')
    def _permit(self,raw,tag,now,*,history=False):
        p=signed(raw,tag,self.keys['permit'],PERMIT)
        need(set(p)=={'scope','run','site','mode','nonce','seats','issued','expires'} and p['scope']==self.scope and p['site'] in SITES and p['mode'] in ('solo','pair') and (p['mode']=='pair' or SITES[p['site']][1]<10),'wrong selected site/mode')
        n=2 if p['mode']=='pair' else 1;need(type(p['seats']) is list and len(p['seats'])==n and all(type(x) is list and len(x)==3 for x in p['seats']),'exact original seats')
        ids=[self.scope['deployment'],self.scope['world'],p['run'],p['nonce'],*(v for x in p['seats'] for v in x)];need(len(set(map(hexid,ids)))==len(ids),'selected aliases')
        need(self.a['issued']<=ticks(p['issued'])<=now and p['issued']<ticks(p['expires'])<=p['issued']+12000 and (history or now<p['expires']),'permit expired')
        return p
    def _survey(self,raw,tag):
        need('survey' in self.keys,'exact native survey key required')
        v=signed(raw,tag,self.keys['survey'],'ORIGINS-STAGE33-CORRECTED-GUARDIAN-SURVEY-V1')
        need(set(v)=={'scope','run','nonce','site','mode','nativeNonce','roster','started','observed','expires','anchors','transitions','nativeAuthProofSha','currentPuzzleProofSha'} and v['scope']==self.scope and v['site'] in SITES and v['mode'] in ('solo','pair') and (v['mode']=='pair' or SITES[v['site']][1]<10) and type(v['nativeNonce']) is int and 0<v['nativeNonce']<=2147483647 and v['anchors']=='f244f6a02348a0cb5153e71b0964b0841aa50afd4d1fe6fc01d160f18349579e','wrong exact selected native survey')
        n=2 if v['mode']=='pair' else 1;realm,floor=SITES[v['site']];roster=v['roster']
        need(type(roster) is list and len(roster)==n and all(r['realm']==realm and r['level']>=floor for r in map(profile,roster)),'wrong exact surveyed roots')
        ids=[self.scope['world'],self.scope['deployment'],v['run'],v['nonce'],*(r[k] for r in roster for k in ('actor','session','lead'))];need(len(set(map(hexid,ids)))==len(ids),'native survey identity alias')
        ts=v['transitions'];need(type(ts) is list and len(ts)==4 and all(type(x) is list and len(x)==3 for x in ts) and [x[0] for x in ts]==['start','prepare','test','combine'] and [x[2] for x in ts]==([1,1,2,1] if n==2 else [1,1,1,1]) and all(type(x[2]) is int for x in ts),'wrong native puzzle transition order/roles')
        marks=[ticks(x[1]) for x in ts];need(ticks(v['started'])<marks[0]<marks[1]<marks[2]<marks[3]==ticks(v['observed'])<ticks(v['expires'])<=v['started']+12000,'wrong continuous native survey tick order')
        want=digest(canonical(['ORIGINS-STAGE33-NATIVE-ORDERED-PUZZLE-V1',self.scope,v['run'],v['nativeNonce'],v['anchors'],ts]));need(v['currentPuzzleProofSha']==want and len({want,hashid(v['nativeAuthProofSha']),digest(raw)})==3,'wrong independent selected survey provenance');return v
    def register_survey(self,raw,tag,now):
        with self.txn():
            self._gate(now);v=self._survey(raw,tag)
            row=self.db.execute('SELECT nonce,native_nonce,raw,mac,sha FROM selected_native_survey WHERE run=?',(v['run'],)).fetchone();want=(v['nonce'],v['nativeNonce'],raw,tag,digest(raw))
            if row is not None:need(row==want,'changed selected native survey replay');return digest(raw)
            need(v['observed']<=now<=v['observed']+40 and now<v['expires'],'stale native survey')
            self.db.execute('INSERT INTO selected_native_survey VALUES(?,?,?,?,?,?)',(v['run'],*want));return digest(raw)
    def _retained_survey(self,p,d):
        row=self.db.execute('SELECT nonce,native_nonce,raw,mac,sha FROM selected_native_survey WHERE run=?',(p['run'],)).fetchone();need(row is not None,'missing exact retained native survey')
        v=self._survey(row[2],row[3]);need(row==(v['nonce'],v['nativeNonce'],row[2],row[3],digest(row[2])) and d['surveyProofSha']==row[4] and all(v[k]==p[k]==d[k] for k in ('scope','run','nonce','site','mode')) and d['roster']==v['roster'] and d['nativeAuthProofSha']==v['nativeAuthProofSha'] and d['currentPuzzleProofSha']==v['currentPuzzleProofSha'] and v['observed']<=d['observed']<=v['observed']+40 and p['expires']<=v['expires'],'changed exact survey/admission lineage')
    def _admission(self,p,raw,tag):
        d=signed(raw,tag,self.keys['admission'],ADMISSION)
        need(set(d)=={'scope','run','site','mode','nonce','roster','observed','surveyProofSha','nativeAuthProofSha','currentPuzzleProofSha'} and all(d[x]==p[x] for x in ('scope','run','site','mode','nonce')),'wrong selected admission')
        realm,floor=SITES[p['site']];r=d['roster'];need(type(r) is list and len(r)==len(p['seats']) and [[x['actor'],x['session'],x['lead']] for x in map(profile,r)]==p['seats'] and all(x['realm']==realm and x['level']>=floor for x in r),'wrong original linked roots')
        need(p['issued']<=ticks(d['observed'])<p['expires'] and len({hashid(d[x]) for x in ('surveyProofSha','nativeAuthProofSha','currentPuzzleProofSha')})==3,'missing native admission/survey provenance')
        if 'survey' in self.keys:self._retained_survey(p,d)
        return d
    def _shared_physical(self,physical):
        from corrected_physical_mode_fence import CorrectedPhysicalModeFence
        need((physical is None and 'survey' not in self.keys) or (type(physical) is CorrectedPhysicalModeFence and physical.j is self),'strict corrected guardian requires same shared physical ledger')
        return physical
    def admit(self,permit,tag,admission,admission_tag,now,*,physical=None):
        with self.txn():
            self._gate(now);p=self._permit(permit,tag,now);d=self._admission(p,admission,admission_tag);need(d['observed']<=now<=d['observed']+40,'stale admission')
            realm,floor=SITES[p['site']]
            for actor,_,_ in p['seats']:
                milestones=self._milestones(actor,realm,now)
                need(len(milestones)>=({3:0,6:1,10:2}[floor]),'missing exact earlier selected regional completion')
            # Physical rooms are uninstanced. Every active original seat must
            # be retained exactly; an unrelated group cannot overlap the
            # same signed site (solo and pair share its physical dungeon).
            # Expiry or native interruption alone does not free the room.
            active=self.db.execute("SELECT run FROM selected_run WHERE state NOT IN ('complete','retired','abandoned-unreturned') ORDER BY run LIMIT 4097").fetchall()
            need(len(active)<=4096,'active guardian room history bound')
            expected=set()
            for (run,) in active:
                previous,prior=self._row(run,now)
                need(prior[4] in ('admitted','prepared','inserting','bound','started','terminal'),'unknown active guardian room state')
                expected.update((*seat,run) for seat in previous['seats'])
                need(previous['site']!=p['site'],'physical guardian site already occupied')
            need(expected==set(self.db.execute('SELECT actor,session,lead,run FROM selected_active_seat')),'damaged active guardian room seats')
            ids={x for a in p['seats'] for x in a}|{p['run'],p['nonce']}
            if self._shared_physical(physical) is not None:
                refs=tuple(x for a in p['seats'] for x in a);need(not physical._reference(p['run']) and not physical._reference(p['nonce']),'guardian operation aliases prior native participant or operation');physical.reference_locked((*refs,p['run'],p['nonce']));need(ids.isdisjoint(physical.active_refs_locked()),'physical-mode original seat or operation already active')
            need(not any(self.db.execute('SELECT 1 FROM selected_specimen WHERE id=?',(x,)).fetchone() or self.db.execute('SELECT 1 FROM selected_battle WHERE id=?',(x,)).fetchone() or self.db.execute('SELECT 1 FROM selected_run WHERE run=? OR nonce=?',(x,x)).fetchone() for x in ids),'original identity aliases prior native specimen, battle or operation')
            for a in self.db.execute('SELECT actor,session,lead FROM selected_active_seat'):need(ids.isdisjoint(a),'original seat already active')
            for a in p['seats']:self.db.execute('INSERT INTO selected_active_seat VALUES(?,?,?,?)',(*a,p['run']))
            self.db.execute('INSERT INTO selected_run(run,nonce,permit,permit_mac,admission,admission_mac,state) VALUES(?,?,?,?,?,?,\'admitted\')',(p['run'],p['nonce'],permit,tag,admission,admission_tag))
    def _row(self,run,now):
        row=self.db.execute('SELECT permit,permit_mac,admission,admission_mac,state,prepared,prepared_mac,bound,bound_mac,insert_tick,dispatch_tick,terminal,terminal_mac,terminal_sha FROM selected_run WHERE run=?',(hexid(run),)).fetchone();need(row,'unknown selected run')
        p=self._permit(row[0],row[1],now,history=True);need(p['run']==run,'changed selected permit');self._admission(p,row[2],row[3]);return p,row
    def _part(self,p,raw,tag,phase,now):
        v=signed(raw,tag,self.keys['spawn'],PARTS[phase])
        need(set(v)=={'scope','run','site','mode','nonce','permitSha','selection','geometry','specimens','prepared','observed'} and all(v[x]==p[x] for x in ('scope','run','site','mode','nonce')),'wrong selected spawn scope')
        need(v['selection']==(PAIR if p['mode']=='pair' else SOLO) and v['geometry']==GEOS[('reed-' if p['site']=='reedglass' else '')+p['mode']],'wrong selected profile/witness pin')
        need(type(v['specimens']) is list and len(v['specimens'])==len(p['seats']) and all(type(x) is list and len(x)==2 for x in v['specimens']),'wrong selected specimen count')
        ids=[self.scope['world'],self.scope['deployment'],p['run'],p['nonce'],*(v for x in p['seats'] for v in x),*(v for x in v['specimens'] for v in x)];need(len(set(map(hexid,ids)))==len(ids),'specimen/party alias')
        need(p['issued']<=ticks(v['prepared'])<=ticks(v['observed'])<=now and v['observed']<p['expires'] and (phase!='prepared' or v['prepared']==v['observed']),'wrong native prepared time')
        hashid(v['permitSha']);return v
    def prepared(self,raw,tag,now,*,physical=None):
        with self.txn():
            self._gate(now);v=signed(raw,tag,self.keys['spawn'],PARTS['prepared']);p,row=self._row(v['run'],now);v=self._part(p,raw,tag,'prepared',now)
            need(row[4]=='admitted' and v['permitSha']==digest(row[0]) and now-v['observed']<=40,'wrong selected prepared lifecycle')
            specimen_ids={x for a in v['specimens'] for x in a}
            if self._shared_physical(physical) is not None:need(all(physical.identity_locked(x) is None and not physical._reference(x) and not self.db.execute('SELECT 1 FROM selected_battle WHERE id=?',(x,)).fetchone() for x in specimen_ids),'guardian specimen aliases shared target, reference or battle')
            for a in self.db.execute('SELECT actor,session,lead FROM selected_active_seat'):need(specimen_ids.isdisjoint(a),'selected specimen aliases active original seat')
            for i,(entity,mon) in enumerate(v['specimens']):
                for k,x in ((f'entity{i}',entity),(f'pokemon{i}',mon)):self.db.execute('INSERT INTO selected_specimen VALUES(?,?,?)',(x,p['run'],k))
            self.db.execute('UPDATE selected_run SET state=\'prepared\',prepared=?,prepared_mac=? WHERE run=?',(raw,tag,p['run']))
    @staticmethod
    def _same(a,b):return all(a[k]==b[k] for k in a if k!='observed')
    def start_insertion(self,run,now):
        with self.txn():
            self._gate(now);need('survey' not in self.keys,'actual corrected source requires independently scheduled future due tick');p,row=self._row(run,now);need(row[4]=='prepared' and now<p['expires'],'not exact prepared or already attempted');v=self._part(p,row[5],row[6],'prepared',now)
            need(v['permitSha']==digest(row[0]) and self._burns(run,v),'changed prepared burn')
            self.db.execute('UPDATE selected_run SET state=\'inserting\',insert_tick=? WHERE run=?',(now,run));return True
    def schedule_insertion(self,run,prepared_sha,now,due):
        with self.txn():
            self._gate(now);need('survey' in self.keys and ticks(now)+2<=ticks(due)<=now+20,'strict future insertion schedule only');p,row=self._row(run,now);need(due<p['expires'] and row[5] is not None and digest(row[5])==prepared_sha,'wrong exact prepared insertion');v=self._part(p,row[5],row[6],'prepared',now);need(v['permitSha']==digest(row[0]) and self._burns(run,v),'changed prepared burn')
            if row[4]=='inserting':need(row[9]==due,'changed one-use insertion due tick');return due
            need(row[4]=='prepared','already attempted native insertion');self.db.execute("UPDATE selected_run SET state='inserting',insert_tick=? WHERE run=?",(due,run));return due
    def _burns(self,run,v):
        want={(x,f'{k}{i}') for i,a in enumerate(v['specimens']) for k,x in zip(('entity','pokemon'),a)}
        return set(self.db.execute('SELECT id,kind FROM selected_specimen WHERE run=?',(run,)))==want
    def bound(self,raw,tag,now):
        with self.txn():
            self._gate(now);v=signed(raw,tag,self.keys['spawn'],PARTS['bound']);p,row=self._row(v['run'],now)
            a=self._part(p,row[5],row[6],'prepared',now);b=self._part(p,raw,tag,'bound',now)
            need(row[4]=='inserting' and self._same(a,b) and b['permitSha']==digest(row[0]) and b['observed']==row[9] and self._burns(p['run'],b),'unstarted or changed selected insertion')
            self.db.execute('UPDATE selected_run SET state=\'bound\',bound=?,bound_mac=? WHERE run=?',(raw,tag,p['run']))
    def durable_prepared(self,raw,tag,now):
        with self.txn():
            self._gate(now);v=signed(raw,tag,self.keys['spawn'],PARTS['prepared']);p,row=self._row(v['run'],now);v=self._part(p,raw,tag,'prepared',now)
            return row[4] in ('prepared','inserting','bound','started','terminal') and row[5:7]==(raw,tag) and v['permitSha']==digest(row[0]) and self._burns(p['run'],v)
    def durable_bound(self,raw,tag,now):
        with self.txn():
            self._gate(now);v=signed(raw,tag,self.keys['spawn'],PARTS['bound']);p,row=self._row(v['run'],now);v=self._part(p,raw,tag,'bound',now);a=self._part(p,row[5],row[6],'prepared',now)
            return row[4] in ('bound','started','terminal') and row[7:9]==(raw,tag) and self._same(a,v) and v['permitSha']==digest(row[0]) and v['observed']==row[9] and self._burns(p['run'],v)
    def start_battle(self,run,now):
        with self.txn():
            self._gate(now);need('survey' not in self.keys,'actual corrected source requires independently scheduled future due tick');p,row=self._row(run,now);need(row[4]=='bound' and now<p['expires'],'already started or unbound')
            a=self._part(p,row[5],row[6],'prepared',now);b=self._part(p,row[7],row[8],'bound',now)
            need(self._same(a,b) and a['permitSha']==digest(row[0]) and b['observed']==row[9] and self._burns(run,b) and b['observed']<now,'damaged selected bound or native first entity tick not elapsed')
            self.db.execute('UPDATE selected_run SET state=\'started\',dispatch_tick=? WHERE run=?',(now,run));return True
    def schedule_battle(self,run,bound_sha,now,due):
        with self.txn():
            self._gate(now);need('survey' in self.keys and ticks(now)+2<=ticks(due)<=now+20,'strict future battle schedule only');p,row=self._row(run,now);need(due<p['expires'] and row[7] is not None and digest(row[7])==bound_sha,'wrong exact bound battle schedule');a=self._part(p,row[5],row[6],'prepared',now);b=self._part(p,row[7],row[8],'bound',now);need(self._same(a,b) and a['permitSha']==digest(row[0]) and b['observed']==row[9] and self._burns(run,b) and b['observed']<due,'damaged selected bound or native first tick')
            if row[4]=='started':need(row[10]==due,'changed one-use battle due tick');return due
            need(row[4]=='bound','already attempted native battle');self.db.execute("UPDATE selected_run SET state='started',dispatch_tick=? WHERE run=?",(due,run));return due
    @staticmethod
    def contribution(v):
        changes=v['changes'];need(type(changes) is list and 0<len(changes)<=2048,'bounded positive native contributions')
        solo=v['mode']=='solo';attack=[False,False];heal=[False,False];last=-1
        for x in changes:
            need(type(x) is list and len(x)==7,'wrong native direct change shape')
            kind,actor,target,move,turn,before,after=x;need(actor in (['first'] if solo else ['first','second']) and isinstance(move,str) and 1<=len(move)<=40 and all(c.isascii() and (c.isalnum() or c=='_') and c==c.lower() for c in move) and type(turn) is int and 1<=turn>=last and type(before) is int and type(after) is int and 0<=after<=65535 and 0<=before<=65535,'invalid native direct change')
            last=turn;i=0 if actor=='first' else 1
            if kind=='attack':need(target in (['guardian'] if solo else ['guardian','support']) and before>after,'nonpositive direct attack');attack[i]=True
            elif kind=='heal' and not solo:need(target==('second' if i==0 else 'first') and after>before>0,'wrong teammate heal');heal[i]=True
            else:raise ValueError('wrong contribution type')
        modes=[('both' if a and h else 'attack' if a else 'heal' if h else 'none') for a,h in zip(attack,heal)][:1 if solo else 2]
        need(any(attack) and 'none' not in modes and v['modes']==modes,'missing original seat contribution')
    def _terminal(self,p,row,raw,tag,now):
        v=_signed_large(raw,tag,self.keys['terminal'],TERMINAL);b=self._part(p,row[7],row[8],'bound',now);a=self._part(p,row[5],row[6],'prepared',now)
        need(set(v)=={'scope','run','site','mode','nonce','permitSha','selection','geometry','battle','seats','specimens','spawned','started','ended','observed','faints','modes','changes'} and all(v[k]==p[k] for k in ('scope','run','site','mode','nonce','seats')) and all(v[k]==b[k] for k in ('permitSha','selection','geometry','specimens')) and v['permitSha']==digest(row[0]) and self._same(a,b) and self._burns(p['run'],b),'wrong signed selected terminal lineage')
        ids={self.scope['world'],self.scope['deployment'],p['run'],p['nonce'],*(x for a in p['seats'] for x in a),*(x for a in b['specimens'] for x in a)}
        need(hexid(v['battle']) not in ids and v['spawned']==b['observed']==row[9] and v['started']==row[10] and p['issued']<=ticks(v['spawned'])<ticks(v['started'])<=ticks(v['ended'])<=ticks(v['observed'])<=now and v['observed']-v['ended']<=40 and v['observed']<p['expires'],'wrong terminal saved tick sequence')
        need(type(v['faints']) is list and len(v['faints'])==len(p['seats']) and all(type(x) is int and x>=0 for x in v['faints']),'missing actual opposing faint markers')
        self.contribution(v);return v
    def terminal(self,raw,tag,now,*,physical=None):
        with self.txn():
            self._gate(now);v=_signed_large(raw,tag,self.keys['terminal'],TERMINAL);p,row=self._row(v['run'],now)
            v=self._terminal(p,row,raw,tag,now)
            if row[4] in ('terminal','complete','abandoned-unreturned'):
                need(row[11:]==(raw,tag,digest(raw)) and self.db.execute('SELECT run FROM selected_battle WHERE id=?',(v['battle'],)).fetchone()==(p['run'],),'changed selected terminal replay');return 'replay'
            need(row[4]=='started' and now-v['observed']<=1200,'no exact started selected battle')
            if self._shared_physical(physical) is not None:need(physical.identity_locked(v['battle']) is None and not physical._reference(v['battle']) and not self.db.execute('SELECT 1 FROM selected_specimen WHERE id=?',(v['battle'],)).fetchone(),'guardian battle aliases shared native target or participant')
            self.db.execute('INSERT INTO selected_battle VALUES(?,?)',(v['battle'],p['run']))
            self.db.execute('UPDATE selected_run SET state=\'terminal\',terminal=?,terminal_mac=?,terminal_sha=? WHERE run=?',(raw,tag,digest(raw),p['run']));return 'terminal'
    def _completion_base(self,v,p,row,now):
        need(all(v[k]==p[k] for k in ('scope','run','site','seats')) and row[4] in ('terminal','complete') and v['terminalSha']==row[13]==digest(row[11]),'wrong selected terminal qualification')
        terminal=self._terminal(p,row,row[11],row[12],now)
        need(v['terminalTick']==terminal['observed'] and self.db.execute('SELECT run FROM selected_battle WHERE id=?',(terminal['battle'],)).fetchone()==(p['run'],),'damaged selected terminal')
        return terminal
    def _egg(self,p,row,raw,tag,now):
        v=signed(raw,tag,self.keys['completion'],EGG);terminal=self._completion_base(v,p,row,now)
        need(set(v)=={'scope','run','site','seats','terminalSha','terminalTick','catalog','geometry','contacts','observed'} and p['site'] in CONTACTS and p['mode']=='pair' and v['catalog']==CONTACTS_SHA and v['geometry']==CONTACT_GEOMETRY_SHA,'wrong selected capstone contact scope')
        target,_,pads=CONTACTS[p['site']];contacts=v['contacts']
        need(type(contacts) is list and len(contacts)==2,'missing original contacts')
        marks=[]
        for i,c in enumerate(contacts):
            need(type(c) is list and len(c)==5 and c[0]==i+1 and c[2]==list(pads[i]) and c[3]==list(target) and c[4] in ('UP','DOWN','NORTH','SOUTH','WEST','EAST') and terminal['observed']<=ticks(c[1])<terminal['observed']+1200,'wrong personal capstone contact')
            marks.append(c[1])
        need(max(marks)==ticks(v['observed'])<=now and abs(marks[0]-marks[1])<=100,'invalid dual contact timing')
        return v
    def egg(self,raw,tag,now):
        with self.txn():
            self._gate(now);need('completion' in self.keys,'selected completion authority OFF')
            v=signed(raw,tag,self.keys['completion'],EGG);p,row=self._row(v['run'],now);v=self._egg(p,row,raw,tag,now)
            previous=self.db.execute('SELECT raw,mac,sha FROM selected_egg WHERE run=?',(p['run'],)).fetchone()
            if previous:need(previous==(raw,tag,digest(raw)),'changed capstone contact replay');return 'replay'
            need(row[4]=='terminal' and now-v['observed']<=1200,'capstone contact not current')
            self.db.execute('INSERT INTO selected_egg VALUES(?,?,?,?)',(p['run'],raw,tag,digest(raw)));return 'egg'
    def _return(self,p,row,raw,tag,now):
        v=signed(raw,tag,self.keys['completion'],RETURN);terminal=self._completion_base(v,p,row,now)
        need(set(v)=={'scope','run','site','seats','terminalSha','terminalTick','role','qualificationSha','qualified','catalog','geometry','marks','samples','traceSha','observed'} and v['catalog']==CATALOG_SHA and v['geometry']==GEOMETRY_PROOF_SHA and type(v['role']) is int and 1<=v['role']<=len(p['seats']),'wrong selected original return')
        qualified=terminal['observed'];qualification=row[13]
        if ROUTES[p['site']][0]=='egg':
            e=self.db.execute('SELECT raw,mac,sha FROM selected_egg WHERE run=?',(p['run'],)).fetchone();need(e and digest(e[0])==e[2],'selected capstone contact not durable')
            egg=self._egg(p,row,e[0],e[1],now);qualified=egg['observed'];qualification=e[2]
        need(v['qualified']==qualified and v['qualificationSha']==qualification and ticks(v['observed'])<=now and valid_marks(p['site'],v['marks'],qualified,v['observed']) and type(v['samples']) is int and v['samples']==v['marks'][-1]-v['marks'][0]+1 and hashid(v['traceSha']) not in (row[13],qualification),'wrong continuous selected return trace')
        return v
    def return_seat(self,raw,tag,now):
        with self.txn():
            self._gate(now);need('completion' in self.keys,'selected completion authority OFF')
            v=signed(raw,tag,self.keys['completion'],RETURN);p,row=self._row(v['run'],now);v=self._return(p,row,raw,tag,now)
            prior=self.db.execute('SELECT raw,mac,sha FROM selected_return WHERE run=? AND role=?',(p['run'],v['role'])).fetchone()
            if prior:need(prior==(raw,tag,digest(raw)),'changed original return replay');return 'replay'
            need(row[4]=='terminal' and now-v['observed']<=1200,'not current selected terminal')
            need(set(self.db.execute('SELECT actor,session,lead FROM selected_active_seat WHERE run=?',(p['run'],)))=={tuple(a) for a in p['seats']},'lost original active seats')
            self.db.execute('INSERT INTO selected_return VALUES(?,?,?,?,?)',(p['run'],v['role'],raw,tag,digest(raw)))
            receipts=self.db.execute('SELECT role,raw,mac,sha FROM selected_return WHERE run=? ORDER BY role',(p['run'],)).fetchall()
            if len(receipts)<len(p['seats']):return 'return-witnessed'
            for i,(role,r,m,d) in enumerate(receipts):need(role==i+1 and digest(r)==d and self._return(p,row,r,m,now)['role']==role,'damaged original return set')
            self.db.execute('UPDATE selected_run SET state=\'complete\' WHERE run=?',(p['run'],))
            self.db.execute('DELETE FROM selected_active_seat WHERE run=?',(p['run'],))
            completed=max(json.loads(r)[1]['observed'] for _,r,_,_ in receipts)
            for actor,_,_ in p['seats']:
                old=self.db.execute('SELECT run,completed FROM selected_milestone WHERE actor=? AND site=?',(actor,p['site'])).fetchone()
                if old is None:self.db.execute('INSERT INTO selected_milestone VALUES(?,?,?,?)',(actor,p['site'],p['run'],completed))
                else:
                    try:self._completion(old[0],now)
                    except (ValueError,TypeError,KeyError):self.db.execute('UPDATE selected_milestone SET run=?,completed=? WHERE actor=? AND site=?',(p['run'],completed,actor,p['site']))
            return 'complete'
    def _completion(self,run,now):
        p,row=self._row(run,now);need(row[4]=='complete' and 'completion' in self.keys and not self.db.execute('SELECT 1 FROM selected_active_seat WHERE run=?',(run,)).fetchone(),'not complete selected original run')
        receipts=self.db.execute('SELECT role,raw,mac,sha FROM selected_return WHERE run=? ORDER BY role',(run,)).fetchall();need(len(receipts)==len(p['seats']),'missing selected return')
        hashes=[]
        for i,(role,r,m,d) in enumerate(receipts):need(role==i+1 and digest(r)==d and self._return(p,row,r,m,now)['role']==role,'damaged selected return');hashes.append(d)
        return dict(scope=self.scope,run=run,site=p['site'],seats=p['seats'],terminalSha=row[13],returns=hashes,completed=max(json.loads(r)[1]['observed'] for _,r,_,_ in receipts),purpose='selected-original-completion-no-reward')
    def retained_completion(self,run,now):
        with self.txn():self._gate(now);return self._completion(run,now)
    def _milestones(self,actor,realm,now):
        result=[];last=-1
        for site in sorted((x for x in SITES if SITES[x][0]==realm),key=lambda x:SITES[x][1]):
            row=self.db.execute('SELECT run,completed FROM selected_milestone WHERE actor=? AND site=?',(actor,site)).fetchone()
            if row is None:break
            try:
                proof=self._completion(row[0],now)
                need(proof['site']==site and actor in {a[0] for a in proof['seats']} and proof['completed']==row[1] and last<=row[1],'stale selected regional milestone')
            except (ValueError,TypeError,KeyError):break
            last=row[1];result.append(proof)
        return result
    def milestone(self,actor,realm,now):
        with self.txn():
            self._gate(now);hexid(actor);need(realm in ('articuno','zapdos','moltres'),'wrong selected realm')
            proofs=self._milestones(actor,realm,now)
            return dict(scope=self.scope,actor=actor,realm=realm,level=(0,3,6,10)[len(proofs)],proofs=proofs,proofSha=digest(canonical(proofs)),observed=now)
    def retire(self,raw,tag,now):
        with self.txn():
            self._gate(now);need('completion' in self.keys,'selected retirement authority OFF')
            v=signed(raw,tag,self.keys['completion'],RETIRE);p,row=self._row(v['run'],now)
            need(set(v)=={'scope','run','nonce','seats','permitSha','reason','observed','nativeAbsenceSha','safeOriginalSeatsSha'} and all(v[k]==p[k] for k in ('scope','run','nonce','seats')) and v['permitSha']==digest(row[0]) and v['reason'] in ('cancelled','loss','fled','disconnect','uncertain-cleanup') and p['issued']<=ticks(v['observed'])<=now<=v['observed']+40 and hashid(v['nativeAbsenceSha'])!=hashid(v['safeOriginalSeatsSha']),'exact native retirement proof')
            need(row[4] not in ('terminal','complete','retired','abandoned-unreturned') and set(self.db.execute('SELECT actor,session,lead FROM selected_active_seat WHERE run=?',(p['run'],)))=={tuple(a) for a in p['seats']},'successful selected clear or damaged original seats must not retire')
            self.db.execute('INSERT INTO selected_retire VALUES(?,?,?,?)',(p['run'],raw,tag,digest(raw)))
            self.db.execute('UPDATE selected_run SET state=\'retired\' WHERE run=?',(p['run'],));self.db.execute('DELETE FROM selected_active_seat WHERE run=?',(p['run'],));return 'retired'
    def _unreturned_context(self,p,row,now):
        # A terminal-only reviewer must derive this from the exact durable
        # journal, never from caller/native completion observation expiry.
        need(row[4]=='terminal' and row[11] is not None and digest(row[11])==row[13],'exact retained successful terminal required')
        terminal=self._terminal(p,row,row[11],row[12],now)
        need(self.db.execute('SELECT run FROM selected_battle WHERE id=?',(terminal['battle'],)).fetchone()==(p['run'],),'damaged retained selected terminal battle identity')
        deadline=terminal['observed']+13200
        if p['site'] in CONTACTS:
            egg=self.db.execute('SELECT raw,mac,sha FROM selected_egg WHERE run=?',(p['run'],)).fetchone()
            if egg is None:deadline=terminal['observed']+2400
            else:
                need(digest(egg[0])==egg[2],'damaged capstone contact history')
                deadline=self._egg(p,row,egg[0],egg[1],now)['observed']+13200
        returns=self.db.execute('SELECT role,raw,mac,sha FROM selected_return WHERE run=? ORDER BY role',(p['run'],)).fetchall()
        need(len(returns)<len(p['seats']) and all(digest(r)==d and self._return(p,row,r,m,now)['role']==role for role,r,m,d in returns) and set(self.db.execute('SELECT actor,session,lead FROM selected_active_seat WHERE run=?',(p['run'],)))=={tuple(a) for a in p['seats']},'complete, damaged returns or changed active seats')
        return terminal,deadline
    def abandon_unreturned(self,raw,tag,now):
        # A genuine successful native terminal stays in history but never gains
        # a milestone/reward without all original returns. Release seats only
        # after all receipt windows and independent native absence have elapsed.
        with self.txn():
            self._gate(now);need('completion' in self.keys,'selected unreturned abandonment OFF')
            v=signed(raw,tag,self.keys['completion'],ABANDON);p,row=self._row(v['run'],now)
            need(set(v)=={'scope','run','nonce','seats','permitSha','terminalSha','terminalTick','reason','deadline','observed','nativeAbsenceSha','safeOriginalSeatsSha'} and all(v[k]==p[k] for k in ('scope','run','nonce','seats')) and v['permitSha']==digest(row[0]) and v['reason']=='return-window-expired' and row[4] in ('terminal','abandoned-unreturned') and v['terminalSha']==row[13]==digest(row[11]) and len({hashid(v[k]) for k in ('nativeAbsenceSha','safeOriginalSeatsSha','terminalSha')})==3,'wrong exact unreturned native terminal/absence')
            terminal=self._terminal(p,row,row[11],row[12],now);need(v['terminalTick']==terminal['observed'],'wrong retained terminal tick')
            prior=self.db.execute('SELECT raw,mac,sha FROM selected_abandoned_unreturned WHERE run=?',(p['run'],)).fetchone()
            if row[4]=='abandoned-unreturned':
                need(prior==(raw,tag,digest(raw)) and not self.db.execute('SELECT 1 FROM selected_active_seat WHERE run=?',(p['run'],)).fetchone(),'changed unreturned retirement replay');return 'replay'
            need(prior is None,'unexpected retained abandonment')
            _,deadline=self._unreturned_context(p,row,now)
            need(v['deadline']==deadline and deadline<=ticks(v['observed'])<=now<=v['observed']+40,'all exact native return/receipt windows must elapse')
            self.db.execute('INSERT INTO selected_abandoned_unreturned VALUES(?,?,?,?)',(p['run'],raw,tag,digest(raw)));self.db.execute("UPDATE selected_run SET state='abandoned-unreturned' WHERE run=?",(p['run'],));self.db.execute('DELETE FROM selected_active_seat WHERE run=?',(p['run'],));return 'abandoned-unreturned'
    def retained_terminal(self,run,now):
        with self.txn():
            self._gate(now);p,row=self._row(run,now);need(row[4] in ('terminal','complete','abandoned-unreturned') and digest(row[11])==row[13],'no exact selected terminal')
            v=self._terminal(p,row,row[11],row[12],now);need(self.db.execute('SELECT run FROM selected_battle WHERE id=?',(v['battle'],)).fetchone()==(run,),'lost unique selected battle lineage')
            return dict(scope=self.scope,run=run,site=p['site'],nativeTerminalProofSha=row[13],permitSha=v['permitSha'],observed=v['observed'],purpose='native-terminal-only-no-return-or-reward')
