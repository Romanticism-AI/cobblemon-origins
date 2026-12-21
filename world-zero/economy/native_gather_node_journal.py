"""Current Frostpine/Blackglass shared three-hit native gather coordinator, OFF."""
from dataclasses import dataclass,asdict,replace
from pathlib import Path
from contextlib import contextmanager
import sqlite3,os,json
from hashlib import md5
from uuid import UUID
import field_gather_wear as g
import field_use_native_cas as x
import workshop_native_cas as w
from field_use_native_journal import snap,canonical
from iceglass_commercial_miner import need,uid,integer,stable
SCHEMA='origins/current-native-gather-node/2/31db'
@dataclass(frozen=True)
class Hit:
    event:str;owner:str;world:str;session:str;stage:str;site:str;marker:str;serial:str;tick:int;source_sha:str;native_direct:bool;authenticated:bool;loaded:bool;grounded:bool
    origin:int=1;leave_count:int=0
@dataclass(frozen=True)
class Intent:
    hit:Hit;grade:int;slot:int;before:x.Snapshot;after:x.Snapshot;before_due:int;after_due:int
def encode(p):return canonical(asdict(p))
def decode(raw):
    d=json.loads(raw);return Intent(Hit(**d['hit']),d['grade'],d['slot'],snap(d['before']),snap(d['after']),d['before_due'],d['after_due'])
def native_event_id(stage,owner,marker,site,tick):return str(UUID(bytes=md5(f"origins/current-native-gather/1/{stage}/{owner}/{marker}/{site}/{tick}".encode("ascii")).digest(),version=3))
class Journal:
    def __init__(self,path,world,book,*,create=False):
        need(uid(world) and type(book) is g.Book,'exact current shared gathering book')
        self.book=book;self.world=world;path=Path(path).absolute();need(not path.is_symlink(),'no node ledger symlink')
        if create:fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
        need(path.is_file() and path.stat().st_nlink==1,'private exact native gather ledger')
        self.db=sqlite3.connect(path.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5)
        try:
            self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=EXTRA')
            if create:
                with self.tx():
                    self.db.execute('CREATE TABLE meta(schema TEXT,world TEXT,stage TEXT,last_tick INTEGER)');self.db.execute('INSERT INTO meta VALUES(?,?,?,0)',(SCHEMA,world,w.SHELF_GEOMETRY))
                    self.db.execute('CREATE TABLE nodes(site TEXT PRIMARY KEY,due INTEGER,owner TEXT,session TEXT,serial TEXT,marker TEXT,hits INTEGER,last INTEGER,grade INTEGER,origin INTEGER,leave_count INTEGER)')
                    self.db.executemany('INSERT INTO nodes VALUES(?,0,NULL,NULL,NULL,NULL,0,0,1,0,0)',[(k,) for k in book.sites])
                    self.db.execute('CREATE TABLE events(event TEXT PRIMARY KEY,owner TEXT,tick INTEGER)');self.db.execute('CREATE TABLE cadence(owner TEXT,wear TEXT,next INTEGER,PRIMARY KEY(owner,wear))')
                    self.db.execute('CREATE TABLE orders(nonce TEXT PRIMARY KEY,site TEXT,owner TEXT,stage TEXT,payload TEXT)');self.db.execute('CREATE UNIQUE INDEX active_site ON orders(site) WHERE stage!="COMMITTED"')
                fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
                try:os.fsync(fd)
                finally:os.close(fd)
            need(self.db.execute('SELECT schema,world,stage FROM meta').fetchall()==[(SCHEMA,world,w.SHELF_GEOMETRY)],'foreign gather stage')
        except BaseException:self.db.close();raise
    @contextmanager
    def tx(self):
        self.db.execute('BEGIN IMMEDIATE')
        try:yield;self.db.execute('COMMIT')
        except BaseException:self.db.execute('ROLLBACK');raise
    def close(self):self.db.close()
    def submit(self,host,owner,event):
        # Host observer independently resolves the accepted actual native attack; never raw client hit claims.
        hit=stable(host.native_hit,owner,event)
        need(type(hit) is Hit and hit.owner==owner and hit.event==event and hit.world==self.world and hit.stage==w.SHELF_GEOMETRY and all(uid(v) for v in (event,owner,hit.session,hit.marker,hit.serial)) and integer(hit.tick,0,2**63-701) and all(v is True for v in (hit.native_direct,hit.authenticated,hit.loaded,hit.grounded)),'exact current accepted native attack required')
        site=self.book.sites.get(hit.site);need(site is not None and integer(hit.origin,1,2) and integer(hit.leave_count,0,2147483000) and (site.material=='stormfern_fiber' or (hit.origin,hit.leave_count)==(1,0)) and site.source_sha==hit.source_sha and hit.event==native_event_id(hit.stage,owner,hit.marker,hit.site,hit.tick),'foreign native node source or event identity')
        s=stable(host.snapshot,owner);need(type(s) is x.Snapshot and s.stage==hit.stage and (s.inventory.owner,s.inventory.world,s.inventory.session)==(owner,self.world,hit.session),'exact native gathering inventory/session')
        tools=[t for t in s.wear if t.key==site.wear_key and t.serial==hit.serial and t.owner==owner and t.world==self.world]
        need(len(tools)==1 and tools[0].uses>=3 and s.inventory.cells[s.inventory.selected] is not None and s.inventory.cells[s.inventory.selected].native_unit_sha==tools[0].native_unit_sha and stable(host.verified_hit_scope,hit,s) is True,'native exact tool and witness authority required')
        with self.tx():
            need(self.db.execute('SELECT last_tick FROM meta').fetchone()[0]<=hit.tick,'backward native world clock')
            need(not self.db.execute('SELECT 1 FROM events WHERE event=?',(event,)).fetchone(),'native callback replay')
            need(not self.db.execute('SELECT 1 FROM orders WHERE stage!="COMMITTED" AND (site=? OR owner=?)',(hit.site,owner)).fetchone(),'pending native order retains shared fence')
            due,holder,session,serial,marker,count,last,quality,origin,leave=self.db.execute('SELECT due,owner,session,serial,marker,hits,last,grade,origin,leave_count FROM nodes WHERE site=?',(hit.site,)).fetchone()
            need(hit.tick>=due,'shared node recovering')
            cd=self.db.execute('SELECT next FROM cadence WHERE owner=? AND wear=?',(owner,site.wear_key)).fetchone();need(cd is None or hit.tick>=cd[0],'six tick native attack cadence')
            if holder is not None and hit.tick-last>=100:holder=None;count=0;quality=1
            if holder is not None:need((holder,session,serial,marker,origin,leave)==(owner,hit.session,hit.serial,hit.marker,hit.origin,hit.leave_count),'shared first-hit lease held by another native actor')
            else:holder,session,serial,marker,origin,leave=owner,hit.session,hit.serial,hit.marker,hit.origin,hit.leave_count
            if count and 8<=hit.tick-last<=14:quality+=1
            count+=1;need(count<=3 and 1<=quality<=3,'invalid native quality state')
            self.db.execute('INSERT INTO events VALUES(?,?,?)',(event,owner,hit.tick));self.db.execute('INSERT INTO cadence VALUES(?,?,?) ON CONFLICT(owner,wear) DO UPDATE SET next=excluded.next',(owner,site.wear_key,hit.tick+6));self.db.execute('UPDATE meta SET last_tick=?',(hit.tick,))
            if count<3:
                self.db.execute('UPDATE nodes SET owner=?,session=?,serial=?,marker=?,hits=?,last=?,grade=?,origin=?,leave_count=? WHERE site=?',(holder,session,serial,marker,count,hit.tick,quality,origin,leave,hit.site));return None
            cells=list(s.inventory.cells);native=g.material_digest(site.material,quality);eligible=[i for i,v in enumerate(cells[:36]) if site.material=='blackglass_copper' and v is not None and v.count<64 and (v.key,v.grade,v.native_unit_sha)==(site.material,quality,native)]
            slot=eligible[0] if eligible else next((i for i,v in enumerate(cells[:36]) if v is None),None);need(slot is not None,'exact native output capacity absent; no wear spent')
            old=cells[slot];cells[slot]=w.Cell(native,site.material,quality,self.book.field.book.catalog[site.material,quality],1 if old is None else old.count+1)
            t=tools[0];after=replace(s,inventory=replace(s.inventory,cells=tuple(cells)),wear=tuple(replace(v,uses=v.uses-3) if v==t else v for v in s.wear),revision=s.revision+1,last_nonce=event)
            p=Intent(hit,quality,slot,s,after,due,hit.tick+site.renew);self.db.execute('INSERT INTO orders VALUES(?,?,?,"PREPARED",?)',(event,hit.site,owner,encode(p)));return p
    def invoke(self,host,field_journal,nonce):
        with self.tx():
            row=self.db.execute('SELECT stage,payload FROM orders WHERE nonce=?',(nonce,)).fetchone();need(row is not None and row[0]=='PREPARED','native gather one attempt from PREPARED only');p=decode(row[1])
            need(stable(host.native_gather_commit_authorized,p) is True,'actual native gather writer absent')
            self.db.execute('UPDATE orders SET stage="STARTED" WHERE nonce=?',(nonce,))
        host.commit_gather_once(p);return self.recover(host,field_journal,nonce)
    def recover(self,host,field_journal,nonce):
        with self.tx():
            row=self.db.execute('SELECT stage,payload FROM orders WHERE nonce=?',(nonce,)).fetchone();need(row is not None and row[0] in ('STARTED','COMMITTED'),'no started native gather');p=decode(row[1])
            if row[0]=='COMMITTED':return p
        proof=stable(host.saved_gather,p);g.validate(self.book,proof)
        need(proof.nonce==nonce and proof.before==p.before and proof.after==p.after and proof.site==p.hit.site and proof.grade==p.grade and proof.slot==p.slot and proof.tick==p.hit.tick and proof.before_due==p.before_due and proof.after_due==p.after_due and (proof.origin,proof.leave_count)==(p.hit.origin,p.hit.leave_count),'exact saved shared native gather transition required')
        field_journal.record_native_gather(self.book,proof)
        with self.tx():
            row=self.db.execute('SELECT stage,payload FROM orders WHERE nonce=?',(nonce,)).fetchone();need(row[1]==encode(p),'native gathering payload changed')
            if row[0]=='COMMITTED':return p
            need(row[0]=='STARTED','native gathering stage changed')
            self.db.execute('UPDATE nodes SET due=?,owner=NULL,session=NULL,serial=NULL,marker=NULL,hits=0,last=0,grade=1,origin=0,leave_count=0 WHERE site=?',(p.after_due,p.hit.site));self.db.execute('UPDATE orders SET stage="COMMITTED" WHERE nonce=?',(nonce,))
        return p
