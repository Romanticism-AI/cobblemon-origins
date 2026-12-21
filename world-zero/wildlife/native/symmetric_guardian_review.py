"""Closed symmetric review persistence. No scheduler apply or native authority."""
import hashlib
import hmac
import re
import sqlite3
import uuid
from pathlib import Path

FORMAT='ORIGINS-GUARDIAN-MULTI-REVIEW-1'
DRAFT_FORMAT='ORIGINS-GUARDIAN-MULTI-RESERVATION-DRAFT-1'
FULL_DRAFT_FORMAT='ORIGINS-GUARDIAN-MULTI-FULL-MAP-DRAFT-1'
FULL_REVIEW_FORMAT='ORIGINS-GUARDIAN-MULTI-FULL-MAP-REVIEW-1'
FULL_MAPS={
 'V1':('860dad885aa3fc86202c126d61e4428b0e809362099a6ca259ee3e3daa539a06','203e51274a980d9eb1eae04cf3972d30c0ff25159e654fe3e96513db7c492003'),
 'V3':('f410ab4f2ab4b726e3e6a689b60481e3784541ac33e6ff3b9f28fdd5dbad6d8a','e88efcc9d7b8e63fe713923da12ec0dc3054a2c49f94c703d2a4d8966ba5a416'),
 'V3-PHYSICAL':('9156a68b7133113ccc68bb548d53e836d6101477a2b811a6d490c987aca3c10b','4950f45981f431d01eb68b07bbb3905b0d9929f20ee1fc8d7bd7f2836cbe3b0e'),
 'V3-PHYSICAL-STARTERS':('02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7','c070697f70e0793bd11e4913ca43dcd6d65ec42a35f7ca583324a7af5c7e91be'),
}
ARENA='12b625dd9a0316b0df6951e2370f6325fb9bc5baa864c563f80ad787b52c0b4a'
SITES={'moraine','iceglass','whiteout','fulgar','thunderhead','cinderline','blackglass','ashencrown'}
SCHEMA="""
CREATE TABLE IF NOT EXISTS symmetric_guardian_review_binding(
 run TEXT PRIMARY KEY,world TEXT NOT NULL,site TEXT NOT NULL,first TEXT NOT NULL,second TEXT NOT NULL,
 guardian_entity TEXT NOT NULL,guardian_pokemon TEXT NOT NULL,support_entity TEXT NOT NULL,support_pokemon TEXT NOT NULL,
 bound_at INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS symmetric_guardian_review_identity(identity TEXT PRIMARY KEY,run TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS symmetric_guardian_review_key_scope(scope TEXT PRIMARY KEY,key_pin TEXT NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS symmetric_guardian_review_receipt(
 run TEXT PRIMARY KEY,battle TEXT NOT NULL UNIQUE,digest TEXT NOT NULL,payload BLOB NOT NULL,mac TEXT NOT NULL);
"""

def _u(s):
    try:return isinstance(s,str) and str(uuid.UUID(s))==s and uuid.UUID(s).int!=0
    except ValueError:return False

def _run(s):return isinstance(s,str) and re.fullmatch('[0-9a-f]{32}',s) is not None
def _time(s):return type(s) is int and 0<s<2**63
def _modes(a,b):return a in ('attack','heal','both') and b in ('attack','heal','both') and (a,b)!=('heal','heal')

def full_scope(version,archive,manifest):
    if version not in FULL_MAPS:raise ValueError('explicit full-map selection required')
    if not isinstance(archive,Path) or not isinstance(manifest,Path) or archive.is_symlink() or manifest.is_symlink():
        raise ValueError('exact source paths required')
    if not archive.is_file() or not manifest.is_file() or archive.stat().st_size>64*1024*1024 or manifest.stat().st_size>65536:
        raise ValueError('full-map source bounds')
    expected=FULL_MAPS[version]
    with archive.open('rb') as f:map_sha=hashlib.file_digest(f,'sha256').hexdigest()
    arena_sha=hashlib.sha256(manifest.read_bytes()).hexdigest()
    if (map_sha,arena_sha)!=expected:raise ValueError('selected full-map archive/manifest mismatch')
    return expected

class ReviewInbox:
    def __init__(self,db,key,draft_key,*,fixture=False):
        if fixture is not True:raise PermissionError('symmetric native review is OFF')
        if (not isinstance(key,bytes) or len(key)<32 or not isinstance(draft_key,bytes) or len(draft_key)<32
                or key==draft_key):raise ValueError('distinct review and reservation fixture keys required')
        if db.in_transaction:raise RuntimeError('idle connection required')
        self.db,self.key,self.draft_key=db,key,draft_key
        db.executescript(SCHEMA)
        scope=self._key_scope();pin=hashlib.sha256(key).hexdigest()
        with db:
            db.execute('BEGIN IMMEDIATE')
            current=db.execute('SELECT key_pin FROM symmetric_guardian_review_key_scope WHERE scope=?',(scope,)).fetchone()
            other=db.execute('SELECT scope FROM symmetric_guardian_review_key_scope WHERE key_pin=?',(pin,)).fetchone()
            try:
                draft=db.execute('SELECT key_pin FROM symmetric_guardian_draft_key_scope WHERE scope=?',(scope,)).fetchone()
                cross=db.execute('SELECT scope FROM symmetric_guardian_draft_key_scope WHERE key_pin=?',(pin,)).fetchone()
            except sqlite3.OperationalError:raise ValueError('independent signed draft scope required')
            if (draft!=(hashlib.sha256(draft_key).hexdigest(),) or cross is not None
                or current is not None and current!=(pin,) or other is not None and other!=(scope,)):
                raise ValueError('review key or draft key belongs to another explicit scope')
            if current is None:db.execute('INSERT INTO symmetric_guardian_review_key_scope VALUES(?,?)',(scope,pin))

    def _key_scope(self):return 'room-only'
    def _arena(self):return ARENA
    def _draft_values(self,raw):return raw.decode('ascii').split('\n')
    def _receipt_values(self,raw):return raw.decode('ascii').split('\n')

    def _eligible(self,run,world,site,first,second,guard,now):
        # This is the scheduler's exact original strict ordered pair, not an
        # arbitrary present set. Fail closed absent the canonical ticket.
        try:
            row=self.db.execute("SELECT dungeon,world,native_entity,started,observed,native_bound_at,native_bound_size,expires "
                "FROM runs WHERE id=? AND stage=3 AND status='running'",(run,)).fetchone()
            seats=self.db.execute('SELECT role,player FROM canonical_pair_seat WHERE run=? ORDER BY role',(run,)).fetchall()
            ticket=self.db.execute('SELECT site,world,expires_epoch FROM canonical_pair_ticket WHERE run=?',(run,)).fetchone()
            strict=self.db.execute('SELECT expected_size FROM strict_party_attempts WHERE run=?',(run,)).fetchone()
            roster=self.db.execute('SELECT player,present FROM roster WHERE run=?',(run,)).fetchall()
        except sqlite3.OperationalError:
            return False
        return bool(row and row[:3]==(site,world,guard) and row[5] is not None and row[6]==2
            and max(row[3],row[4],row[5])<=now<row[7] and strict==(2,)
            and seats==[(1,first),(2,second)] and ticket and ticket[:2]==(site,world) and now<ticket[2]
            and sorted(roster)==sorted([(first,1),(second,1)]))

    def _draft(self,run,world,site,first,second,g,gm,s,sm,now):
        # Native review must point to the independently signed frozen
        # reservation, never merely today's scheduler roster.
        try:
            scope=self._key_scope()
            if self.db.execute('SELECT key_pin FROM symmetric_guardian_draft_key_scope WHERE scope=?',(scope,)).fetchone()!=(hashlib.sha256(self.draft_key).hexdigest(),):return False
            if self.db.execute('SELECT key_pin FROM symmetric_guardian_review_key_scope WHERE scope=?',(scope,)).fetchone()!=(hashlib.sha256(self.key).hexdigest(),):return False
            row=self.db.execute('SELECT digest,payload,mac FROM symmetric_guardian_reservation_draft WHERE run=?',(run,)).fetchone()
            burns=self.db.execute('SELECT identity,run FROM symmetric_guardian_draft_identity WHERE identity IN (?,?,?,?)',(g,gm,s,sm)).fetchall()
            ticket=self.db.execute('SELECT nonce,issued_tick,expires_tick,issued_epoch,expires_epoch,payload FROM canonical_pair_ticket WHERE run=?',(run,)).fetchone()
        except sqlite3.OperationalError:return False
        if (not row or not ticket or len(burns)!=4 or any(owner!=run for _,owner in burns)
                or not isinstance(row[1],bytes) or len(row[1])>4096 or not isinstance(row[2],str)
                or hashlib.sha256(row[1]).hexdigest()!=row[0]
                or not hmac.compare_digest(hmac.digest(self.draft_key,row[1],'sha256').hex(),row[2])):return False
        try:header,d_run,d_world,d_site,nonce,it,et,issued,expiry,d_first,fl,d_second,sl,lead1,lead2,d_g,d_gm,d_s,d_sm,arena,parent=self._draft_values(row[1])
        except (UnicodeError,ValueError):return False
        if not (header==DRAFT_FORMAT and (d_run,d_world,d_site,d_first,d_second,d_g,d_gm,d_s,d_sm)==(run,world,site,first,second,g,gm,s,sm)
                and all(_u(v) for v in (lead1,lead2)) and len({first,second,g,gm,s,sm,lead1,lead2})==8
                and all(re.fullmatch('0|[1-9][0-9]{0,10}',v) for v in (nonce,it,et,issued,expiry,fl,sl))
                and (int(nonce),int(it),int(et),int(issued),int(expiry))==ticket[:5]
                and arena==self._arena() and parent==hashlib.sha256(ticket[5]).hexdigest() and int(issued)<=now<int(expiry)):
            return False
        seats=self.db.execute('SELECT role,player,level FROM canonical_pair_seat WHERE run=? ORDER BY role',(run,)).fetchall()
        return seats==[(1,first,int(fl)),(2,second,int(sl))]

    def bind(self,run,world,site,first,second,guardian,guardian_mon,support,support_mon,now):
        identities=(guardian,guardian_mon,support,support_mon)
        if not (_run(run) and world=='minecraft:overworld' and site in SITES and _time(now)
                and all(_u(v) for v in (first,second,*identities)) and len(set((first,second,*identities)))==6):
            return False
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            if not self._eligible(run,world,site,first,second,guardian,now) or not self._draft(run,world,site,first,second,*identities,now):return False
            expected=(run,world,site,first,second,*identities)
            existing=self.db.execute('SELECT * FROM symmetric_guardian_review_binding WHERE run=?',(run,)).fetchone()
            burns=self.db.execute('SELECT identity,run FROM symmetric_guardian_review_identity WHERE identity IN (?,?,?,?)',identities).fetchall()
            if existing:return existing[:-1]==expected and len(burns)==4 and all(owner==run for _,owner in burns)
            if burns:return False
            self.db.execute('INSERT INTO symmetric_guardian_review_binding VALUES(?,?,?,?,?,?,?,?,?,?)',(*expected,now))
            self.db.executemany('INSERT INTO symmetric_guardian_review_identity VALUES(?,?)',[(i,run) for i in identities])
            return True

    def _verified(self,payload,mac,now):
        if not (_time(now) and isinstance(payload,bytes) and len(payload)<=4096 and isinstance(mac,str)
                and re.fullmatch('[a-f0-9]{64}',mac) and hmac.compare_digest(hmac.digest(self.key,payload,'sha256').hex(),mac)):
            return None
        try:header,run,world,site,battle,first,second,g,gm,s,sm,observed,gf,sf,a,b=self._receipt_values(payload)
        except (UnicodeError,ValueError):return None
        if not (header==FORMAT and _run(run) and world=='minecraft:overworld' and site in SITES
                and all(_u(v) for v in (battle,first,second,g,gm,s,sm)) and len(set((battle,first,second,g,gm,s,sm)))==7
                and re.fullmatch('[1-9][0-9]{0,10}',observed) and int(observed)<=now
                and all(re.fullmatch('0|[1-9][0-9]{0,9}',v) and int(v)<=2**31-1 for v in (gf,sf)) and _modes(a,b)):
            return None
        return run,world,site,battle,first,second,g,gm,s,sm,int(observed),int(gf),int(sf),a,b

    def _lineage(self,packet):
        run,world,site,battle,first,second,g,gm,s,sm,observed,*_=packet
        binding=self.db.execute('SELECT * FROM symmetric_guardian_review_binding WHERE run=?',(run,)).fetchone()
        if not binding or binding[:-1]!=(run,world,site,first,second,g,gm,s,sm) or observed<binding[-1]:return False
        if not self._draft(run,world,site,first,second,g,gm,s,sm,observed):return False
        burns=self.db.execute('SELECT identity,run FROM symmetric_guardian_review_identity WHERE identity IN (?,?,?,?)',(g,gm,s,sm)).fetchall()
        return len(burns)==4 and all(owner==run for _,owner in burns)

    def ingest(self,payload,mac,now):
        packet=self._verified(payload,mac,now)
        if packet is None:return 'rejected'
        run,world,site,battle,first,second,g,gm,s,sm,observed,*_=packet
        digest=hashlib.sha256(payload).hexdigest()
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            if not self._lineage(packet):return 'rejected'
            existing=self.db.execute('SELECT run,battle,digest,payload,mac FROM symmetric_guardian_review_receipt WHERE run=? OR battle=?',(run,battle)).fetchall()
            if existing:return 'repeat' if existing==[(run,battle,digest,payload,mac)] else 'conflict'
            if not self._eligible(run,world,site,first,second,g,now):return 'rejected'
            self.db.execute('INSERT INTO symmetric_guardian_review_receipt VALUES(?,?,?,?,?)',(run,battle,digest,payload,mac))
            return 'fixture-staged-only'

class FullMapReviewInbox(ReviewInbox):
    """Explicit full-map fixture review. Historical and other full-map
    envelopes cannot be normalized into the selected scope."""
    def __init__(self,db,key,draft_key,version,archive,manifest,*,fixture=False):
        if fixture is not True:raise PermissionError('full-map review is OFF')
        self.scope=full_scope(version,archive,manifest)
        super().__init__(db,key,draft_key,fixture=True)
    def _key_scope(self):return self.scope[0]
    def _arena(self):return self.scope[1]
    def _draft_values(self,raw):
        s=raw.decode('ascii').split('\n')
        if len(s)!=22 or s[0]!=FULL_DRAFT_FORMAT or tuple(s[19:21])!=self.scope:raise ValueError('wrong full draft scope')
        return [DRAFT_FORMAT,*s[1:19],s[20],s[21]]
    def _receipt_values(self,raw):
        s=raw.decode('ascii').split('\n')
        if len(s)!=18 or s[0]!=FULL_REVIEW_FORMAT or tuple(s[16:18])!=self.scope:raise ValueError('wrong full review scope')
        return [FORMAT,*s[1:16]]
