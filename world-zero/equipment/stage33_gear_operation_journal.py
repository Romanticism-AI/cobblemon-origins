"""Exact stage33 native one-player equipment journal. No installed host or signer."""
from dataclasses import dataclass
from hashlib import sha256
from hmac import compare_digest, digest as mac
import json
from uuid import UUID
from private_slots import SLOTS, Refused, _uuid
from native_title_handover import agree, need, sane
from native_gear_genesis_journal import IssuanceSlots

SCHEMA="origins/stage33-gear-operation/1"
DOMAIN=SCHEMA.encode()+b"\0"
STAGE="591330e68676e97ac9180e520cd548e8dcd0670d282e059b9e38258c5c44ed4a"
GEOMETRY="cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e"
MAX=2**63-1
MARK={"schema","owner","session","world","deployment","nonce","stage","geometry","slot","bag","selected","equip","instance","epoch","revision","tick","before","after"}
PHYSICAL={"HEAD":39,"CHEST":38,"LEGS":37,"FEET":36,"SHIELD":40}
def hash_ok(v):return type(v) is str and len(v)==64 and all(c in "0123456789abcdef" for c in v) and v!="0"*64
def uuid(v):
    try:
        u=UUID(v)
        return u if str(u)==v and u.int else None
    except (ValueError,TypeError,AttributeError):return None
def canonical(m):return json.dumps(m,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode("ascii")
def strict(raw):
    def pairs(seq):
        d={}
        for k,v in seq:
            need(k not in d,"duplicate receipt key");d[k]=v
        return d
    need(type(raw) is bytes and 0<len(raw)<=4096,"missing bounded receipt")
    try:
        obj=json.loads(raw,object_pairs_hook=pairs)
        need(type(obj) is dict and canonical(obj)==raw,"noncanonical receipt")
        return obj
    except (UnicodeError,ValueError,TypeError) as exc:raise Refused("invalid gear receipt") from exc

def mark(m,world,deployment):
    need(type(m) is dict and set(m)==MARK and m["schema"]==SCHEMA and m["stage"]==STAGE and m["geometry"]==GEOMETRY,"wrong exact gear scope")
    ids=[uuid(m[k]) for k in ("owner","session","world","deployment","nonce","instance")]
    need(None not in ids and len(set(ids))==6 and ids[2]==world and ids[3]==deployment,"wrong native owner/world/deployment scope")
    s=m["slot"]
    need(type(s) is str and s.lower() in SLOTS and s==s.upper() and sane(m["bag"],0,35) and sane(m["selected"],0,8)
         and type(m["equip"]) is bool and sane(m["epoch"],1,MAX) and sane(m["revision"],1,MAX) and sane(m["tick"],0,MAX)
         and hash_ok(m["before"]) and hash_ok(m["after"]) and m["before"]!=m["after"],"invalid exact move mark")
    need(s!="WEAPON" or m["bag"]!=m["selected"],"selected weapon cannot move into itself")
    return ids

@dataclass(frozen=True)
class Authority:
    owner:UUID;session:UUID;instance:UUID;epoch:int;item_key:str;item_fingerprint:str;affinity:str;native_before:str

class Stage33GearOperationJournal(IssuanceSlots):
    """Shares the already-existing custody database, fences, and title ledger.
    Legacy intention rows cannot coexist with a native stage33 owner. No runtime constructor."""
    def __init__(self,path,authority,host,world,deployment,key):
        need(type(deployment) is UUID and deployment.int and deployment!=world and type(key) is bytes and len(key)==32 and any(key),"exact independent receipt verifier required")
        super().__init__(path,authority,host,world)
        self.deployment,self._key=deployment,key
        try:
            with self._txn():
                self._db.execute("CREATE TABLE IF NOT EXISTS stage33_gear_metadata(world TEXT NOT NULL,deployment TEXT NOT NULL,stage TEXT NOT NULL)")
                rows=self._db.execute("SELECT * FROM stage33_gear_metadata").fetchall()
                if not rows:self._db.execute("INSERT INTO stage33_gear_metadata VALUES(?,?,?)",(world.hex,deployment.hex,STAGE))
                else:need(rows==[(world.hex,deployment.hex,STAGE)],"wrong stage33 gear database scope")
                self._db.execute("""CREATE TABLE IF NOT EXISTS stage33_gear_owners(
                    owner TEXT PRIMARY KEY, revision INTEGER NOT NULL, tick INTEGER NOT NULL)""")
                self._db.execute("""CREATE TABLE IF NOT EXISTS stage33_gear_ops(
                    nonce TEXT PRIMARY KEY,owner TEXT NOT NULL,serial TEXT NOT NULL,revision INTEGER NOT NULL,
                    plan BLOB NOT NULL,phase TEXT NOT NULL CHECK(phase IN ('reserved','dispatched','settled','cancelled')),
                    receipt BLOB,tag BLOB,file_sha TEXT UNIQUE)""")
                self._db.execute("CREATE UNIQUE INDEX IF NOT EXISTS stage33_gear_one_pending ON stage33_gear_ops(owner) WHERE phase IN ('reserved','dispatched')")
                self._db.execute("""CREATE TABLE IF NOT EXISTS stage33_gear_bindings(
                    owner TEXT NOT NULL,slot TEXT NOT NULL,serial TEXT NOT NULL UNIQUE,epoch INTEGER NOT NULL,
                    equipped_by TEXT NOT NULL,PRIMARY KEY(owner,slot))""")
                # Enforce exclusivity for parallel old title/intent connections in the same database.
                for action in ("UPDATE","DELETE"):
                    self._db.execute(f"""CREATE TRIGGER IF NOT EXISTS stage33_gear_title_{action.lower()} BEFORE {action} ON gear_title
                        WHEN EXISTS(SELECT 1 FROM stage33_gear_bindings WHERE serial=OLD.serial)
                          OR EXISTS(SELECT 1 FROM stage33_gear_ops WHERE serial=OLD.serial AND phase IN ('reserved','dispatched'))
                        BEGIN SELECT RAISE(ABORT,'native stage33 equipped or unresolved'); END""")
                self._db.execute("""CREATE TRIGGER IF NOT EXISTS stage33_gear_no_legacy_insert BEFORE INSERT ON equipment_slots_v1
                    WHEN EXISTS(SELECT 1 FROM stage33_gear_owners WHERE owner=NEW.owner)
                      OR EXISTS(SELECT 1 FROM stage33_gear_bindings WHERE serial=NEW.instance)
                    BEGIN SELECT RAISE(ABORT,'stage33 native owner, legacy intent refused'); END""")
                self._db.execute("""CREATE TRIGGER IF NOT EXISTS stage33_gear_no_legacy_update BEFORE UPDATE ON equipment_slots_v1
                    WHEN EXISTS(SELECT 1 FROM stage33_gear_owners WHERE owner=NEW.owner OR owner=OLD.owner)
                    BEGIN SELECT RAISE(ABORT,'stage33 native owner, legacy intent refused'); END""")
                for table in ("gear_handover_seats","gear_genesis_issuance_v1"):
                    self._db.execute(f"""CREATE TRIGGER IF NOT EXISTS stage33_gear_{table}_lock BEFORE INSERT ON {table}
                        WHEN EXISTS(SELECT 1 FROM stage33_gear_ops WHERE owner=NEW.owner AND phase IN ('reserved','dispatched'))
                        BEGIN SELECT RAISE(ABORT,'stage33 native gear operation unresolved'); END""")
        except BaseException:self.close();raise

    def _authority_exact(self,m):
        owner,session,_,_,_,serial=mark(m,self.world,self.deployment)
        item,epoch,pending=self.title(serial)
        need(item.owner==owner and epoch==m["epoch"] and pending is None and item.slot_kind==SLOTS[m["slot"].lower()],"wrong durable native title")
        a=agree(self.host.stage33_gear_authority,m)
        need(type(a) is Authority and (a.owner,a.session,a.instance,a.epoch,a.item_key,a.item_fingerprint,a.native_before)==
             (owner,session,serial,epoch,item.item_key,item.identity_evidence,m["before"]) and (hash_ok(a.affinity) or not m["equip"] and a.affinity is None),"independent authenticated gear authority missing")
        return item

    def _state(self,m):
        ids=mark(m,self.world,self.deployment);nonce=ids[4].hex
        row=self._db.execute("SELECT plan,phase,receipt,tag FROM stage33_gear_ops WHERE nonce=?",(nonce,)).fetchone()
        need(row is not None and row[0]==canonical(m),"unknown or changed native operation")
        return row

    def reserve_move(self,nonce):
        _uuid(nonce)
        with self._txn():
            m=agree(self.host.stage33_gear_plan,nonce)
            owner,_,_,_,n,serial=mark(m,self.world,self.deployment);need(n==nonce,"wrong reserved request")
            self._authority_exact(m)
            need(self._db.execute("SELECT 1 FROM equipment_slots_v1 WHERE owner=? OR instance=?",(owner.hex,serial.hex)).fetchone() is None,"legacy binding still present")
            need(self._db.execute("SELECT 1 FROM gear_handover_seats WHERE owner=?",(owner.hex,)).fetchone() is None,"handover seat held")
            need(self._db.execute("SELECT 1 FROM gear_genesis_issuance_v1 WHERE owner=? AND phase<>'adopted'",(owner.hex,)).fetchone() is None,"native issuance unresolved")
            need(self._db.execute("SELECT 1 FROM stage33_gear_ops WHERE owner=? AND phase IN ('reserved','dispatched')",(owner.hex,)).fetchone() is None,"owner operation already unresolved")
            need(self._db.execute("SELECT 1 FROM stage33_gear_ops WHERE nonce=?",(nonce.hex,)).fetchone() is None,"nonce already reserved")
            r=self._db.execute("SELECT revision,tick FROM stage33_gear_owners WHERE owner=?",(owner.hex,)).fetchone()
            if r is None:
                need(m["revision"]==1,"new native owner must begin at revision one");self._db.execute("INSERT INTO stage33_gear_owners VALUES(?,0,0)",(owner.hex,))
            else:need(r[0]<MAX and r[0]+1==m["revision"] and r[1]<=m["tick"],"old revision or tick")
            binding=self._db.execute("SELECT serial,epoch FROM stage33_gear_bindings WHERE owner=? AND slot=?",(owner.hex,m["slot"])).fetchone()
            if m["equip"]:
                need(binding is None and self._db.execute("SELECT 1 FROM stage33_gear_bindings WHERE serial=?",(serial.hex,)).fetchone() is None,"gear slot or serial occupied")
            else:need(binding==(serial.hex,m["epoch"]),"wrong equipped native generation")
            self._db.execute("INSERT INTO stage33_gear_ops VALUES(?,?,?,?,?,'reserved',NULL,NULL,NULL)",(nonce.hex,owner.hex,serial.hex,m["revision"],canonical(m)))
        return m

    def dispatch_move_once(self,m):
        with self._txn():
            need(self._state(m)[1]=="reserved","operation already dispatched or settled")
            n=uuid(m["nonce"]);need(agree(self.host.stage33_gear_plan,n)==m,"current native plan changed")
            self._authority_exact(m)
            self._db.execute("UPDATE stage33_gear_ops SET phase='dispatched' WHERE nonce=?",(n.hex,))
        return m

    def cancel_reserved_move(self,m):
        with self._txn():
            if self._state(m)[1]!="reserved":return False
            need(agree(self.host.stage33_gear_unstarted,m) is True,"unstarted native dispatch not proved")
            self._db.execute("UPDATE stage33_gear_ops SET phase='cancelled' WHERE nonce=?",(uuid(m["nonce"]).hex,))
        return True

    def settle_move(self,raw,tag):
        need(type(raw) is bytes and 0<len(raw)<=4096 and type(tag) is bytes and len(tag)==32,"unverified native gear receipt")
        need(compare_digest(tag,mac(self._key,DOMAIN+raw,"sha256")),"unverified native gear receipt")
        body=strict(raw);need(set(body)==MARK|{"nativeFileSha","committedTick"} and hash_ok(body["nativeFileSha"]),"missing native file evidence")
        m=dict(body);file=m.pop("nativeFileSha");committed=m.pop("committedTick");need(sane(committed,m["tick"],min(MAX,m["tick"]+40)),"invalid actual native gear commit clock");owner,_,_,_,nonce,serial=mark(m,self.world,self.deployment)
        with self._txn():
            state=self._state(m)
            if state[1]=="settled":
                need(state[2:]==(raw,tag),"different proof for settled gear nonce");return "replay"
            need(state[1]=="dispatched","no dispatched native move")
            item,epoch,pending=self.title(serial)
            need(item.owner==owner and epoch==m["epoch"] and pending is None,"title changed under native fence")
            old=self._db.execute("SELECT revision,tick FROM stage33_gear_owners WHERE owner=?",(owner.hex,)).fetchone()
            need(old is not None and old[0]+1==m["revision"] and old[1]<=m["tick"],"native owner revision changed")
            need(self._db.execute("SELECT 1 FROM stage33_gear_ops WHERE file_sha=?",(file,)).fetchone() is None,"native file evidence already spent")
            if m["equip"]:
                need(self._db.execute("SELECT 1 FROM stage33_gear_bindings WHERE owner=? AND slot=? OR serial=?",(owner.hex,m["slot"],serial.hex)).fetchone() is None,"native binding occupied")
                self._db.execute("INSERT INTO stage33_gear_bindings VALUES(?,?,?,?,?)",(owner.hex,m["slot"],serial.hex,epoch,nonce.hex))
            else:
                result=self._db.execute("DELETE FROM stage33_gear_bindings WHERE owner=? AND slot=? AND serial=? AND epoch=?",(owner.hex,m["slot"],serial.hex,epoch))
                need(result.rowcount==1,"wrong generation for native unequip")
            self._db.execute("UPDATE stage33_gear_owners SET revision=?,tick=? WHERE owner=?",(m["revision"],committed,owner.hex))
            self._db.execute("UPDATE stage33_gear_ops SET phase='settled',receipt=?,tag=?,file_sha=? WHERE nonce=?",(raw,tag,file,nonce.hex))
        return "settled"

    def recover_move(self,nonce):
        r=self._db.execute("SELECT plan,phase FROM stage33_gear_ops WHERE nonce=?",(_uuid(nonce),)).fetchone()
        need(r is not None,"unknown native gear operation");m=strict(r[0]);mark(m,self.world,self.deployment);return m,r[1]

    def native_bindings(self,owner):
        return tuple(self._db.execute("SELECT slot,serial,epoch,equipped_by FROM stage33_gear_bindings WHERE owner=? ORDER BY slot",(_uuid(owner),)).fetchall())

def open_stage33_gear_operation(path):
    raise PermissionError("no independently reviewed live native gear signer/host")
