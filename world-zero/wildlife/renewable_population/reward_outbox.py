"""Renewable per-generation native PvW loot outbox, no inventory writer.

All 90 proposed rows retain immutable source identity and candidate rates.
The separate policy reviewer and trusted native terminal authority are required;
an unload/capture/direct kill, speculative spawn or player claim cannot roll.
"""
from dataclasses import dataclass,replace,asdict
from hashlib import sha256
from pathlib import Path
from uuid import UUID
import hmac,json,re,sqlite3,sys
WILDLIFE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(WILDLIFE))
from canonical_drop_tables import compile_tables,Drop,Victory,_plan,_validate_drops
from propose_early_drop_tables import proposal
from drop_item_registry import _descriptor
from cadence import RenewablePopulation,Refused,Conflict,_digest,require
from fifty_scope import FiftyPopulation

DOMAIN='ORIGINS/renewable-wild-loot-candidate/1'
def digest(raw):return sha256(raw).hexdigest()
def encoded(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True)
def source_book(raw):
    originals=compile_tables(raw)
    early={r['family']:tuple(Drop(x['name'],x['category'],x['chance_pct'],x['units']) for x in r['drops']) for r in proposal(raw)['rows']}
    require(len(originals)==90 and len(early)==13 and sum(not p.drops for p in originals.values())==13,'wrong exact drop source')
    profiles={p.family:replace(p,drops=early[p.family]) if not p.drops else p for p in originals.values()}
    for p in profiles.values():_validate_drops(p.drops)
    rows=[];identities={};models={}
    for k,p in sorted(profiles.items()):
        drops=[]
        for d in p.drops:
            item=_descriptor(k,d.name,d.category,k in early)
            prior=identities.get(item.identity)
            require(prior is None or prior==item,'conflicting stable item descriptor')
            require(item.model not in models or models[item.model]==item.identity,'overlapping case model identity')
            identities[item.identity]=item;models[item.model]=item.identity
            drops.append({**asdict(d),'itemIdentity':item.identity,'modelCode':item.model,'nativeStack':item.native_serialized_stack(d.units)})
        rows.append({'family':k,'species':p.native_id,'realms':list(p.realms),'designState':p.design_approval,
            'numericBasis':'supplementary_13_proposal' if k in early else 'canonical_77_proposal','drops':drops})
    require(len(identities)==153 and len(models)==153,'exact candidate native item identity roster differs')
    policy=digest(encoded({'domain':DOMAIN,'catalog':digest(raw),'rows':rows,'nativeApproval':False}).encode())
    return policy,profiles,rows

class LootAuthority:
    """Independent operator policy review. Default never authorizes candidate rolls.
    A private test override is not actual native approval or a grant permission.
    """
    def review(self,scope,policy,rows):return False

@dataclass(frozen=True)
class HeldLoot:
    claim:str;slot:str;generation:int;recipient:str;terminal_serial:str;battle:str;specimen:str;policy:str;items:tuple
    state:str='HELD_CANDIDATE'

def public_open(*args,**kwargs):
    raise PermissionError('no registered native renewable loot delivery host')

class _RewardOutbox:
    def __init__(self,ledger,raw,key,authority):
        require(type(ledger) in (RenewablePopulation,FiftyPopulation) and isinstance(authority,LootAuthority),'exact renewable ledger and independent loot review')
        require(type(key) is bytes and 32<=len(key)<=128 and any(key),'separate nondefault loot key')
        self.ledger=ledger;self.policy,self.tables,self.rows=source_book(raw);self.authority=authority
        # Independent scope/policy-bound roll domain; hashes never reveal key.
        data=encoded([DOMAIN,ledger.scope_fields,self.policy]).encode()
        self._roll_key=hmac.digest(key,data,'sha256');fingerprint=digest(hmac.digest(key,b'ORIGINS-loot-key-custody', 'sha256'))
        self._approve()
        with ledger._tx() as tx:
            tx.execute('CREATE TABLE IF NOT EXISTS renewable_loot_scope(id INTEGER PRIMARY KEY CHECK(id=1),policy TEXT NOT NULL,key_fingerprint TEXT NOT NULL)')
            tx.execute('''CREATE TABLE IF NOT EXISTS renewable_loot_outbox(
                claim TEXT PRIMARY KEY,slot TEXT NOT NULL,generation INTEGER NOT NULL,terminal_serial TEXT UNIQUE NOT NULL,
                recipient TEXT NOT NULL,battle TEXT UNIQUE NOT NULL,specimen TEXT UNIQUE NOT NULL,policy TEXT NOT NULL,payload TEXT NOT NULL,
                state TEXT NOT NULL CHECK(state='HELD_CANDIDATE'),UNIQUE(slot,generation),
                FOREIGN KEY(slot,generation) REFERENCES generations(slot,generation))''')
            tx.execute('INSERT OR IGNORE INTO renewable_loot_scope VALUES(1,?,?)',(self.policy,fingerprint))
            row=tx.execute('SELECT policy,key_fingerprint FROM renewable_loot_scope WHERE id=1').fetchone()
            require(tuple(row)==(self.policy,fingerprint),'changed exact loot policy or key; no reroll on reopen')
    def _approve(self):
        try:ack=self.authority.review(self.ledger.scope,self.policy,self.rows)
        except Exception as e:raise Refused('separate loot policy review unavailable') from e
        require(ack is True,'candidate numeric rates not independently reviewed for this scope')
    def stage(self,slot,generation):
        require(type(slot) is str and type(generation) is int and generation>0 and slot in self.ledger.policy,'exact renewable generation required')
        self._approve() # independent review outside native ledger transaction
        with self.ledger._tx() as tx:
            g=tx.execute('SELECT * FROM generations WHERE slot=? AND generation=?',(slot,generation)).fetchone()
            require(g is not None and g['phase'] in ('TERMINAL','RETIRED') and g['terminal_kind']=='NATIVE_PVW_DEFEAT'
                and g['terminal_serial'] and g['terminal_actor'] and g['terminal_session'] and g['terminal_battle'] and g['terminal_context'],
                'only durable native ordinary PvW victory may plan a drop')
            context=json.loads(g['terminal_context'])
            terminal=tx.execute('SELECT kind,context FROM proofs WHERE serial=?',(g['terminal_serial'],)).fetchone()
            require(terminal is not None and terminal['kind']=='EXACT_NATIVE_TERMINAL'
                and terminal['context']==_digest(['EXACT_NATIVE_TERMINAL',self.ledger.scope_fields,context]),
                'native terminal receipt identity mismatch')
            require(all(context.get(k)==v for k,v in {'slot':slot,'generation':generation,'entity':g['entity'],'pokemon':g['pokemon'],
                'actor':g['terminal_actor'],'session':g['terminal_session'],'battle':g['terminal_battle'],
                'event_tick':g['terminal_tick'],'reason':'NATIVE_PVW_DEFEAT'}.items()),'retained native terminal scope differs')
            b=tx.execute('SELECT slot,generation,actor,started_tick FROM battles WHERE battle=?',(g['terminal_battle'],)).fetchone()
            require(b is not None and (b['slot'],b['generation'],b['actor'])==(slot,generation,g['terminal_actor'])
                and b['started_tick']<=g['terminal_tick'],'native battle actor/start missing')
            s=self.ledger.policy[slot];p=self.tables.get(s.family)
            require(p is not None and p.native_id==s.species and s.realm in p.realms,'wrong enrolled species table')
            v=Victory(UUID(hex=g['terminal_battle']),UUID(hex=g['pokemon']),UUID(hex=g['terminal_actor']),p.native_id,s.realm,p.family,'native_victory',True,1,True)
            _,drops=_plan(v,p,self._roll_key)
            claim=digest(encoded([DOMAIN,self.ledger.scope_fields,slot,generation,g['terminal_serial'],self.policy]).encode())
            # Bind actual native carrier identity and exact serializable stack,
            # not display name alone. No inventory action is performed.
            src=next(row for row in self.rows if row['family']==p.family)
            by={(row['name'],row['category']):row for row in src['drops']}
            items=tuple((by[x.name,x.category]['itemIdentity'],x.name,x.category,
                by[x.name,x.category]['modelCode'],x.units,encoded(by[x.name,x.category]['nativeStack'])) for x in drops)
            result=HeldLoot(claim,slot,generation,g['terminal_actor'],g['terminal_serial'],g['terminal_battle'],g['pokemon'],self.policy,items)
            text=encoded(asdict(result))
            old=tx.execute('SELECT payload,state FROM renewable_loot_outbox WHERE slot=? AND generation=?',(slot,generation)).fetchone()
            if old is not None:
                require(old['payload']==text and old['state']=='HELD_CANDIDATE','changed immutable terminal loot plan')
                return result
            try:tx.execute('INSERT INTO renewable_loot_outbox VALUES(?,?,?,?,?,?,?,?,?,?)',(claim,slot,generation,g['terminal_serial'],
                    g['terminal_actor'],g['terminal_battle'],g['pokemon'],self.policy,text,'HELD_CANDIDATE'))
            except sqlite3.IntegrityError as e:raise Conflict('terminal reward identity previously consumed') from e
            return result
