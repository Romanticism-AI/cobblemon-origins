"""Closed symmetric review persistence. No scheduler apply or native authority."""
import hashlib
import hmac
import re
import sqlite3
import uuid

FORMAT='ORIGINS-GUARDIAN-MULTI-REVIEW-1'
SITES={'moraine','iceglass','whiteout','fulgar','thunderhead','cinderline','blackglass','ashencrown'}
SCHEMA="""
CREATE TABLE IF NOT EXISTS symmetric_guardian_review_binding(
 run TEXT PRIMARY KEY,world TEXT NOT NULL,site TEXT NOT NULL,first TEXT NOT NULL,second TEXT NOT NULL,
 guardian_entity TEXT NOT NULL,guardian_pokemon TEXT NOT NULL,support_entity TEXT NOT NULL,support_pokemon TEXT NOT NULL,
 bound_at INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS symmetric_guardian_review_identity(identity TEXT PRIMARY KEY,run TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS symmetric_guardian_review_receipt(
 run TEXT PRIMARY KEY,battle TEXT NOT NULL UNIQUE,digest TEXT NOT NULL,payload BLOB NOT NULL,mac TEXT NOT NULL);
"""

def _u(s):
    try:return isinstance(s,str) and str(uuid.UUID(s))==s and uuid.UUID(s).int!=0
    except ValueError:return False

def _run(s):return isinstance(s,str) and re.fullmatch('[0-9a-f]{32}',s) is not None
def _time(s):return type(s) is int and 0<s<2**63
def _modes(a,b):return a in ('attack','heal','both') and b in ('attack','heal','both') and (a,b)!=('heal','heal')

class ReviewInbox:
    def __init__(self,db,key,*,fixture=False):
        if fixture is not True:raise PermissionError('symmetric native review is OFF')
        if not isinstance(key,bytes) or len(key)<32:raise ValueError('fixture key length')
        if db.in_transaction:raise RuntimeError('idle connection required')
        self.db,self.key=db,key
        db.executescript(SCHEMA)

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

    def bind(self,run,world,site,first,second,guardian,guardian_mon,support,support_mon,now):
        identities=(guardian,guardian_mon,support,support_mon)
        if not (_run(run) and world=='minecraft:overworld' and site in SITES and _time(now)
                and all(_u(v) for v in (first,second,*identities)) and len(set((first,second,*identities)))==6):
            return False
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            if not self._eligible(run,world,site,first,second,guardian,now):return False
            expected=(run,world,site,first,second,*identities)
            existing=self.db.execute('SELECT * FROM symmetric_guardian_review_binding WHERE run=?',(run,)).fetchone()
            burns=self.db.execute('SELECT identity,run FROM symmetric_guardian_review_identity WHERE identity IN (?,?,?,?)',identities).fetchall()
            if existing:return existing[:-1]==expected and len(burns)==4 and all(owner==run for _,owner in burns)
            if burns:return False
            self.db.execute('INSERT INTO symmetric_guardian_review_binding VALUES(?,?,?,?,?,?,?,?,?,?)',(*expected,now))
            self.db.executemany('INSERT INTO symmetric_guardian_review_identity VALUES(?,?)',[(i,run) for i in identities])
            return True

    def ingest(self,payload,mac,now):
        if not (_time(now) and isinstance(payload,bytes) and len(payload)<=4096 and isinstance(mac,str)
                and re.fullmatch('[a-f0-9]{64}',mac) and hmac.compare_digest(hmac.digest(self.key,payload,'sha256').hex(),mac)):
            return 'rejected'
        try:header,run,world,site,battle,first,second,g,gm,s,sm,observed,gf,sf,a,b=payload.decode('ascii').split('\n')
        except (UnicodeError,ValueError):return 'rejected'
        if not (header==FORMAT and _run(run) and world=='minecraft:overworld' and site in SITES
                and all(_u(v) for v in (battle,first,second,g,gm,s,sm)) and len(set((battle,first,second,g,gm,s,sm)))==7
                and re.fullmatch('[1-9][0-9]{0,10}',observed) and int(observed)<=now
                and all(re.fullmatch('0|[1-9][0-9]{0,9}',v) and int(v)<=2**31-1 for v in (gf,sf)) and _modes(a,b)):
            return 'rejected'
        observed=int(observed);digest=hashlib.sha256(payload).hexdigest()
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            binding=self.db.execute('SELECT * FROM symmetric_guardian_review_binding WHERE run=?',(run,)).fetchone()
            if not binding or binding[:-1]!=(run,world,site,first,second,g,gm,s,sm) or observed<binding[-1]:return 'rejected'
            burns=self.db.execute('SELECT identity,run FROM symmetric_guardian_review_identity WHERE identity IN (?,?,?,?)',(g,gm,s,sm)).fetchall()
            if len(burns)!=4 or any(owner!=run for _,owner in burns):return 'rejected'
            existing=self.db.execute('SELECT run,battle,digest,payload,mac FROM symmetric_guardian_review_receipt WHERE run=? OR battle=?',(run,battle)).fetchall()
            if existing:return 'repeat' if existing==[(run,battle,digest,payload,mac)] else 'conflict'
            if not self._eligible(run,world,site,first,second,g,now):return 'rejected'
            self.db.execute('INSERT INTO symmetric_guardian_review_receipt VALUES(?,?,?,?,?)',(run,battle,digest,payload,mac))
            return 'fixture-staged-only'
