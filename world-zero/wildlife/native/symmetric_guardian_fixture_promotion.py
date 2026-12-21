"""Explicit separate offline scheduler fixture; never native or reward authority."""
import hashlib
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"encounters"))
from symmetric_guardian_review import ReviewInbox,_run,_time
from scheduler import Scheduler,Proof
from shared_faction_authority import SharedRealmAuthority,POLICY as GROUP_POLICY
from canonical_party_admission import SITES

SCHEMA="""
CREATE TABLE IF NOT EXISTS symmetric_guardian_fixture_promotion(
 run TEXT PRIMARY KEY,event TEXT NOT NULL UNIQUE,battle TEXT NOT NULL UNIQUE,
 scope TEXT NOT NULL,review_digest TEXT NOT NULL,proof_digest TEXT NOT NULL,applied INTEGER NOT NULL);
"""

class FixturePromotion:
    def __init__(self,scheduler,review,*,fixture=False,faction_authority=None):
        if fixture is not True or not isinstance(scheduler,Scheduler) or scheduler.fixture is not True                 or not isinstance(review,ReviewInbox) or review.db is not scheduler.db:
            raise PermissionError('explicit exact offline fixture connection required')
        if scheduler.db.in_transaction:raise RuntimeError('idle scheduler connection required')
        if faction_authority is not None and (not isinstance(faction_authority,SharedRealmAuthority)
                or faction_authority.db is not scheduler.db or faction_authority.s is not scheduler
                or faction_authority.key in (review.key,review.draft_key)):
            raise ValueError('independent exact fixture faction authority required')
        self.s,self.review,self.db,self.faction=scheduler,review,scheduler.db,faction_authority
        self.db.executescript(SCHEMA)

    def promote(self,run,world,now):
        if not (_run(run) and world=='minecraft:overworld' and _time(now)):return 'rejected'
        with self.db:
            self.s._begin()
            row=self.db.execute('SELECT battle,digest,payload,mac FROM symmetric_guardian_review_receipt WHERE run=?',(run,)).fetchone()
            if not row:return 'rejected'
            battle,digest,payload,mac=row
            packet=self.review._verified(payload,mac,now)
            if not packet or packet[:2]!=(run,world) or packet[3]!=battle or hashlib.sha256(payload).hexdigest()!=digest                     or not self.review._lineage(packet):return 'rejected'
            _,_,site,_,first,second,g,gm,s,sm,observed,*_=packet
            # No symbolic reward policy is presumed. The existing shared faction policy
            # requires its independently verified original authority, never inferred from review.
            state=self.db.execute('SELECT dungeon,world,stage,status,victory_event,policy FROM runs WHERE id=?',(run,)).fetchone()
            ticket=self.db.execute('SELECT policy,faction FROM canonical_pair_ticket WHERE run=?',(run,)).fetchone()
            if not state or state[:2]!=(site,world) or not ticket:return 'rejected'
            if state[5] is None:
                if ticket!=('none','none'):return 'rejected'
            elif state[5]!=GROUP_POLICY or ticket[0]!=GROUP_POLICY or self.faction is None:
                return 'rejected'
            else:
                deploy=self.db.execute('SELECT deployment FROM canonical_pair_scope WHERE world=?',(world,)).fetchone()
                if not deploy or not self.faction.original_matches(run,world,SITES[site][1],deploy[0],ticket[1],(first,second),observed):
                    return 'rejected'
            event='cobblemon:'+battle
            proof=Proof(event,run,first,'guardian','native-victory',observed,g,(first,second))
            proof_digest=hashlib.sha256(repr(proof).encode()).hexdigest()
            scope=self.review._key_scope()
            expected=(run,event,battle,scope,digest,proof_digest)
            previous=self.db.execute('SELECT run,event,battle,scope,review_digest,proof_digest FROM symmetric_guardian_fixture_promotion WHERE run=? OR event=? OR battle=?',
                                     (run,event,battle)).fetchall()
            saved=self.db.execute('SELECT run,digest FROM proofs WHERE id=?',(event,)).fetchone()
            if previous:
                # Historical repeat must retain exact scheduler proof and victory plus
                # original signed draft and both identity-burn ledgers (checked above).
                return 'repeat' if previous==[expected] and state[4]==event and state[2]>=4 and saved==(run,proof_digest) else 'conflict'
            # Never adopt old single-wild fixture evidence or an independently
            # inserted scheduler proof as symmetric progression.
            old_table=self.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='native_guardian_inbox'").fetchone()
            if saved is not None or state[4] is not None or old_table and self.db.execute(
                'SELECT 1 FROM native_guardian_inbox WHERE run=? OR event=?',(run,event)).fetchone():
                return 'conflict'
            if not self.review._eligible(run,world,site,first,second,g,now):return 'rejected'
            if state[5]==GROUP_POLICY and not self.faction.original_matches(run,world,SITES[site][1],deploy[0],ticket[1],(first,second),now):
                return 'rejected'
            result=self.s._record_locked(proof,world,now)
            if result!='advanced':return 'conflict' if result in ('repeat','conflict') else 'rejected'
            self.db.execute('INSERT INTO symmetric_guardian_fixture_promotion VALUES(?,?,?,?,?,?,?)',(*expected,now))
            return 'fixture-promoted'
