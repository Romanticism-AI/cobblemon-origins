"""Derived paid ordinary-gear profession XP; no duplicated native XP write.
All settled source receipts and independent common releases are reverified every read.
A native Workshop XP baseline is deliberately not assumed; this is the basic-gear
contribution to the existing shared curve and not the global combined level.
"""
from bisect import bisect_right
from dataclasses import dataclass
from hashlib import sha256
from hmac import compare_digest,digest
from uuid import UUID
from stage33_basic_craft_bridge import BasicCraftBridge,CRAFT_DOMAIN
from stage33_owner_fence import DOMAIN,Plan,canonical,need,uid,Refused
from stage33_gear_operation_journal import strict

CURVE=(0,16,40,80,132,196,272,360,460,576)
PROFESSIONS=('Artisan','Blacksmith','Alchemist')
@dataclass(frozen=True)
class Contribution:
    owner: str
    world: str
    deployment: str
    xp: tuple[int,int,int]
    levels_from_basic_only: tuple[int,int,int]
    released_paid: int
    waiting_release: int
    evidence_sha: str

def project(bridge,owner):
    need(type(bridge) is BasicCraftBridge and uid(owner),'exact basic craft bridge and owner')
    self=bridge.journal;outer=bridge.shared;who=UUID(owner).hex;total=[0,0,0];first=set();seen=set();evidence=[];pending=0
    # Same lock order as shared validator -> native journal, never mutate a ledger.
    with outer.txn():
      with self._txn():
        rows=self._db.execute("""SELECT o.nonce,o.serial,o.revision,o.mark,o.native_file,o.receipt,o.tag,
            x.owner,x.item,x.profession,x.amount,x.first_paid,x.state
            FROM basic_craft_orders o LEFT JOIN basic_craft_paid_xp x ON x.nonce=o.nonce
            WHERE o.owner=? AND o.state='settled' ORDER BY o.revision""",(who,)).fetchall()
        need(len(rows)==self._db.execute('SELECT count(*) FROM basic_craft_paid_xp WHERE owner=?',(who,)).fetchone()[0],'missing/foreign paid source')
        for nonce,serial,rev,mark,file,raw,tag,xowner,xitem,profession,amount,bonus,state in rows:
            need(xowner==who and state=='HELD' and type(raw) is bytes and type(tag) is bytes and
                 compare_digest(digest(self._key,CRAFT_DOMAIN+raw,'sha256'),tag),'unverified exact native XP source')
            m=strict(mark);body=strict(raw);item=self.book.check(m,self.world,self.deployment)
            committed=body.get("committedTick")
            need(type(committed) is int and m["tick"]<=committed<=m["tick"]+40 and body==dict(m,nativeFileSha=file,committedTick=committed) and item.owner.hex==who and item.instance.hex==serial and UUID(m['nonce']).hex==nonce and m['revision']==rev and item.item_key==xitem and m['profession']==profession and profession in PROFESSIONS,'native recipe/XP mismatch')
            recipe=self.book.recipes[xitem];expected_first=int(xitem not in first);first.add(xitem)
            need(type(amount) is int and bonus==expected_first and amount==3*recipe['tier']*(2 if bonus else 1),'invalid first-paid or XP amount')
            initial=self._db.execute('SELECT owner,proof,native_save FROM gear_title_history WHERE serial=? AND epoch=1',(serial,)).fetchone()
            need(initial==(who,item.identity_evidence,file),'missing exact initial native titled history')
            n=str(UUID(hex=nonce));r=outer.db.execute('SELECT plan,state,receipt,tag,receipt_sha FROM owner_operation WHERE nonce=?',(n,)).fetchone()
            need(r is not None,'missing independent shared craft operation')
            plan=json_plan(r[0]);bridge._plan(plan,m)
            if r[1] in ('started','quarantined'):
                need(r[2:]==(None,None,None),'ambiguous common pending receipt');pending+=1;continue
            need(r[1]=='settled','native paid craft lacks shared settlement')
            expected=bridge._settlement(plan,body,raw,tag)
            seal=digest(bridge.key,DOMAIN+b'SETTLE\0'+canonical(expected.body()),'sha256')
            need(r[2]==canonical(expected.body()) and type(r[3]) is bytes and compare_digest(r[3],seal) and r[4]==expected.receipt and nonce not in seen,'changed common XP release')
            seen.add(nonce);i=PROFESSIONS.index(profession);total[i]=min(CURVE[-1],total[i]+amount)
            evidence.append((n,sha256(raw).hexdigest(),expected.receipt,amount,profession))
        exact_outer={UUID(r[0]).hex for r in outer.db.execute("SELECT nonce FROM owner_operation WHERE owner=? AND lane='GEAR_CRAFT' AND state='settled'",(owner,)).fetchall()}
        need(exact_outer==seen,'unknown/missing settled GEAR_CRAFT source; combined writers require explicit source dispatch')
    evidence_sha=sha256(b'origins/stage33-basic-craft-xp-contribution/1\0'+canonical({'owner':owner,'world':outer.world,'deployment':outer.deployment,'released':evidence})).hexdigest()
    return Contribution(owner,outer.world,outer.deployment,tuple(total),tuple(bisect_right(CURVE,x) for x in total),len(seen),pending,evidence_sha)

def json_plan(raw):
    data=strict(raw)
    required={'world','deployment','owner','session','nonce','lane','revision','observed','expires','intent'}
    need(set(data)==required|{'schema','stage'},'invalid shared plan fields')
    p=Plan(**{k:data[k] for k in required});need(p.valid() and canonical(p.body())==raw,'wrong exact shared plan');return p
