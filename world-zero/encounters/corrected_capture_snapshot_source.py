"""Actual 41-cell signed native readback plus independent paid profession ranks.
This authority cannot create a native snapshot, increase stock or authorize a
lane. Its caller must supply the actual current selected character gate.
"""
from uuid import UUID
from bisect import bisect_right
from dataclasses import dataclass
from corrected_capture_population import auth,need,ticks,stable,hashid,digest
from corrected_capture_actor_gate import Authority as ActorAuthority,DOMAIN as ACTOR
from corrected_capture_stock import Journal as Stock
from corrected_profession_aggregation import CommercialRanks
from corrected_workshop_paid import CURVE
from capture_supply_journal import snapshot
from capture_stock_native_wire import inventory_digest
DOMAIN='ORIGINS-STAGE33-CORRECTED-CAPTURE-NATIVE-SNAPSHOT-V1'
@dataclass(frozen=True)
class Evidence:
    snapshot:object
    selected:int
    tick:int
    session:str
    profile_sha:str
    phase:str
    plan:object
    gate_raw:bytes
    gate_tag:str
class Authority:
    def __init__(self,actor,stock,ranks,key,*,explicit=False):
        need(explicit is True and type(actor)is ActorAuthority and type(stock)is Stock and type(ranks)is CommercialRanks and actor.pop.stock is stock and ranks.shared is stock.shared,'explicit actual corrected stock snapshot and paid profession authority')
        from corrected_capture_profession_progress import CaptureProfession
        need(type(ranks.capture)is CaptureProfession and ranks.capture.stock is stock and ranks.capture.returned is actor.pop.returns,'exact cumulative corrected capture and return profession contributions')
        keys=[key,actor.origin_key,actor.earned_key,actor.gate_key,*actor.pop.keys.values(),*stock.keys.values(),*stock.shared.keys.values(),stock.shared._coordinator]
        need(all(type(k)is bytes and len(k)==32 and any(k) for k in keys) and key not in keys[1:],'independent native stock snapshot key')
        self.actor,self.stock,self.ranks,self.key=actor,stock,ranks,key
    def verify(self,raw,tag,gate_raw,gate_tag,now):
        a=auth(gate_raw,gate_tag,self.actor.gate_key,ACTOR);v=auth(raw,tag,self.key,DOMAIN)
        need(set(v)=={'scope','owner','session','realm','level','profileSha','gateSha','tick','selected','revision','lastNonce','credits','inventorySha','units','phase','plan','cells'} and v['scope']==a['scope']==self.stock.scope and v['gateSha']==digest(gate_raw) and v['units']==self.stock.units and a['actor']==UUID(v['owner']).hex and a['session']==UUID(v['session']).hex and str(UUID(v['owner']))==v['owner'] and str(UUID(v['session']))==v['session'] and (a['realm'],a['characterLevel'],a['profileProofSha'])==(v['realm'],v['level'],v['profileSha']) and ticks(a['observed'])<=ticks(v['tick'])<=ticks(now)<=ticks(a['expires']) and now-v['tick']<=5 and type(v['selected'])is int and 0<=v['selected']<=8,'wrong actual current native capture stock snapshot')
        need(v['phase'] in ('UNLOCKED','RESERVED','STARTED','CLAIMED'),'unknown actual native owner phase')
        held=self.stock.shared.outstanding(v['owner']);p=None
        if v['phase']=='UNLOCKED':need(v['plan'] is None and held is None,'native unlock differs from durable common owner state')
        else:
            from corrected_owner_fence import Plan
            q=dict(v['plan']);need(q.pop('schema')=='origins/corrected-owner-fence/1','wrong common native plan');p=Plan(**q);self.stock.shared._scope(p)
            need(held is not None and held[0]==p and p.lane=='CAPTURE_STOCK' and p.owner==v['owner'] and p.session==v['session'] and held[1] in ({'reserved'} if v['phase']=='RESERVED' else {'started','quarantined'} if v['phase']=='CLAIMED' else {'started'}),'actual native stock plan differs from durable common owner state')
        workshop=self.ranks.workshop
        if workshop.current(v['owner']) is None:
            need(not self.stock.shared.db.execute("SELECT 1 FROM owner_operation WHERE owner=? AND lane IN ('WORKSHOP','GEAR_CRAFT','FROSTIRON_BRACE') AND state='settled'",(v['owner'],)).fetchone(),'missing exact paid Workshop progression');artisan=1
        else:artisan=workshop.levels(v['owner'])[1][0]
        smith=bisect_right(CURVE,self.ranks.base(v['owner'])[1])
        s=snapshot(dict(owner=v['owner'],world=self.stock.shared.world,realm=v['realm'],level=v['level'],artisan=artisan,blacksmith=smith,revision=v['revision'],last_nonce=v['lastNonce'],cells=v['cells'],credits=v['credits']))
        need(s.valid() and inventory_digest(s)==hashid(v['inventorySha']) and all(c is None or not c.plain_stock or c.item in self.stock.units and c.digest==self.stock.units[c.item] for c in s.cells),'native 41-slot snapshot or canonical stock units changed')
        head=self.stock.head(s.owner)
        if v['phase']=='CLAIMED':
            need(p is not None and s.last_nonce==p.nonce and s.revision>0 and head is not None and s.revision in (head[1],head[1]+1),'actual claimed native marker differs from durable stock frontier')
        elif head is None:need(v['phase']=='UNLOCKED' and s.revision==0 and s.credits==(0,0,0,0),'new stock account not exact zero native marker')
        else:need(self.stock.matches(s),'native current stock head not exact durable journal')
        return Evidence(s,v['selected'],v['tick'],v['session'],v['profileSha'],v['phase'],p,gate_raw,gate_tag if type(gate_tag)is str else gate_tag.hex())

class Spool:
    """Private latest actual native observations; read-only worker transport.
    No synthetic inventory, role or native phase. Authenticated prior active
    gate is recovered by exact digest from the issued worker source table."""
    def __init__(self,authority,root,*,explicit=False):
        from pathlib import Path
        import os,stat
        need(explicit is True and type(authority)is Authority and type(root)is type(Path()) and root.is_absolute() and root.resolve(strict=True)==root,'explicit private corrected stock snapshot source')
        st=root.stat();need(st.st_uid==os.geteuid() and stat.S_ISDIR(st.st_mode) and stat.S_IMODE(st.st_mode)==0o700,'private native stock snapshot root')
        self.authority,self.root,self.pin=authority,root,(st.st_dev,st.st_ino)
    def _root(self):
        import os,stat
        st=self.root.stat();need(self.root.resolve(strict=True)==self.root and (st.st_dev,st.st_ino)==self.pin and st.st_uid==os.geteuid() and stat.S_IMODE(st.st_mode)==0o700,'changed private native snapshot root')
    def read(self,owner,now):
        import os,stat,json
        from corrected_capture_population import canonical
        need(type(owner)is str and str(UUID(owner))==owner,'exact native stock owner');self._root();path=self.root/(owner+'.snapshot')
        fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
        try:
            before=os.fstat(fd);need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and before.st_uid==os.geteuid() and stat.S_IMODE(before.st_mode)==0o600 and 0<before.st_size<=66000,'private bounded native stock snapshot file')
            with os.fdopen(os.dup(fd),'rb') as f:data=f.read(66001)
            after=os.fstat(fd);current=path.stat(follow_symlinks=False)
            ident=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
            need(len(data)==before.st_size and ident(before)==ident(after)==ident(current),'changed actual native stock snapshot read')
        finally:os.close(fd)
        self._root();x=json.loads(data);need(type(x)is list and len(x)==2 and x[0]=='ORIGINS-STAGE33-CORRECTED-CAPTURE-NATIVE-SNAPSHOT-FILE-V1' and canonical(x)==data and set(x[1])=={'raw','tag'},'wrong actual native stock snapshot envelope')
        raw=bytes.fromhex(x[1]['raw']);tag=bytes.fromhex(x[1]['tag']);need(raw.hex()==x[1]['raw'] and tag.hex()==x[1]['tag'],'noncanonical native snapshot wire')
        v=auth(raw,tag,self.authority.key,DOMAIN);need(v['owner']==owner and hashid(v['gateSha']),'foreign native stock owner/gate')
        gate=self.authority.actor.pop.j.db.execute('SELECT actor,expires,raw,mac FROM corrected_capture_actor_gate_issued WHERE sha=?',(v['gateSha'],)).fetchone()
        need(gate is not None and gate[0]==UUID(owner).hex and gate[1]>=now,'actual native actor gate no longer current')
        return self.authority.verify(raw,tag,gate[2],gate[3],now)
    def exact_reserved(self,plan,now):
        try:
            v=self.read(plan.owner,now);return v.phase=='RESERVED' and v.plan==plan
        except (ValueError,TypeError,KeyError,OSError):return False
    def exact_started(self,plan,now):
        try:
            v=self.read(plan.owner,now);return v.phase=='STARTED' and v.plan==plan
        except (ValueError,TypeError,KeyError,OSError):return False
    def exact_claimed(self,plan,now):
        try:
            v=self.read(plan.owner,now);return v.phase=='CLAIMED' and v.plan==plan
        except (ValueError,TypeError,KeyError,OSError):return False
