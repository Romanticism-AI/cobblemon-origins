"""Independent stage33 nine-node talent budget review, no native spend or effects.
It consumes the same acknowledged XP projection exactly once and conserves one
point per level across all nine nodes. This proposed alternate is NOT a second
writer of the active four-node profile; public mounting stays denied."""
from dataclasses import dataclass,asdict
from hashlib import sha256
from pathlib import Path
from uuid import UUID
import json,sqlite3,sys
from cadence import require,Refused,Conflict
from fifty_scope import FiftyPopulation
from fifty_hunt_xp import _XP,Profile
from reward_outbox import encoded
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'combat'))
NODES=tuple(range(2,11));REQUIRES={3:2,5:4,6:5,8:7,9:8};ROLES={1,2,3,4,5};DOMAIN='ORIGINS/STAGE33/NINE-POINT-ALTERNATE/1'
class TalentAuthority:
    def review(self,scope,kind,payload):return False
@dataclass(frozen=True)
class TalentState:
    owner:str;realm:str;role:int;xp:int;level:int;choices:tuple;points:int;revision:int;lastXpClaim:str|None
    def valid(self):
        from hunt_progression import level as xp_level
        selected=dict(self.choices)
        return (len(selected)==len(self.choices) and self.role in ROLES and 3<=self.xp<=45 and self.level==xp_level(self.xp)
            and all(t in NODES and t<=self.level and v in (1,2) for t,v in selected.items())
            and all(t not in selected or parent in selected for t,parent in REQUIRES.items())
            and self.points==self.level-1-len(selected) and self.points>=0 and self.revision>=0)
def load(raw):
    d=json.loads(raw);d['choices']=tuple(tuple(x) for x in d['choices']);s=TalentState(**d);require(s.valid(),'invalid durable alternate talent budget');return s
def save(s):require(s.valid(),'nine-point conservation violated');return encoded(asdict(s))
def open_live(*args,**kwargs):raise PermissionError('nine-point alternate requires independent native talent ownership, no legacy writer and all effects verified')
class _Budget:
    def __init__(self,xp,authority):
        require(type(xp) is _XP and type(xp.x) is FiftyPopulation and isinstance(authority,TalentAuthority),'exact stage33 independent alternate')
        self.x=xp.x;self.a=authority
        with self.x._tx() as tx:
            tx.execute('CREATE TABLE IF NOT EXISTS fifty_talent_head(owner TEXT PRIMARY KEY,payload TEXT NOT NULL,digest TEXT NOT NULL)')
            tx.execute('''CREATE TABLE IF NOT EXISTS fifty_talent_event(owner TEXT NOT NULL,token TEXT NOT NULL,kind TEXT NOT NULL,request TEXT NOT NULL,result TEXT NOT NULL,
                PRIMARY KEY(owner,token),FOREIGN KEY(owner) REFERENCES fifty_talent_head(owner))''')
            tx.execute('CREATE TABLE IF NOT EXISTS fifty_talent_xp(claim TEXT PRIMARY KEY REFERENCES fifty_xp_projection(claim),owner TEXT NOT NULL)')
    def _ok(self,kind,payload):
        try:approved=self.a.review(self.x.scope,kind,payload)
        except Exception as e:raise Refused('independent alternate authority unavailable') from e
        require(approved is True,'no independent alternate authorization')
    def _head(self,tx,owner):
        row=tx.execute('SELECT payload,digest FROM fifty_talent_head WHERE owner=?',(owner,)).fetchone()
        require(row is not None and sha256(row['payload'].encode()).hexdigest()==row['digest'],'missing or damaged alternate talent head')
        s=load(row['payload']);require(s.owner==owner,'alternate profile owner differs');return s
    def _set(self,tx,s):
        raw=save(s);tx.execute('UPDATE fifty_talent_head SET payload=?,digest=? WHERE owner=?',(raw,sha256(raw.encode()).hexdigest(),s.owner))
    def adopt_fresh(self,p):
        require(type(p) is Profile and p.valid() and p.world==self.x.scope.world and p.class_id in ROLES and p.xp==3 and p.level==3 and p.points==2 and p.talents==(0,0,0,0) and p.revision==0,'only genuinely fresh post-starter budget; no legacy talent migration')
        s=TalentState(p.owner.hex,p.realm,p.class_id,p.xp,p.level,(),p.points,0,None);raw=save(s);self._ok('FRESH_ALTERNATE_NO_LEGACY_WRITER',encoded([DOMAIN,self.x.scope_fields,raw]))
        with self.x._tx() as tx:
            found=tx.execute('SELECT 1 FROM fifty_talent_head WHERE owner=?',(s.owner,)).fetchone();require(found is None,'alternate already has durable head')
            tx.execute('INSERT INTO fifty_talent_head VALUES(?,?,?)',(s.owner,raw,sha256(raw.encode()).hexdigest()))
        return s
    def apply_xp(self,owner,claim,revision):
        require(type(owner) is UUID and type(claim) is str and len(claim)==64 and type(revision) is int and revision>=0,'exact native projection identity')
        uid=owner.hex
        with self.x._tx() as tx:
            head=self._head(tx,uid);old=tx.execute('SELECT owner FROM fifty_talent_xp WHERE claim=?',(claim,)).fetchone()
            if old:
                require(old['owner']==uid,'XP claim already used elsewhere');return head
            row=tx.execute('SELECT * FROM fifty_xp_projection WHERE claim=?',(claim,)).fetchone()
            require(row is not None and row['state']=='ACKNOWLEDGED' and row['save_digest'] and row['owner']==uid and head.revision==revision,'no exact acknowledged XP or wrong head revision')
            before,after=json.loads(row['before']),json.loads(row['projection']);require((before['xp'],before['level'],before['realm'],before['class_id'])==(head.xp,head.level,head.realm,head.role),'XP projection changes original level/class/realm or sequence')
            proposal=TalentState(uid,head.realm,head.role,after['xp'],after['level'],head.choices,after['level']-1-len(head.choices),head.revision+1,claim);current=save(head);raw=save(proposal)
        self._ok('ABSOLUTE_ACKNOWLEDGED_XP_NO_ADDITIONAL_AWARD',encoded([DOMAIN,self.x.scope_fields,claim,current,raw]))
        with self.x._tx() as tx:
            head2=self._head(tx,uid);require(save(head2)==current,'alternate talent head changed')
            row2=tx.execute('SELECT state,save_digest FROM fifty_xp_projection WHERE claim=?',(claim,)).fetchone();require(row2 is not None and row2['state']=='ACKNOWLEDGED' and row2['save_digest']==row['save_digest'],'native XP acknowledgement changed')
            tx.execute('INSERT INTO fifty_talent_xp VALUES(?,?)',(claim,uid));self._set(tx,proposal)
        return proposal
    def choose(self,owner,token,revision,node,branch):
        require(type(owner) is UUID and type(token) is str and len(token)==64 and all(c in '0123456789abcdef' for c in token) and type(revision) is int and type(node) is int and node in NODES and type(branch) is int and branch in (1,2),'exact alternate node command')
        uid=owner.hex;request=encoded([revision,node,branch])
        with self.x._tx() as tx:
            old=tx.execute('SELECT request,result FROM fifty_talent_event WHERE owner=? AND token=?',(uid,token)).fetchone()
            if old:
                require(old['request']==request,'talent token reused for another choice');return load(old['result'])
            head=self._head(tx,uid);selected=dict(head.choices)
            require(head.revision==revision and head.points>0 and head.level>=node and node not in selected and (node not in REQUIRES or REQUIRES[node] in selected),'node locked, already spent or stale profile')
            selected[node]=branch;updated=TalentState(uid,head.realm,head.role,head.xp,head.level,tuple(sorted(selected.items())),head.points-1,head.revision+1,head.lastXpClaim);before=save(head);after=save(updated)
        self._ok('PROPOSED_ONLY_CHOICE_NO_LEGACY_WRITER',encoded([DOMAIN,self.x.scope_fields,token,request,before,after]))
        with self.x._tx() as tx:
            require(save(self._head(tx,uid))==before,'alternate talent head changed before choice')
            tx.execute('INSERT INTO fifty_talent_event VALUES(?,?,?,?,?)',(uid,token,'CHOOSE',request,after));self._set(tx,updated)
        return updated
