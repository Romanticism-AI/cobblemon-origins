"""Private retryable renewable-loot entitlement bridge, NOT an inventory writer."""
from hashlib import sha256
from uuid import UUID
from dataclasses import dataclass
from cadence import require,Refused
from reward_outbox import _RewardOutbox,encoded
from canonical_drop_outbox import Plan,Receipt
from canonical_drop_redemption import _Redemptions

class MailboxAuthority:
    def review(self,scope,claim,policy,recipient,digest):return False

@dataclass(frozen=True)
class Delivery:
    claim:str;digest:str;recipient:UUID;state:str

class _Bridge:
    def __init__(self,outbox,mailbox,authority):
        require(type(outbox) is _RewardOutbox and isinstance(mailbox,_Redemptions) and isinstance(authority,MailboxAuthority),'exact held loot and world mailbox required')
        self.outbox=outbox;self.ledger=outbox.ledger;self.mailbox=mailbox;self.authority=authority
        require(mailbox.world==self.ledger.scope.world,'mailbox belongs to another world')
        self._scope=encoded(self.ledger.scope_fields)
        with mailbox._transaction(write=True):
            mailbox.db.execute('CREATE TABLE IF NOT EXISTS renewable_mailbox_namespace(id INTEGER PRIMARY KEY CHECK(id=1),scope TEXT NOT NULL)')
            row=mailbox.db.execute('SELECT scope FROM renewable_mailbox_namespace WHERE id=1').fetchone()
            if row is None:
                require(mailbox.db.execute('SELECT count(*) FROM drop_receipts').fetchone()[0]==0,'nonempty legacy mailbox cannot be claimed by a renewable scope')
                mailbox.db.execute('INSERT INTO renewable_mailbox_namespace VALUES(1,?)',(self._scope,))
            else:require(row==(self._scope,),'mailbox belongs to another deployment or stage')
        with self.ledger._tx() as tx:
            tx.execute('''CREATE TABLE IF NOT EXISTS renewable_mailbox_delivery(
                claim TEXT PRIMARY KEY REFERENCES renewable_loot_outbox(claim),payload BLOB NOT NULL,
                digest TEXT NOT NULL,owner TEXT NOT NULL,state TEXT NOT NULL CHECK(state IN ('PENDING','EMPTY','MAILBOX_STAGED')))''')
    def _approved(self,plan,digest):
        try:ok=self.authority.review(self.ledger.scope,plan.claim,plan.policy_digest,plan.recipient,digest)
        except Exception as exc:raise Refused('mailbox entitlement approval unavailable') from exc
        require(ok is True,'separate exact mailbox entitlement approval required')
    def stage(self,slot,generation):
        require(self.mailbox.db.execute("SELECT scope FROM renewable_mailbox_namespace WHERE id=1").fetchone()==(self._scope,),
                "mailbox scope missing or changed")
        held=self.outbox.stage(slot,generation)
        plan=Plan(held.claim,UUID(hex=held.recipient),held.policy,tuple((x[0],x[4]) for x in held.items))
        payload=plan.payload();digest=sha256(payload).hexdigest();self._approved(plan,digest)
        initial='PENDING' if plan.items else 'EMPTY'
        with self.ledger._tx() as tx:
            tx.execute('INSERT OR IGNORE INTO renewable_mailbox_delivery VALUES(?,?,?,?,?)',(plan.claim,payload,digest,plan.recipient.hex,initial))
            row=tx.execute('SELECT * FROM renewable_mailbox_delivery WHERE claim=?',(plan.claim,)).fetchone()
            require((row['payload'],row['digest'],row['owner'])==(payload,digest,plan.recipient.hex),'changed exact entitlement payload')
            require(row['state'] in (('PENDING','MAILBOX_STAGED') if plan.items else ('EMPTY',)),'inconsistent durable delivery state')
            state=row['state']
        if state=='EMPTY':return Delivery(plan.claim,digest,plan.recipient,state)
        # No cross-database transaction. The destination performs a unique exact
        # claim insert. A lost reply is recovered by retrying the same claim.
        expected=Receipt(plan.claim,digest,plan.recipient)
        self._approved(plan,digest)
        found=self.mailbox.lookup(plan.claim)
        if state=='MAILBOX_STAGED':
            require(found==expected,'recorded mailbox acknowledgement is missing or changed')
        else:
            actual=self.mailbox.insert_once(plan,digest) if found is None else found
            require(actual==expected,'mailbox returned conflicting receipt')
            require(self.mailbox.lookup(plan.claim)==expected,'mailbox entitlement is not durably readable')
            with self.ledger._tx() as tx:
                tx.execute("UPDATE renewable_mailbox_delivery SET state='MAILBOX_STAGED' WHERE claim=? AND payload=? AND digest=? AND owner=? AND state IN ('PENDING','MAILBOX_STAGED')",(plan.claim,payload,digest,plan.recipient.hex))
                row=tx.execute('SELECT * FROM renewable_mailbox_delivery WHERE claim=?',(plan.claim,)).fetchone()
                require((row['payload'],row['digest'],row['owner'],row['state'])==(payload,digest,plan.recipient.hex,'MAILBOX_STAGED'),'mailbox acknowledgement transition refused')
        return Delivery(plan.claim,digest,plan.recipient,'MAILBOX_STAGED')

def open_bridge(*args,**kwargs):raise PermissionError('no live renewable mailbox entitlement host registered')
