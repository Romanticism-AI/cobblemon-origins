"""Durable ordinary gear material receipt -> exact unique title and held paid profession XP.
No recipe mount, native signer, or inventory writer is installed by this journal."""
from hashlib import sha256
from hmac import compare_digest,digest as mac
from pathlib import Path
from uuid import UUID
import json,sys
from native_gear_genesis_journal import IssuanceSlots
from native_title_handover import canonical as title_canonical,agree,need,sane,valid_item
from private_slots import OwnedItem,Refused,_uuid
from stage33_gear_operation_journal import canonical,strict,uuid,hash_ok,STAGE,GEOMETRY
SCHEMA='origins/stage33-basic-craft/1'
DOMAIN=(SCHEMA+'\0').encode()
RECIPE_INDEX='a42ec6cd10ea0a1a8707e5c62734cae93219e494b44ef0bb7789616402e83147'
GEAR_INDEX='9d03b41b544b30779969c0d8b13b87dd9ff84ec381475beed6bc67737b1170c0'
FIELDS={'schema','owner','session','world','deployment','nonce','stage','geometry','item','realm','profession','rank','requestedGrade','actualGrade','outputSlot','serial','tick','revision','before','after','recipeIndex','outputFingerprint'}

class Book:
    def __init__(self,recipes,gear):
        need(sha256(recipes).hexdigest()==RECIPE_INDEX and sha256(gear).hexdigest()==GEAR_INDEX,"wrong exact native basic craft sources")
        r=json.loads(recipes);g=json.loads(gear)
        self.recipes={x['identity']:x for x in r['rows']};self.gear={x['identity']:x for x in g['rows']}
        need(len(self.recipes)==len(self.gear)==126 and set(self.recipes)==set(self.gear) and not r['nativeIssue'] and not g['nativeIssuance'],"basic recipe/native roster differs")
    def check(self,m,world,deployment):
        need(type(m) is dict and set(m)==FIELDS and m['schema']==SCHEMA and m['stage']==STAGE and m['geometry']==GEOMETRY and m['recipeIndex']==RECIPE_INDEX,"wrong exact basic craft scope")
        ids=[uuid(m[k]) for k in ('owner','session','world','deployment','nonce','serial')]
        need(None not in ids and len(set(ids))==6 and ids[2:4]==[world,deployment],"wrong owner/session/world scope")
        r=self.recipes.get(m['item']);g=self.gear.get(m['item'])
        need(r is not None and g is not None and (m['realm'],m['profession'])==(r['realm'],r['profession']) and sane(m['rank'],r['tier'],3) and
             sane(m['requestedGrade'],r['tier'],m['rank']) and sane(m['actualGrade'],m['requestedGrade'],m['rank']) and sane(m['outputSlot'],0,35) and
             sane(m['tick']) and sane(m['revision'],1) and hash_ok(m['before']) and hash_ok(m['after']) and m['before']!=m['after'] and hash_ok(m['outputFingerprint']),"wrong exact material/quality/native title scope")
        item=OwnedItem(ids[0],ids[5],m['item'],g['slot'],m['outputFingerprint'],None,None,m['actualGrade'])
        need(valid_item(item),"invalid basic native title")
        return item

class BasicCraftJournal(IssuanceSlots):
    def __init__(self,path,authority,host,world,deployment,key,book):
        need(type(deployment) is UUID and deployment.int and deployment!=world and type(key) is bytes and len(key)==32 and any(key) and type(book) is Book,"independent basic craft authority required")
        super().__init__(path,authority,host,world)
        self.deployment,self.book,self._key=deployment,book,key
        try:
            with self._txn():
                self._db.execute("CREATE TABLE IF NOT EXISTS basic_craft_metadata(world TEXT,deployment TEXT,stage TEXT)")
                rows=self._db.execute("SELECT * FROM basic_craft_metadata").fetchall();scope=(world.hex,deployment.hex,STAGE)
                if not rows:self._db.execute("INSERT INTO basic_craft_metadata VALUES(?,?,?)",scope)
                else:need(rows==[scope],"wrong exact basic craft database")
                self._db.execute("""CREATE TABLE IF NOT EXISTS basic_craft_orders(
                    nonce TEXT PRIMARY KEY, owner TEXT NOT NULL, serial TEXT NOT NULL UNIQUE, revision INTEGER NOT NULL,
                    mark BLOB NOT NULL, state TEXT NOT NULL CHECK(state IN ('reserved','dispatched','settled','cancelled')),
                    native_file TEXT UNIQUE, receipt BLOB, tag BLOB)""")
                self._db.execute("""CREATE UNIQUE INDEX IF NOT EXISTS basic_craft_one_owner ON basic_craft_orders(owner)
                    WHERE state IN ('reserved','dispatched')""")
                self._db.execute("CREATE TABLE IF NOT EXISTS basic_craft_revision(owner TEXT PRIMARY KEY,revision INTEGER NOT NULL,tick INTEGER NOT NULL)")
                self._db.execute("""CREATE TABLE IF NOT EXISTS basic_craft_paid_xp(
                    nonce TEXT PRIMARY KEY,owner TEXT NOT NULL,item TEXT NOT NULL,profession TEXT NOT NULL,amount INTEGER NOT NULL,
                    first_paid INTEGER NOT NULL,state TEXT NOT NULL CHECK(state='HELD'))""")
                self._db.execute("""CREATE TRIGGER IF NOT EXISTS basic_craft_title_serial_hold BEFORE INSERT ON gear_title
                    WHEN EXISTS(SELECT 1 FROM basic_craft_orders WHERE serial=NEW.serial AND state<>'settled')
                    BEGIN SELECT RAISE(ABORT,'basic craft serial reserved or burned'); END""")
                self._db.execute("""CREATE TRIGGER IF NOT EXISTS basic_craft_handover_seat_hold BEFORE INSERT ON gear_handover_seats
                    WHEN EXISTS(SELECT 1 FROM basic_craft_orders WHERE owner=NEW.owner AND state IN ('reserved','dispatched'))
                    BEGIN SELECT RAISE(ABORT,'basic craft owner already locked'); END""")
                self._db.execute("""CREATE TRIGGER IF NOT EXISTS basic_craft_legacy_equip_hold BEFORE INSERT ON equipment_slots_v1
                    WHEN EXISTS(SELECT 1 FROM basic_craft_orders WHERE owner=NEW.owner AND state IN ('reserved','dispatched'))
                    BEGIN SELECT RAISE(ABORT,'basic craft owner already locked'); END""")
                self._db.execute("""CREATE TRIGGER IF NOT EXISTS basic_craft_legacy_genesis_hold BEFORE INSERT ON gear_genesis_issuance_v1
                    WHEN EXISTS(SELECT 1 FROM basic_craft_orders WHERE serial=NEW.serial OR owner=NEW.owner AND state IN ('reserved','dispatched'))
                    BEGIN SELECT RAISE(ABORT,'basic craft custody held'); END""")
        except BaseException:self.close();raise
    def _check(self,m):return self.book.check(m,self.world,self.deployment)
    def _row(self,m):
        self._check(m);row=self._db.execute("SELECT mark,state,native_file,receipt,tag FROM basic_craft_orders WHERE nonce=?",(uuid(m['nonce']).hex,)).fetchone()
        need(row is not None and row[0]==canonical(m),"wrong native basic craft reservation");return row
    def _fresh(self,m):
        need(agree(self.host.current_basic_craft,m) is True,"exact authenticated native workshop/material plan absent")
    def reserve_basic(self,m):
        item=self._check(m);owner,serial=item.owner.hex,item.instance.hex;n=uuid(m['nonce']).hex
        with self._txn():
            self._fresh(m)
            for table,col,val in (('gear_title','serial',serial),('gear_genesis_issuance_v1','serial',serial),('basic_craft_orders','serial',serial),
                                    ('basic_craft_orders','nonce',n),('gear_handover_seats','owner',owner),('equipment_slots_v1','instance',serial)):
                need(self._db.execute(f'SELECT 1 FROM {table} WHERE {col}=?',(val,)).fetchone() is None,"serial, nonce or owner seat already committed")
            need(self._db.execute("SELECT 1 FROM basic_craft_orders WHERE owner=? AND state IN ('reserved','dispatched')",(owner,)).fetchone() is None,"other basic craft unresolved")
            old=self._db.execute('SELECT revision,tick FROM basic_craft_revision WHERE owner=?',(owner,)).fetchone()
            if old is None:
                need(m['revision']==1,"new basic craft revision must be one");self._db.execute("INSERT INTO basic_craft_revision VALUES(?,0,0)",(owner,))
            else:need(old[0]+1==m['revision'] and old[1]<=m['tick'],"stale basic craft revision")
            self._db.execute("INSERT INTO basic_craft_orders VALUES(?,?,?,?,?,'reserved',NULL,NULL,NULL)",(n,owner,serial,m['revision'],canonical(m)))
    def dispatch_basic(self,m):
        with self._txn():
            need(self._row(m)[1]=='reserved',"already dispatched native basic craft")
            self._fresh(m)
            self._db.execute("UPDATE basic_craft_orders SET state='dispatched' WHERE nonce=?",(uuid(m['nonce']).hex,))
    def recover_basic(self,nonce):
        row=self._db.execute("SELECT mark,state FROM basic_craft_orders WHERE nonce=?",(_uuid(nonce),)).fetchone()
        need(row is not None,"unknown basic craft");m=strict(row[0]);self._check(m);return m,row[1]
    def settle_basic(self,raw,tag):
        need(type(raw) is bytes and 0<len(raw)<=4096 and type(tag) is bytes and len(tag)==32 and compare_digest(tag,mac(self._key,DOMAIN+raw,'sha256')),"unverified basic native craft receipt")
        body=strict(raw);need(set(body)==FIELDS|{'nativeFileSha','committedTick'} and hash_ok(body['nativeFileSha']),"missing exact native saved file")
        m=dict(body);file=m.pop('nativeFileSha');committed=m.pop('committedTick');need(sane(committed,m['tick'],min(2**63-1,m['tick']+40)),'invalid actual native basic commit clock');item=self._check(m);owner,serial=item.owner.hex,item.instance.hex;n=uuid(m['nonce']).hex
        with self._txn():
            row=self._row(m)
            if row[1]=='settled':
                need(row[2:]==(file,raw,tag) and self.title(item.instance)==(item,1,None),"changed settled basic native title");return 'replay'
            need(row[1]=='dispatched',"no dispatched native basic craft")
            old=self._db.execute('SELECT revision,tick FROM basic_craft_revision WHERE owner=?',(owner,)).fetchone()
            need(old is not None and old[0]+1==m['revision'] and old[1]<=m['tick'],"wrong basic craft revision")
            need(self._db.execute("SELECT 1 FROM gear_title WHERE serial=?",(serial,)).fetchone() is None,"serial already titled")
            need(self._db.execute("SELECT 1 FROM gear_title_history WHERE native_save=? OR proof=?",(file,item.identity_evidence)).fetchone() is None,"native file or exact identity already spent")
            need(self._db.execute("SELECT 1 FROM basic_craft_orders WHERE native_file=?",(file,)).fetchone() is None,"native save already spent")
            first=self._db.execute("SELECT 1 FROM basic_craft_paid_xp WHERE owner=? AND item=?",(owner,m['item'])).fetchone() is None
            amount=3*self.book.recipes[m['item']]['tier']*(2 if first else 1)
            self._db.execute("UPDATE basic_craft_orders SET state='settled',native_file=?,receipt=?,tag=? WHERE nonce=?",(file,raw,tag,n))
            self._db.execute('INSERT INTO gear_title VALUES(?,?,?,?,?,NULL)',(serial,owner,1,item.identity_evidence,title_canonical(item).decode()))
            self._db.execute('INSERT INTO gear_title_history VALUES(?,?,?,?,?)',(serial,1,owner,item.identity_evidence,file))
            self._db.execute('UPDATE basic_craft_revision SET revision=?,tick=? WHERE owner=?',(m['revision'],committed,owner))
            self._db.execute("INSERT INTO basic_craft_paid_xp VALUES(?,?,?,?,?,?,'HELD')",(n,owner,m['item'],m['profession'],amount,int(first)))
        return 'settled'
    def held_xp(self,owner):
        return tuple(self._db.execute("SELECT nonce,item,profession,amount,first_paid,state FROM basic_craft_paid_xp WHERE owner=? ORDER BY rowid",(_uuid(owner),)).fetchall())
def open_basic_craft_journal():raise PermissionError("no reviewed native basic craft receipt host")
