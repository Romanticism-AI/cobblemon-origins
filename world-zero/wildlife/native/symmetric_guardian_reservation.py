"""Exact upstream fixture signing, separate from native boss authorization."""
import hashlib
import hmac
import re
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'encounters'))
from canonical_party_admission import CanonicalPartyAdmission,u,score,tick,stable
from symmetric_guardian_review import SITES

FORMAT='ORIGINS-GUARDIAN-MULTI-RESERVATION-DRAFT-1'
ARENA='12b625dd9a0316b0df6951e2370f6325fb9bc5baa864c563f80ad787b52c0b4a'
SCHEMA="""
CREATE TABLE IF NOT EXISTS symmetric_guardian_reservation_draft(
 run TEXT PRIMARY KEY,digest TEXT NOT NULL UNIQUE,payload BLOB NOT NULL,mac TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS symmetric_guardian_draft_identity(identity TEXT PRIMARY KEY,run TEXT NOT NULL);
"""

class DraftIssuer:
    def __init__(self,admission,draft_key,*,fixture=False):
        if fixture is not True or not isinstance(admission,CanonicalPartyAdmission) or admission.s.fixture is not True:
            raise PermissionError('symmetric Guardian reservation draft disabled')
        if not isinstance(draft_key,bytes) or len(draft_key)<32 or draft_key==admission.key:
            raise ValueError('distinct fixture reservation key required')
        self.a,self.key=admission,draft_key
        if admission.db.in_transaction:raise RuntimeError("idle scheduler connection required")
        admission.db.executescript(SCHEMA)

    def draft(self,run,first_lead,second_lead,guardian,guardian_mon,support,support_mon,now_epoch,now_tick):
        # Explicit separate IDs are proposals, not proofs of native ownership or boss authorization.
        if not (isinstance(run,str) and re.fullmatch('[a-f0-9]{32}',run) and tick(now_epoch) and score(now_tick)
                and all(u(v) for v in (first_lead,second_lead,guardian,guardian_mon,support,support_mon))
                and len({first_lead,second_lead,guardian,guardian_mon,support,support_mon})==6):return None
        db=self.a.db
        if db.in_transaction:raise RuntimeError('idle scheduler connection required')
        with db:
            db.execute('BEGIN IMMEDIATE')
            ticket=db.execute('SELECT world,nonce,request,upstream,revision,issued_epoch,expires_epoch,issued_tick,expires_tick,'
                              'site,faction,policy,payload,mac FROM canonical_pair_ticket WHERE run=?',(run,)).fetchone()
            if not ticket:return None
            world,nonce,request,group,rev,issued,expiry,it,et,site,faction,policy,raw,mac=ticket
            # Shared-faction signing remains separate; no unreviewed faction reward is granted here.
            p=self.a._packet(raw,mac)
            if (not p or policy!='none' or faction!='none' or p.policy!='none' or world!='minecraft:overworld'
                    or site not in SITES or self.a._scope(world) is None or p.faction!=faction
                    or (p.world,p.site,p.request,p.group,p.revision,p.issued_epoch,p.expires_epoch,p.issued_tick,p.expires_tick)!=(world,site,request,group,rev,issued,expiry,it,et)
                    or not issued<=now_epoch<expiry or not it<=now_tick<et):return None
            scope=self.a.scopes[world]
            if not scope.low<=nonce<=scope.high:return None
            seats=db.execute('SELECT player,level,role FROM canonical_pair_seat WHERE run=? ORDER BY role',(run,)).fetchall()
            if seats!=[(owner,lv,i) for i,(owner,lv) in enumerate(p.players,1)]:return None
            first,fl=p.players[0];second,sl=p.players[1]
            membership=db.execute('SELECT realm,revision,roster_digest FROM canonical_pair_group WHERE world=? AND upstream=?',(world,group)).fetchone()
            if membership!=(p.realm,p.revision,hashlib.sha256(stable([first,second])).hexdigest()):return None
            if len({first,second,first_lead,second_lead,guardian,guardian_mon,support,support_mon})!=8:return None
            state=db.execute("SELECT dungeon,world,stage,status,started,expires,observed,native_entity,native_bound_at,native_bound_size,policy FROM runs WHERE id=?",(run,)).fetchone()
            if (not state or state[:6]!=(site,world,3,'running',issued,expiry) or state[7]!=guardian or state[8] is None
                    or state[9]!=2 or state[10] is not None or max(state[6],state[8])>now_epoch):return None
            if db.execute('SELECT expected_size FROM strict_party_attempts WHERE run=?',(run,)).fetchone()!=(2,):return None
            if sorted(db.execute('SELECT player,present,qualified FROM roster WHERE run=?',(run,)).fetchall())!=sorted([(first,1,0),(second,1,0)]):return None
            payload='\n'.join(map(str,(FORMAT,run,world,site,nonce,it,et,issued,expiry,first,fl,second,sl,
                       first_lead,second_lead,guardian,guardian_mon,support,support_mon,ARENA,hashlib.sha256(raw).hexdigest()))).encode()
            signature=hmac.digest(self.key,payload,'sha256').hex();digest=hashlib.sha256(payload).hexdigest()
            expected=(run,digest,payload,signature)
            old=db.execute('SELECT * FROM symmetric_guardian_reservation_draft WHERE run=?',(run,)).fetchone()
            wilds=(guardian,guardian_mon,support,support_mon)
            burns=db.execute('SELECT identity,run FROM symmetric_guardian_draft_identity WHERE identity IN (?,?,?,?)',wilds).fetchall()
            if old:return (payload,signature) if old==expected and len(burns)==4 and all(owner==run for _,owner in burns) else None
            if burns:return None
            db.execute('INSERT INTO symmetric_guardian_reservation_draft VALUES(?,?,?,?)',expected)
            db.executemany('INSERT INTO symmetric_guardian_draft_identity VALUES(?,?)',[(identity,run) for identity in wilds])
            return payload,signature
