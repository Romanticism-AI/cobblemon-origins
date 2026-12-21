"""Inactive durable encounter reference. Never grants Minecraft items directly.

Fixture construction is only for offline tests. Adapter code and activation
are deliberately not shipped. A native verifier must mint trusted evidence
out-of-process; none of the classes in this file authenticate game traffic.
"""
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
import hashlib
import json
import sqlite3
import uuid

if __package__:
    from .ownership_gate import NATIVE_RETURN_WINDOW, OWNERSHIP_SCHEMA, SHARED_FACTION_POLICY
else:
    from ownership_gate import NATIVE_RETURN_WINDOW, OWNERSHIP_SCHEMA, SHARED_FACTION_POLICY

PHASES=('prepare','test','combine','guardian','return')
SOURCES=('server-spatial','server-mechanic','server-mechanic','native-victory','server-spatial')

REALMS=frozenset(('articuno','zapdos','moltres'))
LEVELS=(3,6,10)
DUNGEON_FIELDS=frozenset((
    'id','name','realm','level','entry','source','stages','room','guardian','egg',
    'admission','rewardPolicy','activation','neverGate','lockouts',
))
ADMISSION_FIELDS=frozenset((
    'power','minimumLevel','profession','partyMinimum','scope',
    'previousMilestone','previousMilestonePolicy',
))
PREVIOUS_CLEAR='proposed_quest_unlock_only_after_native_level_and_clear_proof'


def validated_milestones(document):
    """Reject any payment/inventory prerequisite, not silently ignore it.

    The mandatory chain may depend on level, realm, roster and a same-world
    qualified previous clear. Profession and item data belong to optional
    content, and a reward policy is separate from entrance.
    """
    if (not isinstance(document,dict)
            or set(document)!={'schema','activation','build','dungeons','run','authorshipBaseline','scope'}
            or document['schema']!='origins/encounters/1' or document['activation'] is not False
            or not isinstance(document['build'],str) or not document['build'].strip()
            or not isinstance(document['dungeons'],list)):
        raise ValueError('expected inactive ORIGINS milestone catalog')
    rules=document['run']
    if (not isinstance(rules,dict)
            or set(rules)!={'phaseOrder','spatialAuthority','nativeAuthority','locking','alpha','safeExit'}
            or rules['phaseOrder']!=list(PHASES)):
        raise ValueError('expected exact descriptive run contract')
    entries={}; checkpoints={}
    for dungeon in document['dungeons']:
        if not isinstance(dungeon,dict) or set(dungeon)!=DUNGEON_FIELDS:
            raise ValueError('unexpected milestone field; external admission costs not permitted')
        ident=dungeon['id'];realm=dungeon['realm'];level=dungeon['level'];m=dungeon['admission']
        if (not isinstance(ident,str) or not ident or ident in entries
                or not isinstance(realm,str) or realm not in REALMS
                or type(level) is not int or level not in LEVELS or (realm,level) in checkpoints
                or dungeon['activation'] is not False or dungeon['rewardPolicy'] is not None):
            raise ValueError('invalid dormant milestone identity or reward contract')
        if (not isinstance(m,dict) or set(m)!=ADMISSION_FIELDS
                or m['power']!='verified_character_level' or m['profession']!='optional_nonblocking'
                or m['scope']!='frozen_roster'
                or type(m['minimumLevel']) is not int or m['minimumLevel']!=level
                or type(m['partyMinimum']) is not int or m['partyMinimum']!=(2 if level==10 else 1)):
            raise ValueError(f'{ident}: admission may not require gear, drops, currency or a profession')
        checkpoints[realm,level]=ident
        entries[ident]=dungeon
    if set(checkpoints)!={(realm,level) for realm in REALMS for level in LEVELS}:
        raise ValueError('expected all three authored progression chains')
    for (realm,level),ident in checkpoints.items():
        m=entries[ident]['admission']
        index=LEVELS.index(level)
        previous=checkpoints[realm,LEVELS[index-1]] if index else None
        if (m['previousMilestone']!=previous
                or m['previousMilestonePolicy']!=(PREVIOUS_CLEAR if index else 'not_required')):
            raise ValueError(f'{ident}: admission must preserve the previous milestone in its own realm')
    return deepcopy(entries)


def _unique_fields(pairs):
    value={}
    for key,item in pairs:
        if key in value:raise ValueError('duplicate key in milestone catalog: '+key)
        value[key]=item
    return value

@dataclass(frozen=True)
class Participant:
    player: str
    level: int
    realm: str

@dataclass(frozen=True)
class Proof:
    event_id: str
    encounter_id: str
    actor: str
    phase: str
    source: str
    observed_at: int
    guardian_entity: str=''
    participants: tuple=()

@dataclass(frozen=True)
class WorkerLease:
    """One private fixture dispatch attempt, distinct from its stable entitlement."""
    receipt:str
    run:str
    player:str
    policy:str
    token:str

    @property
    def payload(self):
        """Stable sink idempotency key and owner; token fences commits only."""
        return (self.receipt,self.run,self.player,self.policy)


SCHEMA="""
CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY, dungeon TEXT NOT NULL, world TEXT NOT NULL,
  stage INTEGER NOT NULL DEFAULT 0, status TEXT NOT NULL DEFAULT 'running', expires INTEGER NOT NULL, started INTEGER NOT NULL, observed INTEGER NOT NULL,
  native_entity TEXT UNIQUE, native_bound_at INTEGER, native_bound_size INTEGER, return_opened_at INTEGER, victory_event TEXT UNIQUE, policy TEXT);
CREATE TABLE IF NOT EXISTS roster(run TEXT, player TEXT, present INTEGER NOT NULL DEFAULT 1,
  qualified INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(run,player));
CREATE TABLE IF NOT EXISTS strict_party_attempts(
  run TEXT PRIMARY KEY, expected_size INTEGER NOT NULL CHECK(expected_size>=2)
);
CREATE UNIQUE INDEX IF NOT EXISTS one_seat ON roster(player) WHERE present=1;
CREATE TABLE IF NOT EXISTS proofs(id TEXT PRIMARY KEY, run TEXT, digest TEXT);
CREATE TABLE IF NOT EXISTS return_witness(
  run TEXT NOT NULL, player TEXT NOT NULL, event TEXT NOT NULL UNIQUE, observed INTEGER NOT NULL,
  settled INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(run,player));
CREATE TABLE IF NOT EXISTS milestone_clears(
  world TEXT NOT NULL, dungeon TEXT NOT NULL, player TEXT NOT NULL, run TEXT NOT NULL,
  native_victory TEXT NOT NULL, return_event TEXT NOT NULL, completed_at INTEGER NOT NULL,
  PRIMARY KEY(world,dungeon,player));
CREATE TABLE IF NOT EXISTS outbox(id TEXT PRIMARY KEY, run TEXT, player TEXT, policy TEXT,
  delivery TEXT, lease_until INTEGER, dispatch_order INTEGER, claimed_at INTEGER, lease_token TEXT);
"""

# Both symbolic dispatch paths must read the same durable chain. An
# outbox row by itself is not an entitlement to a player grant.
REWARD_JOINS=(
    'FROM outbox o JOIN runs r ON r.id=o.run AND r.policy=o.policy '
    'JOIN proofs v ON v.id=r.victory_event AND v.run=r.id '
    'JOIN roster k ON k.run=r.id AND k.player=o.player AND k.qualified=1 '
    'JOIN return_witness w ON w.run=r.id AND w.player=o.player AND w.settled=1 '
    'JOIN proofs p ON p.id=w.event AND p.run=w.run '
    'LEFT JOIN egg_seals e ON e.run=r.id AND e.sealed=1 AND e.native_victory=r.victory_event '
    'LEFT JOIN egg_witness h ON h.run=e.run AND h.player=o.player '
)
REWARD_CHAIN=(
    f"r.status='complete' AND {NATIVE_RETURN_WINDOW}"
    'AND w.observed BETWEEN r.return_opened_at AND r.observed AND w.event<>r.victory_event '
    'AND ((a.egg=0 AND r.stage=4) OR (a.egg=1 AND r.stage=5 AND h.player IS NOT NULL '
    'AND e.event NOT IN (r.victory_event,w.event) '
    'AND EXISTS(SELECT 1 FROM proofs q WHERE q.id=e.event AND q.run=r.id))) '
)


# A milestone index is not proof by itself. Use the same durable lineage
# at admission and when deciding whether freshly earned evidence may replace
# a broken legacy clear. Keep valid earlier clears and their exact witnesses.
MILESTONE_LINKS=(
    'FROM runs r JOIN roster k ON k.run=r.id AND k.player=c.player AND k.qualified=1 '
    'JOIN proofs v ON v.id=r.victory_event AND v.run=r.id '
    'JOIN return_witness w ON w.run=r.id AND w.player=c.player AND w.settled=1 '
    'JOIN proofs p ON p.id=w.event AND p.run=w.run '
    "WHERE r.id=c.run AND r.world=c.world AND r.dungeon=c.dungeon AND r.status='complete' "
    'AND r.victory_event=c.native_victory AND w.event=c.return_event AND w.observed=c.completed_at '
    f'AND w.event<>r.victory_event AND {NATIVE_RETURN_WINDOW}'
    'AND w.observed BETWEEN r.return_opened_at AND r.observed '
)


def milestone_links(egg):
    # Upsert and later use must agree on terminal stage. An otherwise
    # attributable but incomplete or damaged old stage cannot remain a
    # forever-blocking index after the player genuinely clears again.
    if not egg:return MILESTONE_LINKS+'AND r.stage=4 '
    return MILESTONE_LINKS+(
        'AND r.stage=5 AND EXISTS(SELECT 1 FROM egg_seals e '
        'JOIN egg_witness h ON h.run=e.run AND h.player=c.player '
        'JOIN proofs q ON q.id=e.event AND q.run=e.run '
        'WHERE e.run=r.id AND e.sealed=1 AND e.native_victory=r.victory_event '
        'AND e.event NOT IN (r.victory_event,w.event)) '
    )


class Scheduler:
    def __init__(self, path, catalog, *, fixture=False):
        self.entries=validated_milestones(catalog)
        self.db=sqlite3.connect(path, timeout=10)
        self.db.execute('PRAGMA journal_mode=WAL')
        self.db.executescript(SCHEMA+OWNERSHIP_SCHEMA)
        with self.db:
            self._begin()
            run_columns={row[1] for row in self.db.execute('PRAGMA table_info(runs)')}
            if 'native_bound_at' not in run_columns:
                # Do not infer old binding times from unrelated room actions.
                self.db.execute('ALTER TABLE runs ADD COLUMN native_bound_at INTEGER')
            if 'native_bound_size' not in run_columns:
                # An old in-flight guardian cannot prove it began as solo.
                self.db.execute('ALTER TABLE runs ADD COLUMN native_bound_size INTEGER')
            if 'return_opened_at' not in run_columns:
                self.db.execute('ALTER TABLE runs ADD COLUMN return_opened_at INTEGER')
            columns={row[1] for row in self.db.execute('PRAGMA table_info(outbox)')}
            if 'dispatch_order' not in columns:
                self.db.execute('ALTER TABLE outbox ADD COLUMN dispatch_order INTEGER')
                # Preserve exact pending receipts and any outstanding leases.
                self.db.execute('UPDATE outbox SET dispatch_order=rowid WHERE delivery IS NULL')
            if 'claimed_at' not in columns:
                # Preserve old IDs, acknowledgments and lease deadlines,
                # but never infer when a legacy attempt acquired a lease.
                self.db.execute('ALTER TABLE outbox ADD COLUMN claimed_at INTEGER')
            if 'lease_token' not in columns:
                # A legacy in-flight attempt keeps its deadline but cannot
                # be acknowledged by inventing a new token for that worker.
                self.db.execute('ALTER TABLE outbox ADD COLUMN lease_token TEXT')
            self.db.execute('CREATE UNIQUE INDEX IF NOT EXISTS one_outbox_dispatch_order '
                            'ON outbox(dispatch_order) WHERE dispatch_order IS NOT NULL')
        self.fixture=fixture

    def close(self):
        self.db.close()

    def _gate(self):
        if not self.fixture:
            raise PermissionError('native engagement, levels and authority not integrated')

    def _begin(self):
        # Serialize final receipts with lifetime transitions and worker retries.
        self.db.execute('BEGIN IMMEDIATE')

    def _end(self,run,status):
        self.db.execute('UPDATE runs SET status=? WHERE id=?',(status,run))
        self.db.execute('UPDATE roster SET present=0 WHERE run=?',(run,))

    def _strict_viable(self,run):
        row=self.db.execute('SELECT expected_size FROM strict_party_attempts WHERE run=?',(run,)).fetchone()
        if row is None:return True
        total,live=self.db.execute('SELECT count(*),coalesce(sum(present=1),0) FROM roster WHERE run=?',(run,)).fetchone()
        if total!=row[0]:return False
        if live==total:return True
        # The surveyed duo controller frees an individual seat only after
        # that seat proves its own dry return. Preserve those real witnesses,
        # never treat a departed fighter as a present actor or a new solo.
        if row[0]!=2 or live!=1:return False
        state=self.db.execute(
            f"SELECT r.dungeon,r.stage,r.victory_event FROM runs r JOIN proofs v ON v.id=r.victory_event AND v.run=r.id "
            f"WHERE r.id=? AND r.status='running' AND r.native_bound_size=2 AND {NATIVE_RETURN_WINDOW}",
            (run,)).fetchone()
        if not state:return False
        needs_egg=self.entries[state[0]]['egg']
        if state[1]!=(5 if needs_egg else 4):return False
        egg_event=None
        if needs_egg:
            # The original strict pair may leave separately only after its
            # own independently proven egg ritual, not after victory alone.
            egg=self.db.execute(
                'SELECT e.event FROM egg_seals e JOIN proofs p ON p.id=e.event AND p.run=e.run '
                'WHERE e.run=? AND e.sealed=0 AND e.native_victory=? AND e.event<>e.native_victory',
                (run,state[2])).fetchone()
            if egg is None:return False
            egg_event=egg[0]
            members={p for p, in self.db.execute('SELECT player FROM egg_witness WHERE run=?',(run,))}
            roster={p for p, in self.db.execute('SELECT player FROM roster WHERE run=?',(run,))}
            if members!=roster:return False
        qualified,=self.db.execute('SELECT count(*) FROM roster WHERE run=? AND qualified=1',(run,)).fetchone()
        if qualified!=total:return False
        returned,=self.db.execute(
            'SELECT count(*) FROM roster k JOIN runs r ON r.id=k.run '
            'JOIN return_witness w ON w.run=k.run AND w.player=k.player AND w.settled=0 '
            'JOIN proofs p ON p.id=w.event AND p.run=w.run '
            'WHERE k.run=? AND k.present=0 AND w.event<>r.victory_event '
            'AND (? IS NULL OR w.event<>?) AND w.observed BETWEEN r.return_opened_at AND r.observed',
            (run,egg_event,egg_event)).fetchone()
        return returned==total-live

    def _expire(self,world,now,*,run=None):
        # Independent saved clocks cannot sweep a different world.
        # A particular callback also cannot expire another run in its world.
        query="SELECT id FROM runs WHERE status='running' AND world=? AND expires<=?"
        args=(world,now)
        if run is not None:
            query+=" AND id=?"
            args+=(run,)
        for (expired,) in self.db.execute(query,args).fetchall():
            self._end(expired,'expired')

    def open(self,dungeon,world,party,now,expires,approved_policy=None):
        self._gate()
        with self.db:
            self._begin();self._expire(world,now)
            return self._open_locked(dungeon,world,party,now,expires,approved_policy)

    def _open_locked(self,dungeon,world,party,now,expires,approved_policy=None,*,run_id=None):
        self._gate()
        if not self.db.in_transaction:raise RuntimeError('require owning transaction')
        d=self.entries[dungeon];m=d['admission']
        if not world or expires<=now or not party or len({p.player for p in party})!=len(party):
            raise ValueError('bad attempt')
        if len(party)<m['partyMinimum'] or any(
                p.realm!=d['realm'] or type(p.level) is not int or not m['minimumLevel']<=p.level<=10
                for p in party):
            raise PermissionError('not eligible')
        previous=m['previousMilestone']
        if previous is not None:
            prerequisite=self.entries.get(previous)
            if (not prerequisite or prerequisite['realm']!=d['realm']
                    or prerequisite['level']>=d['level']
                    or m['previousMilestonePolicy']!=PREVIOUS_CLEAR):
                raise PermissionError('invalid prerequisite contract')
            for participant in party:
                if not self.db.execute(
                    'SELECT 1 FROM milestone_clears c '
                    'WHERE c.world=? AND c.dungeon=? AND c.player=? AND c.completed_at<=? '
                    'AND EXISTS(SELECT 1 '+milestone_links(prerequisite['egg'])+'AND r.observed<=?)',
                    (world,previous,participant.player,now,now),
                ).fetchone():
                    raise PermissionError('all enrolled players require the previous milestone clear')
        # A policy token is only representable in fixture tests. Do not
        # dispatch live without an approved policy registry + native evidence.
        encounter_id=uuid.uuid4().hex if run_id is None else run_id
        if not isinstance(encounter_id,str) or len(encounter_id)!=32 or uuid.UUID(hex=encounter_id).hex!=encounter_id:
            raise ValueError("noncanonical encounter id")
        self.db.execute('INSERT INTO runs(id,dungeon,world,expires,policy,started,observed) VALUES(?,?,?,?,?,?,?)',
                        (encounter_id,dungeon,world,expires,approved_policy,now,now))
        self.db.executemany('INSERT INTO roster(run,player) VALUES(?,?)',
                            ((encounter_id,p.player) for p in party))
        return encounter_id

    def bind_native_entity(self,run,entity,world,now):
        self._gate()
        if not entity:raise ValueError('entity required')
        with self.db:
            self._begin();self._expire(world,now,run=run)
            if not self._strict_viable(run):return False
            cur=self.db.execute(
                "UPDATE runs SET native_entity=?,native_bound_at=?,native_bound_size="
                "(SELECT count(*) FROM roster WHERE run=runs.id AND present=1) "
                "WHERE id=? AND world=? AND stage=3 AND status='running' "
                "AND native_entity IS NULL AND observed<=? "
                "AND NOT EXISTS(SELECT 1 FROM runs WHERE native_entity=?)",
                (entity,now,run,world,now,entity),
            )
            return cur.rowcount==1

    def record(self,p,world,now):
        self._gate()
        with self.db:
            self._begin()
            return self._record_locked(p,world,now)

    def _record_locked(self,p,world,now):
        """Apply a fixture proof while the caller owns this connection's write transaction."""
        self._gate()
        if not self.db.in_transaction:raise RuntimeError('require owning transaction')
        if not p.event_id or p.observed_at>now:
            return 'rejected'
        digest=hashlib.sha256(repr(p).encode()).hexdigest()
        self._expire(world,now,run=p.encounter_id)
        old=self.db.execute('SELECT p.run,p.digest,r.world FROM proofs p JOIN runs r ON r.id=p.run '
                            'WHERE p.id=?',(p.event_id,)).fetchone()
        if old:
            if old[2]!=world:return 'rejected'
            return 'repeat' if old[:2]==(p.encounter_id,digest) else 'conflict'
        run=self.db.execute('SELECT dungeon,stage,world,status,native_entity,native_bound_at,return_opened_at,policy,started,observed,native_bound_size FROM runs WHERE id=?',(p.encounter_id,)).fetchone()
        if not run or run[3]!='running' or run[2]!=world:
            return 'rejected'
        if not self._strict_viable(p.encounter_id):
            self._end(p.encounter_id,'abandoned')
            return 'rejected'
        dungeon,stage,_,_,native,bound_at,opened_at,policy,started,observed,bound_size=run
        if p.observed_at<started or (p.phase!='return' and p.observed_at<observed):return 'rejected'
        phases=(*PHASES[:-1],'egg','return') if self.entries[dungeon]['egg'] else PHASES
        sources=(*SOURCES[:-1],'server-ritual','server-spatial') if self.entries[dungeon]['egg'] else SOURCES
        roster={k for (k,) in self.db.execute('SELECT player FROM roster WHERE run=? AND present=1',(p.encounter_id,))}
        if p.actor not in roster or p.phase!=phases[stage] or p.source!=sources[stage]:
            return 'rejected'
        # No group credit for a spectator, absent player, or cross-instance
        # victory. The adapter must independently verify active contribution.
        if p.phase=='guardian':
            if (not native or native!=p.guardian_entity or bound_at is None or p.observed_at<bound_at
                    or (len(roster)==1 and bound_size!=1)
                    or p.actor not in p.participants
                    or set(p.participants)-roster
                    or (set(p.participants)!=roster and self.db.execute(
                        'SELECT 1 FROM strict_party_attempts WHERE run=?',(p.encounter_id,)).fetchone())
                    or len(set(p.participants))<self.entries[dungeon]['admission']['partyMinimum']):
                return 'rejected'
            self.db.execute('UPDATE runs SET victory_event=? WHERE id=?',(p.event_id,p.encounter_id))
            self.db.executemany('UPDATE roster SET qualified=1 WHERE run=? AND player=?',
                                ((p.encounter_id,player) for player in set(p.participants)))
        if p.phase=='egg':
            eligible=self._present_fighters(p.encounter_id)
            if (p.actor not in p.participants or set(p.participants)-eligible or len(set(p.participants))<2):return 'rejected'
            victory=self.db.execute('SELECT victory_event FROM runs WHERE id=?',(p.encounter_id,)).fetchone()[0]
            if not victory:return 'rejected'
            self.db.execute('INSERT INTO egg_seals(run,event,native_victory) VALUES(?,?,?)',
                            (p.encounter_id,p.event_id,victory))
            self.db.executemany('INSERT INTO egg_witness VALUES(?,?)',
                                ((p.encounter_id,player) for player in set(p.participants)))
        if p.phase=='return':
            # Personal proofs can arrive in either order. Use the shared
            # gate-opening event, not the last other member's return, as
            # the minimum. A migrated run never guesses an earlier gate.
            return_floor=observed if opened_at is None else opened_at
            if p.observed_at<return_floor:return 'rejected'
            qualified=self._return_roster(p.encounter_id,dungeon)
            if p.actor not in qualified:return 'rejected'
            # A personal return does not close the frozen run for the others.
            inserted=self.db.execute('INSERT INTO return_witness(run,player,event,observed) VALUES(?,?,?,?) '
                                     'ON CONFLICT(run,player) DO NOTHING',
                                     (p.encounter_id,p.actor,p.event_id,p.observed_at))
            if inserted.rowcount!=1:return 'rejected'
            self.db.execute('UPDATE runs SET observed=max(observed,?),return_opened_at=coalesce(return_opened_at,?) '
                            'WHERE id=?',(p.observed_at,return_floor,p.encounter_id))
            self.db.execute('INSERT INTO proofs VALUES(?,?,?)',(p.event_id,p.encounter_id,digest))
            return ('complete' if self._settle_returns(p.encounter_id,dungeon,world,policy,p.observed_at)
                    else 'return-witnessed')
        else:
            next_open=p.observed_at if phases[stage+1]=='return' else None
            self.db.execute('UPDATE runs SET stage=stage+1,observed=?,return_opened_at=? WHERE id=?',
                            (p.observed_at,next_open,p.encounter_id))
        self.db.execute('INSERT INTO proofs VALUES(?,?,?)',(p.event_id,p.encounter_id,digest))
        return 'advanced'

    def _present_fighters(self,run):
        return {player for (player,) in self.db.execute(
            'SELECT player FROM roster WHERE run=? AND present=1 AND qualified=1',(run,))}

    def _return_roster(self,run,dungeon):
        # A member who physically returned may sign off before the other
        # members arrive. Keep their already accepted personal witness,
        # not their connection. Orphan/cross-run witness rows cannot retain
        # a departed member, and prior combat/egg qualification still applies.
        qualified={player for (player,) in self.db.execute(
            'SELECT r.player FROM roster r WHERE r.run=? AND r.qualified=1 AND '
            '(r.present=1 OR EXISTS(SELECT 1 FROM return_witness w JOIN proofs p '
            'ON p.id=w.event AND p.run=w.run WHERE w.run=r.run AND w.player=r.player))',
            (run,))}
        if self.entries[dungeon]['egg']:
            qualified.intersection_update(player for (player,) in self.db.execute(
                'SELECT player FROM egg_witness WHERE run=?',(run,)))
        return qualified if len(qualified)>=self.entries[dungeon]['admission']['partyMinimum'] else set()

    def _settle_returns(self,run,dungeon,world,policy,at):
        qualified=self._return_roster(run,dungeon)
        if not qualified:return False
        returned={player:(event,observed) for player,event,observed in self.db.execute(
            'SELECT w.player,w.event,w.observed FROM return_witness w JOIN proofs p '
            'ON p.id=w.event AND p.run=w.run WHERE w.run=?',(run,))}
        if qualified-returned.keys():return False
        victory=self.db.execute('SELECT victory_event FROM runs WHERE id=?',(run,)).fetchone()[0]
        if not victory:return False
        self.db.executemany('UPDATE return_witness SET settled=1 WHERE run=? AND player=?',
                            ((run,player) for player in sorted(qualified)))
        if self.entries[dungeon]['egg']:
            self.db.execute('UPDATE egg_seals SET sealed=1 WHERE run=?',(run,))
        # Replace pre-witness records only after fresh, attributable proof.
        self.db.executemany(
            'INSERT INTO milestone_clears AS c VALUES(?,?,?,?,?,?,?) '
            'ON CONFLICT(world,dungeon,player) DO UPDATE SET '
            'run=excluded.run,native_victory=excluded.native_victory,'
            'return_event=excluded.return_event,completed_at=excluded.completed_at '
            'WHERE NOT EXISTS(SELECT 1 '+milestone_links(self.entries[dungeon]['egg'])+')',
            ((world,dungeon,player,run,victory,*returned[player]) for player in sorted(qualified)),
        )
        if policy and policy!=SHARED_FACTION_POLICY:
            for player in sorted(qualified):
                key=hashlib.sha256((run+'\0'+player).encode()).hexdigest()
                self.db.execute('INSERT OR IGNORE INTO outbox(id,run,player,policy,dispatch_order) VALUES(?,?,?,?,?)',
                                (key,run,player,policy,self._next_dispatch()))
        self.db.execute('UPDATE runs SET observed=max(observed,?) WHERE id=?',(at,run))
        self._end(run,'complete')
        return True

    def leave(self,run,player,now):
        self._gate()
        with self.db:
            self._begin()
            return self._leave_locked(run,player,now)

    def _leave_locked(self,run,player,now):
        self._gate()
        if not self.db.in_transaction:raise RuntimeError('require owning transaction')
        # Disconnect has no caller-selected world. Derive it from
        # the exact currently enrolled seat, never an unrelated row.
        scope=self.db.execute(
            "SELECT r.world FROM runs r JOIN roster k ON k.run=r.id AND k.player=? AND k.present=1 "
            "WHERE r.id=? AND r.status='running'",(player,run)).fetchone()
        if scope is None:return 'unblocked'
        self._expire(scope[0],now,run=run)
        state=self.db.execute("SELECT dungeon,world,policy,stage,max(observed,coalesce(native_bound_at,observed)),native_entity,native_bound_size FROM runs "
                              "WHERE id=? AND status='running'",(run,)).fetchone()
        if state:
            dungeon,world,policy,stage,observed,native,bound_size=state
            if now<observed:return 'rejected'
            removed=self.db.execute('UPDATE roster SET present=0 WHERE run=? AND player=? AND present=1',(run,player))
            if removed.rowcount==1:
                # The reserved duo cannot be downgraded to a regular
                # solo Lv3 clear when a member disconnects.
                if not self._strict_viable(run):
                    self._end(run,'abandoned')
                    return 'unblocked'
                left=self.db.execute('SELECT count(*) FROM roster WHERE run=? AND present=1',(run,)).fetchone()[0]
                minimum=self.entries[dungeon]['admission']['partyMinimum']
                needs_egg=self.entries[dungeon]['egg']
                return_stage=5 if needs_egg else 4
                if stage==3 and native is not None and left==1 and bound_size!=1:
                    # The last member must face a fresh singleton
                    # specimen, not finish one bound to a group.
                    self._end(run,'abandoned')
                elif stage==return_stage:
                    # The final cohort includes previous independent
                    # return proofs, not all remaining online players.
                    if self._return_roster(run,dungeon):
                        self._settle_returns(run,dungeon,world,policy,now)
                    else:
                        self._end(run,'abandoned')
                elif left<minimum:
                    self._end(run,'abandoned')
                elif needs_egg and stage==4 and len(self._present_fighters(run))<max(2,minimum):
                    self._end(run,'abandoned')
        return 'unblocked'

    def _next_dispatch(self):
        current=self.db.execute('SELECT max(dispatch_order) FROM outbox').fetchone()[0] or 0
        if current>=2**63-1:
            raise OverflowError('private dungeon dispatch queue exhausted')
        return current+1

    def _checked_reward(self,selection,condition,args):
        rows=tuple((d,int(cfg['egg'])) for d,cfg in sorted(self.entries.items()))
        allowed=','.join('(?,?)' for _ in rows)
        catalog_args=tuple(t for row in rows for t in row)
        return self.db.execute(
            f'WITH allowed(dungeon,egg) AS (VALUES {allowed}) SELECT {selection} '
            f'{REWARD_JOINS} JOIN allowed a ON a.dungeon=r.dungeon '
            f'WHERE {REWARD_CHAIN} AND {condition}',(*catalog_args,*args))

    def claim(self,now,lease):
        self._gate()
        if type(now) is not int or type(lease) is not int or not 0<=now<lease<2**63:
            raise ValueError('expected nonnegative worker time and future lease end')
        with self.db:
            self._begin()
            row=self._checked_reward('o.id,o.run,o.player,o.policy',
                'r.observed<=? AND o.delivery IS NULL AND o.dispatch_order IS NOT NULL '
                'AND coalesce(o.lease_until,0)<=? ORDER BY o.dispatch_order LIMIT 1',(now,now)).fetchone()
            if row is None:return None
            # Rotate the queue and give this particular worker its own
            # durable attempt token. The reward receipt ID remains fixed.
            token=uuid.uuid4().hex
            self.db.execute('UPDATE outbox SET claimed_at=?,lease_until=?,dispatch_order=?,lease_token=? WHERE id=?',
                            (now,lease,self._next_dispatch(),token,row[0]))
            return WorkerLease(*row,token)

    def acknowledge(self,claim,delivery,*,now=None):
        self._gate()
        if not delivery:raise ValueError('idempotent sink receipt required')
        exact=isinstance(claim,WorkerLease)
        receipt=claim.receipt if exact else claim
        with self.db:
            self._begin()
            p=self.db.execute('SELECT delivery FROM outbox WHERE id=?',(receipt,)).fetchone()
            if not p:return False
            # Delivered historic IDs remain readable and never change,
            # even if they predate lease fencing.
            if p[0] is not None:return p[0]==delivery
            if not exact or type(now) is not int or not 0<=now<2**63:return False
            eligible=self._checked_reward(
                'o.id','o.id=? AND o.run=? AND o.player=? AND o.policy=? AND o.lease_token=? '
                'AND o.delivery IS NULL AND o.dispatch_order IS NOT NULL '
                'AND o.claimed_at>=r.observed AND o.claimed_at<=? AND o.lease_until>? ',
                (*claim.payload,claim.token,now,now)).fetchone()
            if not eligible:return False
            changed=self.db.execute('UPDATE outbox SET delivery=?,dispatch_order=NULL,lease_until=NULL,claimed_at=NULL,lease_token=NULL '
                                    'WHERE id=? AND lease_token=?',(delivery,receipt,claim.token))
            return changed.rowcount==1

def catalog():
    document=json.loads(Path(__file__).with_name('milestones.json').read_text(),object_pairs_hook=_unique_fields)
    validated_milestones(document)
    return document
