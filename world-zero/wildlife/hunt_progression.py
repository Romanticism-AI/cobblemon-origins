"""Proposed alternative to the recognition-only level 3–10 survey lane.

Actual native player progression remains unmounted: authoritative owns
admission, source evidence and durable native profile CAS. This module stages
one absolute profile projection, never calls a game command or awards XP.
"""
from dataclasses import dataclass,asdict
from hashlib import sha256
import hmac,json,re,sqlite3
from pathlib import Path
from uuid import UUID
from canonical_drop_evidence_gate import Binding,Start,End,inspect_pair
from canonical_drop_tables import compile_tables
from hunt_cohort_placement import compile_plan,MATRIX

ROOT=Path(__file__).resolve().parents[1]
GEOMETRY='02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7'
STAGE='30111886fb87eea54820a5fc4384c31924dbfa1663a88ba08013f749a0912b75'
LATE_GEOMETRY='31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9'
LATE_STAGE='94816d5e2e9d7577751f8fe54913da03439970f6a3ef5b19db2eecfa89630260'
WORKSHOP_STAGE='e2b46f3b9dc5d2e8dbeb7d29fe436f98dabca6c8b23387e917730ae298469913'
MATRIX_PIN='0cdd82ae235c4d31dfb343078a9763f158a43813ce8cafd3b8c46737ec9a82b1'
CURVE_PIN='023aef334256f2a3d2e20c6bafd6b90a7b3de948bbcce7b66350f313dfbaa435'
XP=(0,1,3,6,10,15,21,28,36,45)
CLASS_IDS=frozenset(range(1,7))
REALMS=frozenset(('Articuno','Zapdos','Moltres'))
MILESTONES={'Articuno':('moraine','iceglass','whiteout'),
            'Zapdos':('reedglass','fulgar','thunderhead'),
            'Moltres':('cinderline','blackglass','ashencrown')}

class Refused(ValueError):pass
def need(v,msg):
    if not v:raise Refused(msg)
def uid(x):return type(x) is UUID and x.int!=0
def digest(raw):return sha256(raw).hexdigest()
def level(xp):return max(i for i,t in enumerate(XP,1) if t<=xp)

@dataclass(frozen=True)
class Profile:
    owner:UUID;world:UUID;realm:str;class_id:int;xp:int;level:int;points:int
    revision:int;first_service_paid:bool;survey_off:bool;milestones:tuple[str,...];talents:tuple[int,...]=(0,0,0,0)
    def valid(self):
        return (uid(self.owner) and uid(self.world) and self.realm in REALMS and
                type(self.class_id) is int and self.class_id in CLASS_IDS and
                type(self.xp) is int and 3<=self.xp<=45 and self.level==level(self.xp)
                and type(self.level) is int and type(self.points) is int and 0<=self.points<=self.level-1
                and type(self.revision) is int and self.revision>=0 and self.first_service_paid is True
                and self.survey_off is True and type(self.talents) is tuple and len(self.talents)==4
                and all(type(t) is int and 0<=t<=2 and (t==0 or self.level>=threshold) for t,threshold in zip(self.talents,(2,4,7,10)))
                and self.points+sum(t!=0 for t in self.talents)==self.level-1
                and type(self.milestones) is tuple
                and self.milestones==MILESTONES[self.realm][:len(self.milestones)]
                and (self.level<4 or len(self.milestones)>=1)
                and (self.level<7 or len(self.milestones)>=2)
                and (len(self.milestones)<3 or self.level==10))

@dataclass(frozen=True)
class NativeHunt:
    start:Start;end:End;binding:Binding;observed_level:int;geometry:str
    native_current_instance:bool;native_admitted_specimen:bool;native_actor_current:bool
    native_profile_revision:int;session:UUID;receipt:UUID
    # True means independently attained, never a result supplied from the client.
    independently_verified:bool
    stage:str=STAGE

@dataclass(frozen=True)
class Projection:
    result:str;xp:int;level:int;points:int;revision:int;advanced:bool

class Book:
    def __init__(self,raw,*,late_stage=None):
        self.geometry=GEOMETRY;self.stage=STAGE
        if late_stage is not None:
            need(type(late_stage) is bytes and digest(late_stage) in (LATE_STAGE,WORKSHOP_STAGE),'exact separate late stage required')
            self.geometry=LATE_GEOMETRY;self.stage=digest(late_stage)
        curve=(ROOT/'combat/progression_registry.mjs').read_bytes()
        need(digest(curve)==CURVE_PIN and digest(MATRIX.read_bytes())==MATRIX_PIN,'exact prior curve and cohort matrix required')
        need(tuple(map(int,re.search(rb'export const XP=Object.freeze\(\[([\d,]+)\]\);',curve)[1].split(b',')))==XP,'curve drift')
        self.tables=compile_tables(raw)
        plan=compile_plan(raw)
        self.rows={(r['realm'],r['family']):r for r in plan['cohorts']}
        self.catalog=digest(raw)

    def decide(self,p,h):
        need(type(p) is Profile and p.valid() and type(h) is NativeHunt,'invalid current profile or native hunt proof')
        need(h.geometry==self.geometry and h.stage==self.stage and uid(h.session) and uid(h.receipt) and
            h.native_profile_revision==p.revision and type(h.native_profile_revision) is int and
            all(v is True for v in (h.native_current_instance,h.native_admitted_specimen,h.native_actor_current,h.independently_verified)),
            'missing independently current native custody')
        b=h.binding;need(type(b) is Binding and b.world==str(p.world) and b.realm==p.realm,'crossed realm/world')
        profile=self.tables.get(b.species);need(profile is not None,'unreviewed root')
        inspect_pair(h.start,h.end,b,profile,h.native_current_instance)
        need(h.start.participant==p.owner and h.receipt not in (h.start.battle,h.start.participant,b.specimen,b.encounter,h.session),
            'native participant or receipt alias')
        row=self.rows.get((p.realm,b.family))
        need(row is not None and type(h.observed_level) is int and row['level']==h.observed_level,'wrong exact reviewed cohort level')
        # Every valid confirmed fight is consumed even if it gives no character XP.
        # It must never become payable after a later level, milestone, or restart.
        reason='EARNED'
        if p.level==10:reason='LEVEL_CAP'
        elif abs(h.observed_level-p.level)>1:reason='LEVEL_RANGE'
        elif p.xp+1==XP[p.level] and p.level in (3,6) and len(p.milestones)<(1 if p.level==3 else 2):reason='MILESTONE_REQUIRED'
        new=p.xp+(reason=='EARNED');lv=level(new);advanced=lv>p.level
        return Projection(reason,new,lv,p.points+int(advanced),p.revision+1,advanced)

def immutable_hunt(h):
    return (str(h.receipt),str(h.start.battle),str(h.binding.specimen),str(h.binding.encounter),
            str(h.start.participant),h.binding.world,h.binding.realm,h.binding.family,h.binding.species,
            h.observed_level,h.geometry,str(h.session),h.native_profile_revision,h.stage)

def encoded(p):return json.dumps(asdict(p),sort_keys=True,separators=(',',':'),default=str)

def open_live(*args,**kwargs):
    raise PermissionError('no independently authorized native hunt-XP profile host or save acknowledgement')

class _ProjectionJournal:
    """Detached SQLite reservation/ack demo, never a game profile owner.

    One event and immutable projection; do not release a failed/unknown event.
    Reconciliation only accepts the exact original before/after profile and
    independently verified native durable save receipt in the future host.
    """
    def __init__(self,path,book,world):
        need(uid(world),'world identity required')
        self.world=world;self.book=book;self.db=sqlite3.connect(path,isolation_level=None,timeout=5)
        self.db.executescript('''
        CREATE TABLE IF NOT EXISTS hunt_xp_world(id INTEGER PRIMARY KEY CHECK(id=1), world TEXT NOT NULL, geometry TEXT NOT NULL, catalog TEXT NOT NULL, stage TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS hunt_xp_claim(receipt TEXT PRIMARY KEY,battle TEXT UNIQUE NOT NULL,specimen TEXT UNIQUE NOT NULL,encounter TEXT UNIQUE NOT NULL,owner TEXT NOT NULL,scope TEXT NOT NULL,before TEXT NOT NULL,after TEXT NOT NULL,state TEXT NOT NULL CHECK(state IN ('HELD','ACKNOWLEDGED')),save TEXT UNIQUE);
        CREATE UNIQUE INDEX IF NOT EXISTS one_held_hunt_projection ON hunt_xp_claim(owner) WHERE state='HELD';
        CREATE TABLE IF NOT EXISTS hunt_xp_ack(receipt TEXT PRIMARY KEY REFERENCES hunt_xp_claim(receipt),payload TEXT NOT NULL,mac TEXT NOT NULL,file_sha TEXT NOT NULL UNIQUE);
        ''')
        self.db.execute('BEGIN IMMEDIATE')
        try:
            self.db.execute('INSERT OR IGNORE INTO hunt_xp_world VALUES(1,?,?,?,?)',(str(world),book.geometry,book.catalog,book.stage))
            need(self.db.execute('SELECT world,geometry,catalog,stage FROM hunt_xp_world WHERE id=1').fetchone()==(str(world),book.geometry,book.catalog,book.stage),'cross-world, stage or catalog ledger')
            self.db.commit()
        except BaseException:self.db.rollback();self.db.close();raise
    def close(self):self.db.close()
    def reserve(self,p,h):
        need(p.world==self.world,'wrong world journal')
        need(type(h) is NativeHunt,'native receipt required')
        # Revalidate durable identity, not a future profile if a replay is returned.
        decision=self.book.decide(p,h)
        ident=immutable_hunt(h);claim=json.dumps(ident,separators=(',',':'));before=encoded(p);after=encoded(decision)
        self.db.execute('BEGIN IMMEDIATE')
        try:
            old=self.db.execute('SELECT scope,before,after,state FROM hunt_xp_claim WHERE receipt=?',(ident[0],)).fetchone()
            if old is not None:
                need(old[:3]==(claim,before,after),'altered existing native claim')
                self.db.commit();return decision,old[3]
            try:self.db.execute('INSERT INTO hunt_xp_claim VALUES(?,?,?,?,?,?,?,? ,\'HELD\',NULL)',(*ident[:4],ident[4],claim,before,after))
            except sqlite3.IntegrityError as e:raise Refused('native battle, specimen or encounter consumed, or unresolved owner projection') from e
            self.db.commit();return decision,'HELD'
        except BaseException:self.db.rollback();raise
    def reconcile_signed_current(self,payload,mac,key):
        """Trusted native host-only protocol. Actual host registration remains absent.

        A verified HMAC binds the exact same-player save and an actual absolute
        scoreboard mirror; the future host must retain exclusive custody until
        this durable acknowledgement. The default public API still refuses.
        """
        need(self.book.geometry==LATE_GEOMETRY and type(payload) is str and len(payload)<=2048
            and type(key) is bytes and 32<=len(key)<=128 and any(key)
            and type(mac) is str and re.fullmatch(r'[0-9a-f]{64}',mac) is not None,'current private commit proof required')
        try:raw=payload.encode('ascii')
        except UnicodeEncodeError as e:raise Refused('invalid native receipt encoding') from e
        need(hmac.compare_digest(hmac.digest(key,raw,'sha256').hex(),mac),'native commit proof authentication failed')
        f=payload.split('|')
        need(len(f)==25 and f[24]==self.book.stage and f[0]=='ORIGINS-HUNT-XP-COMMIT/1' and f[1]==LATE_GEOMETRY and f[3]==str(self.world)
            and re.fullmatch(r'[0-9a-f]{64}',f[23]) is not None,'exact late native receipt scope required')
        receipt,battle,specimen,owner=f[2],f[5],f[6],f[4]
        # Validate exact fixed wire shape before the durable transaction.
        for x in (receipt,battle,specimen,owner,f[3],f[7],f[8]):
            try:need(str(UUID(x))==x and UUID(x).int!=0,'malformed native UUID')
            except ValueError as e:raise Refused('malformed native UUID') from e
        try:
            ints=tuple(int(f[i]) for i in range(10,21));tal=tuple(map(int,f[21].split(',')))
            need(all(str(n)==f[i] for i,n in zip(range(10,21),ints,strict=True)) and ','.join(map(str,tal))==f[21]
                and len(tal)==4 and all(0<=x<=2 for x in tal),'noncanonical native numeric form')
        except ValueError as e:raise Refused('invalid native numeric form') from e
        self.db.execute('BEGIN IMMEDIATE')
        try:
            row=self.db.execute('SELECT battle,specimen,encounter,owner,scope,before,after,state FROM hunt_xp_claim WHERE receipt=?',(receipt,)).fetchone()
            need(row is not None and row[:4]==(battle,specimen,f[8],owner),'unknown or substituted original native event')
            scope,before,after=map(json.loads,row[4:7])
            need(scope[5]==f[3] and scope[6]==before['realm'] and scope[7]==f[9] and scope[9]==ints[0] and scope[10]==f[1]
                and scope[11]==f[7] and scope[12]==before['revision'] and scope[13]==f[24],'exact original session/cohort binding differs')
            realm={'Articuno':1,'Zapdos':2,'Moltres':3}[before['realm']]
            need(ints[1:]==(realm,before['class_id'],after['revision'],before['xp'],before['level'],before['points'],
                    after['xp'],after['level'],after['points'],len(before['milestones']))
                and tuple(before['talents'])==tal and sum(t!=0 for t in tal)+after['points']==after['level']-1
                and f[22]==after['result'],'native projection differs from held absolute XP/point plan')
            old=self.db.execute('SELECT payload,mac,file_sha FROM hunt_xp_ack WHERE receipt=?',(receipt,)).fetchone()
            if row[7]=='ACKNOWLEDGED':
                need(old==(payload,mac,f[23]),'conflicting durable acknowledgement')
                self.db.commit();return 'ACKNOWLEDGED'
            need(old is None and row[7]=='HELD','unknown native acknowledgement state')
            try:
                self.db.execute('INSERT INTO hunt_xp_ack VALUES(?,?,?,?)',(receipt,payload,mac,f[23]))
                self.db.execute("UPDATE hunt_xp_claim SET state='ACKNOWLEDGED',save=? WHERE receipt=? AND state='HELD'",(f[23],receipt))
            except sqlite3.IntegrityError as e:raise Refused('native save marker replay') from e
            self.db.commit();return 'ACKNOWLEDGED'
        except BaseException:self.db.rollback();raise
    def acknowledge(self,*args,**kwargs):
        raise PermissionError('native durable profile acknowledgement is not registered')
