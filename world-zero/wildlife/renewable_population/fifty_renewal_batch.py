"""Explicit PvW renewal batching; no timer, actual native save/export required."""
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID
from cadence import require,_tick
from fifty_scope import FiftyPopulation
from saved_absence import SnapshotInput,KIND
@dataclass(frozen=True)
class Terminal:
    slot:str;generation:int;entity:str;pokemon:str;serial:str;terminal_tick:int
@dataclass(frozen=True)
class BatchItem:
    terminal:Terminal;saved_tick:int;snapshot:SnapshotInput
def pending(ledger,*,limit=50):
    require(type(ledger) is FiftyPopulation and type(limit) is int and 1<=limit<=50,'exact bounded fifty renewal view')
    with ledger._lock:
        ledger._stable()
        rows=ledger.db.execute("""SELECT s.slot,s.generation,s.entity,s.pokemon,s.terminal_serial,s.terminal_tick
          FROM slots s JOIN generations g ON g.slot=s.slot AND g.generation=s.generation
          WHERE s.state='TERMINAL' AND s.terminal_kind='NATIVE_PVW_DEFEAT' AND g.phase='TERMINAL'
          AND s.terminal_serial=g.terminal_serial AND s.terminal_tick=g.terminal_tick
          AND s.entity=g.entity AND s.pokemon=g.pokemon ORDER BY s.terminal_tick,s.slot LIMIT ?""",(limit,)).fetchall()
        return tuple(Terminal(*r) for r in rows)
def readiness(ledger):
    terms=pending(ledger)
    return {'pendingPvW':len(terms),'nativeFlushRequired':bool(terms),'independentStoppedExportRequired':bool(terms),
        'status':'WAIT_REAL_NATIVE_FLUSH_AND_SEALED_STOPPED_EXPORT' if terms else 'NO_ELIGIBLE_TERMINAL',
        'ordinaryAutosaveSufficient':False,'activation':False}
def apply(ledger,items):
    """Only supplied independently authenticated later actual flush/export proofs.
    Same immutable snapshot and saved tick; no fabricated timeout, unloading or
    ordinary autosave proof. Each exact generation retires once in its own
    durable transaction; a later failure never undoes earlier valid retirement."""
    require(type(ledger) is FiftyPopulation and type(items) is tuple and 1<=len(items)<=50 and all(type(x) is BatchItem for x in items),'exact bounded export batch')
    root=items[0].snapshot.root;saved=items[0].saved_tick;_tick(saved)
    require(type(root) is type(Path()) and all(type(i.snapshot) is SnapshotInput and i.snapshot.root==root and i.saved_tick==saved for i in items),'mixed stopped export batch')
    require(len({i.terminal.slot for i in items})==len(items),'duplicate generation batch')
    old={t.slot:t for t in pending(ledger)};result=[]
    for item in items:
        t=item.terminal
        require(old.get(t.slot)==t and t.terminal_tick<saved,'stale or nonterminal batch generation')
        with ledger._lock:
            ledger._stable();r=ledger._slot(ledger.db,t.slot)
            now=max(saved,ledger.db.execute('SELECT tick FROM clock WHERE id=1').fetchone()[0])
            expected=ledger._context(r,now,saved_tick=saved,reason='NATIVE_PVW_DEFEAT',terminal_serial=t.serial)
            require(ledger.authority.review(KIND,ledger.scope,expected,item.snapshot) is not None,'actual later native flush/export proof refused')
            due=ledger.confirm_saved_absence(t.slot,t.generation,UUID(hex=t.entity),UUID(hex=t.pokemon),now,saved,item.snapshot)
            result.append((t.slot,t.generation,due))
    return tuple(result)
