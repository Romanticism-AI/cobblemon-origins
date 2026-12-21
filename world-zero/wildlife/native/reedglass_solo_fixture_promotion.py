"""Explicit offline stock Reedglass fixture bridge; no native, clone or reward authority."""
import hashlib,hmac,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'encounters'))
from scheduler import Scheduler,Proof
from guardian_inbox import Inbox
from limited_solo_review_reader import read_original_solo

SCHEMA="""CREATE TABLE IF NOT EXISTS reedglass_stock_fixture_promotion(
run TEXT PRIMARY KEY,event TEXT UNIQUE NOT NULL,battle TEXT UNIQUE NOT NULL,stage TEXT NOT NULL,map TEXT NOT NULL,
receipt_digest TEXT NOT NULL,scheduler_digest TEXT NOT NULL,applied INTEGER NOT NULL);"""
class ReedglassStockFixturePromotion:
    def __init__(self,scheduler,binding,key,pin,stage,*,fixture=False):
        if fixture is not True or not isinstance(scheduler,Scheduler) or scheduler.fixture is not True or not isinstance(binding,Inbox) or binding.db is not scheduler.db:
            raise PermissionError('explicit exact stock solo fixture only')
        if scheduler.db.in_transaction:raise RuntimeError('idle scheduler required')
        if not isinstance(key,bytes) or len(key)<32 or key==binding.key or not isinstance(pin,str) or not hmac.compare_digest(hashlib.sha256(key).hexdigest(),pin) or stage not in (None,'31','32'):
            raise ValueError('independent explicit stock review key/stage required')
        self.s,self.binding,self.db,self.key,self.pin,self.stage=scheduler,binding,scheduler.db,key,pin,stage
        self.db.executescript(SCHEMA)
    def promote(self,base,run,world,now):
        if world!='minecraft:overworld':return 'rejected'
        try:r=read_original_solo(base,run,self.stage,self.key,self.pin,now)
        except (ValueError,UnicodeError,OSError):return 'rejected'
        with self.db:
            self.s._begin()
            player,guardian,pokemon,battle,observed=(r[k] for k in ('player','guardianEntity','guardianPokemon','battle','observed'))
            event='cobblemon:'+battle
            proof=Proof(event,run,player,'guardian','native-victory',observed,guardian,(player,))
            digest=hashlib.sha256(repr(proof).encode()).hexdigest()
            exact=(run,event,battle,self.stage or '02c',r['mapGeometrySha256'],r['receiptSha256'],digest)
            state=self.db.execute('SELECT dungeon,world,stage,status,victory_event,policy,native_bound_size,native_entity FROM runs WHERE id=?',(run,)).fetchone()
            # Independent original binding exists before dispatch. No newly
            # inferred cohort, no faction reward and no fallback from pairs.
            original=self.db.execute('SELECT entity,pokemon,world FROM native_guardian_binding WHERE run=?',(run,)).fetchone()
            frozen=self.binding._frozen(run,'reedglass');bound=self.binding._binding_tick(run)
            roster=self.db.execute('SELECT player,present FROM roster WHERE run=?',(run,)).fetchall()
            if not state or state[:2]!=('reedglass',world) or state[5] is not None or state[6:]!=(1,guardian) or original!=(guardian,pokemon,world) or frozen!={player} or bound is None or bound>r['dispatched'] or {x[0] for x in roster}!={player}:
                return 'rejected'
            old=self.db.execute('SELECT run,event,battle,stage,map,receipt_digest,scheduler_digest FROM reedglass_stock_fixture_promotion WHERE run=? OR event=? OR battle=?',(run,event,battle)).fetchall()
            saved=self.db.execute('SELECT run,digest FROM proofs WHERE id=?',(event,)).fetchone()
            if old:return 'repeat' if old==[exact] and state[4]==event and state[2]>=4 and saved==(run,digest) else 'conflict'
            if saved is not None or state[4] is not None or self.db.execute('SELECT 1 FROM native_guardian_inbox WHERE run=? OR event=?',(run,event)).fetchone():return 'conflict'
            table=self.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='symmetric_guardian_fixture_promotion'").fetchone()
            if table and self.db.execute('SELECT 1 FROM symmetric_guardian_fixture_promotion WHERE run=? OR event=?',(run,event)).fetchone():return 'conflict'
            packet=(run,world,guardian,pokemon,event,observed,player,(player,))
            if roster!=[(player,1)] or not self.binding._eligible(packet,now):return 'rejected'
            result=self.s._record_locked(proof,world,now)
            if result!='advanced':return 'conflict' if result in ('repeat','conflict') else 'rejected'
            self.db.execute('INSERT INTO reedglass_stock_fixture_promotion VALUES(?,?,?,?,?,?,?,?)',(*exact,now))
            return 'fixture-promoted'
