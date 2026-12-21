"""Separate stage33 renewable native ordinary PvW XP projections, default OFF.
No scoreboard write or player profile owner. Exact terminal conservation shares
SQLite with the fifty population generation; old geometry cannot migrate."""
from dataclasses import asdict,dataclass
from hashlib import sha256
import hmac,re
from pathlib import Path
from uuid import UUID
import json,sqlite3,sys
from cadence import require,Refused,Conflict,_digest
from fifty_scope import FiftyPopulation,ARCHIVE,STAGE,PACKSET
from reward_outbox import encoded
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from hunt_progression import Profile,Projection,XP,level
DOMAIN='ORIGINS/FIFTY-HUNT-XP/1'
def projection_wire(scope,held):
    p=held.before;a=held.projection
    return '|'.join(map(str,[DOMAIN,scope.archive,scope.stage,scope.packset,scope.policy_sha,scope.deployment.hex,scope.world.hex,held.claim,held.terminal,held.slot,held.generation,held.owner,held.session,
      {'Articuno':1,'Zapdos':2,'Moltres':3}[p.realm],p.class_id,p.xp,p.level,p.points,a.xp,a.level,a.points,a.revision,len(p.milestones),','.join(map(str,p.talents)),a.result]))
class ProfileAuthority:
    def review(self,scope,profile,session,terminal,slot,generation):return False
    def acknowledge(self,scope,claim,expected,opaque):return None
@dataclass(frozen=True)
class HeldXP:
    claim:str;terminal:str;slot:str;generation:int;owner:str;session:str;before:Profile;projection:Projection;state:str='HELD'
def open_live(*args,**kwargs):raise PermissionError('no stage33 authentic native profile or durable score mirror host')
def serial(x):return json.dumps(x,sort_keys=True,separators=(',',':'),default=str)
class SignedCommitAuthority(ProfileAuthority):
    """Verifies only exact native save + mirror receipt. An independent profile
    review implementation must still be supplied; default review denies all."""
    def __init__(self,key):
        require(type(key) is bytes and 32<=len(key)<=128 and any(key),'separate nondefault native XP commit key')
        self.key=key
    def acknowledge(self,scope,claim,expected,opaque):
        if type(opaque) is not tuple or len(opaque)!=2:return None
        payload,tag=opaque
        if type(payload) is not str or type(tag) is not str or not re.fullmatch(r'[0-9a-f]{64}',tag) or not payload.startswith(expected+'|'):return None
        save=payload[len(expected)+1:]
        if not re.fullmatch(r'[0-9a-f]{64}',save) or save=='0'*64:return None
        try:actual=hmac.digest(self.key,payload.encode('ascii'),'sha256').hex()
        except UnicodeError:return None
        return save if hmac.compare_digest(actual,tag) else None
class _XP:
    def __init__(self,population,authority):
        require(type(population) is FiftyPopulation and isinstance(authority,ProfileAuthority),'exact stage33 renewable host and independent native profile authority')
        self.x=population;self.a=authority
        with self.x._tx() as tx:
            tx.execute('''CREATE TABLE IF NOT EXISTS fifty_xp_projection(claim TEXT PRIMARY KEY,slot TEXT NOT NULL,generation INTEGER NOT NULL,
                terminal TEXT UNIQUE NOT NULL,owner TEXT NOT NULL,session TEXT NOT NULL,before TEXT NOT NULL,projection TEXT NOT NULL,
                state TEXT NOT NULL CHECK(state IN ('HELD','ACKNOWLEDGED')),save_digest TEXT UNIQUE,UNIQUE(slot,generation),
                FOREIGN KEY(slot,generation) REFERENCES generations(slot,generation))''')
            tx.execute("CREATE UNIQUE INDEX IF NOT EXISTS fifty_one_held_xp ON fifty_xp_projection(owner) WHERE state='HELD'")
    def _terminal(self,tx,slot,generation):
        g=tx.execute('SELECT * FROM generations WHERE slot=? AND generation=?',(slot,generation)).fetchone()
        require(g is not None and g['phase'] in ('TERMINAL','RETIRED') and g['terminal_kind']=='NATIVE_PVW_DEFEAT' and g['terminal_context'] and g['terminal_serial'],'only genuine durable ordinary PvW terminal')
        ctx=json.loads(g['terminal_context']);p=tx.execute('SELECT kind,context FROM proofs WHERE serial=?',(g['terminal_serial'],)).fetchone()
        require(p is not None and (p['kind'],p['context'])==('EXACT_NATIVE_TERMINAL',_digest(['EXACT_NATIVE_TERMINAL',self.x.scope_fields,ctx])),'native terminal proof differs')
        s=self.x.policy[slot];matches={'slot':slot,'generation':generation,'entity':g['entity'],'pokemon':g['pokemon'],'actor':g['terminal_actor'],'session':g['terminal_session'],'battle':g['terminal_battle'],'event_tick':g['terminal_tick'],'family':s.family,'species':s.species,'realm':s.realm,'level':s.level,'region':s.region,'witness':s.witness,'reason':'NATIVE_PVW_DEFEAT'}
        require(all(ctx.get(k)==v for k,v in matches.items()),'terminal native identity or habitat differs')
        b=tx.execute('SELECT slot,generation,actor,started_tick FROM battles WHERE battle=?',(g['terminal_battle'],)).fetchone()
        require(b is not None and (b['slot'],b['generation'],b['actor'])==(slot,generation,g['terminal_actor']) and b['started_tick']<=g['terminal_tick'],'actual battle start not conserved')
        return s,g
    def stage(self,slot,generation,profile,session):
        require(type(slot) is str and slot in self.x.policy and type(generation) is int and generation>0 and type(profile) is Profile and profile.valid() and profile.world==self.x.scope.world and type(session) is UUID and session.int!=0,'exact valid paid-service player profile and session required')
        with self.x._tx() as tx:
            s,g=self._terminal(tx,slot,generation)
            require(profile.owner.hex==g['terminal_actor'] and session.hex==g['terminal_session'] and profile.realm==s.realm,'foreign player/realm/session')
            terminal=g['terminal_serial'];claim=sha256(encoded([DOMAIN,self.x.scope_fields,slot,generation,terminal]).encode()).hexdigest()
            old=tx.execute('SELECT * FROM fifty_xp_projection WHERE claim=?',(claim,)).fetchone()
            if old:
                require((old['terminal'],old['owner'],old['session'],old['before'])==(terminal,profile.owner.hex,session.hex,serial(asdict(profile))),'held original XP projection cannot be recomputed at a changed profile')
                projection=Projection(**json.loads(old['projection']));return HeldXP(claim,terminal,slot,generation,profile.owner.hex,session.hex,profile,projection,old['state'])
        # Independent trusted profile read cannot re-enter SQLite or run server
        # work while the ledger is locked. Exact terminal revalidated below.
        try:verified=self.a.review(self.x.scope,profile,session,terminal,slot,generation)
        except Exception as e:raise Refused('native profile authority unavailable') from e
        require(verified is True,'native profile/terminal revision not independently verified')
        reason='EARNED'
        if profile.level==10:reason='LEVEL_CAP'
        elif abs(s.level-profile.level)>1:reason='LEVEL_RANGE'
        elif s.level>=7 and len(profile.milestones)<2 or s.level>=4 and len(profile.milestones)<1:reason='REGIONAL_MILESTONE_REQUIRED'
        elif profile.xp+1==XP[profile.level] and profile.level in (3,6) and len(profile.milestones)<(1 if profile.level==3 else 2):reason='MILESTONE_REQUIRED'
        # A durable no-XP consumption remains immutable, including level cap.
        new=profile.xp+int(reason=='EARNED');lv=level(new);advance=lv>profile.level;projection=Projection(reason,new,lv,profile.points+int(advance),profile.revision+1,advance)
        with self.x._tx() as tx:
            _,g2=self._terminal(tx,slot,generation);require(g2['terminal_serial']==terminal,'terminal changed during authority review')
            existing=tx.execute('SELECT * FROM fifty_xp_projection WHERE claim=?',(claim,)).fetchone()
            if existing:
                require(existing['before']==serial(asdict(profile)) and existing['projection']==serial(asdict(projection)),'concurrent profile changed')
                return HeldXP(claim,terminal,slot,generation,profile.owner.hex,session.hex,profile,projection,existing['state'])
            try:tx.execute('INSERT INTO fifty_xp_projection VALUES(?,?,?,?,?,?,?,?,?,NULL)',(claim,slot,generation,terminal,profile.owner.hex,session.hex,serial(asdict(profile)),serial(asdict(projection)),'HELD'))
            except sqlite3.IntegrityError as e:raise Conflict('native terminal already consumed or original owner has unresolved XP projection') from e
        return HeldXP(claim,terminal,slot,generation,profile.owner.hex,session.hex,profile,projection)
    def acknowledge(self,held,opaque):
        require(type(held) is HeldXP,'exact held XP projection required')
        # Exact independently provided durable save acknowledgement; default refuses.
        expected=projection_wire(self.x.scope,held)
        try:save=self.a.acknowledge(self.x.scope,held.claim,expected,opaque)
        except Exception as e:raise Refused('native durable save acknowledgement unavailable') from e
        require(type(save) is str and len(save)==64 and all(c in '0123456789abcdef' for c in save) and save!='0'*64,'independently authenticated native save/score mirror proof required')
        with self.x._tx() as tx:
            row=tx.execute('SELECT * FROM fifty_xp_projection WHERE claim=?',(held.claim,)).fetchone()
            require(row is not None and (row['terminal'],row['owner'],row['session'],row['before'],row['projection'])==(held.terminal,held.owner,held.session,serial(asdict(held.before)),serial(asdict(held.projection))),'changed original projection')
            if row['state']=='ACKNOWLEDGED':require(row['save_digest']==save,'conflicting durable acknowledgement');return 'ACKNOWLEDGED'
            try:tx.execute("UPDATE fifty_xp_projection SET state='ACKNOWLEDGED',save_digest=? WHERE claim=? AND state='HELD'",(save,held.claim))
            except sqlite3.IntegrityError as e:raise Conflict('native profile save proof already consumed') from e
        return 'ACKNOWLEDGED'
