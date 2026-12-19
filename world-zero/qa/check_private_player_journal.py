"""Offline verifier of a trusted private server's player-event journal.

No collector is installed here and no build or console command is executed.
A MAC authenticates the configured recorder, not claims supplied by an untrusted recorder.
"""
import argparse
import hashlib
import hmac
import json
import math
from pathlib import Path
import re

ZERO='0'*64
ROOT=Path(__file__).resolve().parents[1]
ARCHIVE=(-90,76,-101)
COURTS={'articuno':(1,(-1176,116,-502)),'zapdos':(2,(672,79,290)),'moltres':(3,(-896,104,673))}
LENS=((-1448,123,-1902),(-1456,123,-1890),(-1444,123,-1890),(-1430,125,-1870))
XP=(0,1,3,6,10,15,21,28,36,45)
PLAYABLE_CLASSES=frozenset(range(1,6))
RESERVED_GUARDIAN=6
WORLD='minecraft:overworld'
HEX64=re.compile('[0-9a-f]{64}')
HEX32=re.compile('[0-9a-f]{32}')
HEX40=re.compile('[0-9a-f]{40}')
SOURCES={'open':'server-runtime-config','join':'server-authenticated-player','leave':'server-authenticated-player',
         'challenge':'server-challenge','intent':'player-network-command','death':'server-death-event',
         'respawn':'player-network-respawn','result':'server-readonly-observer','checkpoint':'server-run-seal'}

class Invalid(ValueError):pass

def need(condition,msg):
    if not condition:raise Invalid(msg)

def unique(pairs):
    out={}
    for k,v in pairs:
        need(k not in out,'duplicate JSON key')
        out[k]=v
    return out

def raw(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()

def read_json(s):
    return json.loads(s,object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(Invalid('nonfinite JSON')))

def int_range(x,lo,hi):return type(x)==int and lo<=x<=hi

def hexnum(x,pattern):return isinstance(x,str) and bool(pattern.fullmatch(x))

def near(spot,point,rad):
    return (isinstance(spot,list) and len(spot)==3 and
            all(type(v) in (int,float) and math.isfinite(v) and abs(v)<30_000_000 for v in spot)
            and math.dist(spot,(point[0]+.5,point[1],point[2]+.5))<=rad)

def dataset(root=ROOT):
    base=root/'encounters'/'starter'
    rows={}
    tags=(('placements.json',('moraine','reedglass','cinderline'),3),
          ('placements-level6.json',('iceglass','fulgar','blackglass'),6),
          ('placements-level10.json',('whiteout','thunderhead','ashencrown'),10))
    for file,sites,level in tags:
        m=json.loads((base/file).read_text())['rooms']
        need(set(m)==set(sites),'unexpected owned room sources')
        for j,k in enumerate(sites):
            room=m[k];realm=tuple(COURTS)[j];site=j+1+{3:0,6:3,10:6}[level]
            rows[k]={'realm':realm,'code':j+1,'site':site,'level':level,'anchors':room['anchors']}
    return rows

def within_expected(actual,expected):
    return type(actual)==int and actual==expected

def checks(rows):
    return ({f'arrival/{r}' for r in COURTS}|{f'class/{r}' for r in COURTS}
            |{f'room/{r}' for r in rows}|{'iceglass/align','lifecycle/rejoin','lifecycle/death','pair/isolation'})

class Verification:
    sources = SOURCES
    def __init__(self,trust,key,rows):
        need(set(trust)=={'schema','mode','run','source_revision','world_sha256','packset_sha256','collector'},
             'bad trusted run scope')
        need(trust['schema']=='origins/private-client-trust/1' and trust['mode'] in ('fixture','authenticated')
             and hexnum(trust['run'],HEX32) and hexnum(trust['world_sha256'],HEX64)
             and hexnum(trust['packset_sha256'],HEX64) and hexnum(trust['source_revision'],HEX40)
             and hexnum(trust['collector'],HEX32) and len(key)>=32,'missing scoped trust')
        self.t,self.key,self.rows=trust,key,rows
        self.seq=0;self.tick=-1;self.prev=ZERO;self.online={};self.seen_sessions=set()
        self.seen_challenges=set();self.challenge={};self.passed={};self.events={};self.sealed=False
        self.actor_classes={};self.closed_room_nonces=set()

    def submit(self,record):
        need(isinstance(record,dict) and set(record)=={'event','mac'},'bad record wrapper')
        e=record['event'];sig=record['mac']
        need(isinstance(e,dict) and set(e)=={'seq','run','prev','tick','type','source','payload'},'bad event shape')
        need(hexnum(sig,HEX64) and hmac.compare_digest(hmac.new(self.key,raw(e),hashlib.sha256).hexdigest(),sig),'invalid journal MAC')
        need(not self.sealed and e['run']==self.t['run'] and e['prev']==self.prev and int_range(e['seq'],1,100_000)
             and e['seq']==self.seq+1 and int_range(e['tick'],0,2**53-1) and e['tick']>=self.tick,'broken or replayed chain')
        kind=e['type']
        need(kind in self.sources and e['source']==self.sources[kind] and isinstance(e['payload'],dict),'source cannot prove this event')
        self.seq+=1;self.tick=e['tick'];self.prev=hashlib.sha256(raw(record)).hexdigest()
        need((self.seq==1)==(kind=='open'),'journal configuration ordering')
        getattr(self,'on_'+kind)(e['payload'])

    def on_open(self,p):
        need(set(p)=={'source_revision','world_sha256','packset_sha256','collector','mode','online_mode','secure_profiles','isolated','rcon','network_players'}
             and all(p[k]==self.t[k] for k in ('source_revision','world_sha256','packset_sha256','collector','mode'))
             and p['online_mode'] is True and p['secure_profiles'] is True and p['isolated'] is True
             and p['rcon'] is False and p['network_players'] is True,'server scope differs from trusted configuration')

    def identity(self,p):
        need(hexnum(p.get('actor'),HEX32) and hexnum(p.get('session'),HEX32),'bad pseudonym/session')
        return p['actor'],p['session']

    def still(self,p):
        a,s=self.identity(p);need(self.online.get(a)==s,'no matching authenticated online session')
        return a,s

    def on_join(self,p):
        a,s=self.identity(p)
        need(set(p)=={'actor','session','mojang_verified','transport','operator'}
             and p['mojang_verified'] is True and p['transport']=='network' and p['operator'] is False
             and s not in self.seen_sessions and a not in self.online,'ineligible login')
        self.online[a]=s;self.seen_sessions.add(s);self.events[self.seq]=('join',a,s)

    def on_leave(self,p):
        need(set(p)=={'actor','session'},'unexpected connection evidence fields')
        a,s=self.still(p);del self.online[a];self.events[self.seq]=('leave',a,s)

    def on_death(self,p):
        need(set(p)=={'actor','session'},'unexpected death evidence fields')
        a,s=self.still(p);self.events[self.seq]=('death',a,s)

    def on_respawn(self,p):
        need(set(p)=={'actor','session'},'unexpected respawn evidence fields')
        a,s=self.still(p);self.events[self.seq]=('respawn',a,s)

    def on_challenge(self,p):
        a,s=self.still(p); case=p.get('case');token=p.get('token');peer=p.get('peer')
        need(case in checks(self.rows) and case not in self.passed and hexnum(token,HEX32)
             and token not in self.seen_challenges and (peer is None or peer in self.online and peer!=a),'invalid case challenge')
        need(peer is not None if case=='pair/isolation' else peer is None,'unexpected peer assignment')
        for old,current in list(self.challenge.items()):
            if current['case']==case:del self.challenge[old]
        self.seen_challenges.add(token);self.challenge[token]={'case':case,'a':a,'s':s,'peer':peer,
            'peer_session':self.online.get(peer),'issued_seq':self.seq,'issued_tick':self.tick,'inputs':[]}

    def on_intent(self,p):
        a,s=self.still(p); c=self.challenge.get(p.get('token'));cmd=p.get('command')
        need(c and ((a,s)==(c['a'],c['s']) or (a,s)==(c['peer'],c['peer_session']))
                  and type(cmd)==str and len(cmd)<=50 and len(c['inputs'])<20,'intent outside challenge session')
        c['inputs'].append((a,cmd,self.tick))

    def on_result(self,p):
        a,s=self.still(p); token=p.get('token'); c=self.challenge.get(token); evidence=p.get('observed')
        need(c and a==c['a'] and c['case'] not in self.passed and isinstance(evidence,dict)
             and self.tick>c['issued_tick'] and (s==c['s'] or c['case']=='lifecycle/rejoin'),'no active matching challenge')
        case=c['case'];self.result(case,c,evidence)
        self.passed[case]=a;del self.challenge[token]

    def on_checkpoint(self,p):
        need(set(p)=={'final','completed'} and p['final'] is True
             and p['completed']==sorted(self.passed) and set(self.passed)==checks(self.rows)
             and len({self.passed['arrival/'+r] for r in COURTS})==3,'incomplete final account/coverage seal')
        self.sealed=True

    def checked_home(self,c,realm):
        need(self.passed.get(f'arrival/{realm}')==c['a'],'missing actual prior arrival for this actor')

    def result(self,case,c,e):
        intents=[command for _,command,_ in c['inputs']]
        need(e.get('world')==WORLD,'wrong dimension')
        mode,name=case.split('/')
        if mode=='arrival':
            code,home=COURTS[name]
            need(intents==['trigger owca_input set 1',f'trigger owca_input set {10*code}']
                 and near(e.get('before_feet'),ARCHIVE,6.1) and near(e.get('after_feet'),home,1.65)
                 and within_expected(e.get('realm_before'),0) and within_expected(e.get('realm_after'),code)
                 and int_range(e.get('protect'),1,80) and e.get('server_transfer')=='owca','missing actual realm transition')
        elif mode=='class':
            code,home=COURTS[name];self.checked_home(c,name)
            role=e.get('class');rejected=e.get('attempted_second_class')
            need(type(role) is int and role in PLAYABLE_CLASSES
                 and int_range(rejected,1,RESERVED_GUARDIAN) and role!=rejected
                 and intents==['trigger owpa_pick set 10',f'trigger owpa_pick set {role}',f'trigger owpa_pick set {rejected}']
                 and near(e.get('feet'),home,2.1) and within_expected(e.get('home'),code)
                 and within_expected(e.get('before_class'),0) and within_expected(e.get('after_second'),role)
                 and within_expected(e.get('level'),1) and within_expected(e.get('protect'),0)
                 and within_expected(e.get('slot1'),1),'missing actual class adoption/reselect rejection')
            self.actor_classes[c['a']]=role
        elif mode=='room':
            a=self.rows[name];self.checked_home(c,a['realm'])
            need(self.passed.get('class/'+a['realm'])==c['a'],'missing canonical class for this actor')
            need(intents==['trigger ocs_request set 1',*(['trigger ocs_request set 2']*3),'trigger ocs_request set 3']
                 and within_expected(e.get('realm'),a['code']) and within_expected(e.get('site'),a['site'])
                 and e.get('native_level_origin')=='verified-earned-character-progression'
                 and int_range(e.get('level'),a['level'],10)
                 and int_range(e.get('xp'),XP[e['level']-1],2**31-1) and int_range(e.get('nonce'),1,2**31-1)
                 and e['nonce'] not in self.closed_room_nonces
                 and within_expected(e.get('size'),1) and within_expected(e.get('role'),1)
                 and e.get('ordinary_walk') is True and e.get('no_reward_or_victory') is True
                 and e.get('closed') is True,'missing authoritative walk/ticket result')
            samples=e.get('samples')
            keys=('start','prepare','test','combine','return')
            need(isinstance(samples,list) and len(samples)==len(keys),'missing stage samples')
            for i,(sample,key) in enumerate(zip(samples,keys),1):
                stage=i if i<=4 else 4
                expected=near(sample.get('feet'),a['anchors'][key],2.8)
                need(expected and within_expected(sample.get('stage'),stage)
                     and int_range(sample.get('tick'),0,2**53-1) and sample['tick']>=c['inputs'][min(i-1,3)][2]
                     and sample['tick']<=self.tick,'unverified stage sample')
            need([s['tick'] for s in samples]==sorted(set(s['tick'] for s in samples))
                 and samples[-1]['tick']<=c['inputs'][-1][2],'incorrect phase or retreat timing')
            self.closed_room_nonces.add(e['nonce'])
        elif case=='iceglass/align':
            self.checked_home(c,'articuno')
            bits=e.get('readings')
            need(isinstance(bits,list) and len(bits)==2 and all(int_range(bit,0,1) for bit in bits),'missing private lens observations')
            expected=2 if bits[0]==bits[1] else 3
            feet=e.get('feet_history')
            need(intents==[*(['trigger owio_use set 1']*3),f'trigger owio_use set {expected}']
                 and isinstance(feet,list) and len(feet)==4 and all(near(v,p,.65) for v,p in zip(feet,LENS))
                 and e.get('actual_eye_hits')==['ground','west','east','rail']
                 and int_range(e.get('owzp_lv'),6,10) and e.get('level_source')=='owzp_lv' and within_expected(e.get('stage'),2)
                 and e.get('read_from_server') is True and e.get('dungeon_unchanged') is True,'missing actual lens proof')
        elif case=='pair/isolation':
            peer=c['peer']
            need(peer in self.online and self.online[peer]==c['peer_session']
                 and any(a==peer for a,_,_ in c['inputs']) and any(a==c['a'] for a,_,_ in c['inputs'])
                 and [(a,x) for a,x,_ in c['inputs']]==[(c['a'],'trigger ocs_request set 2'),(peer,'trigger ocs_request set 4')]
                 and int_range(e.get('actor_nonce'),1,2**31-1) and int_range(e.get('peer_nonce'),1,2**31-1)
                 and e['actor_nonce']!=e['peer_nonce'] and int_range(e.get('actor_stage_before'),0,3)
                 and within_expected(e.get('actor_stage_after'),e['actor_stage_before'])
                 and int_range(e.get('actor_realm'),1,3) and int_range(e.get('peer_realm'),1,3)
                 and e['actor_realm']!=e['peer_realm'] and e.get('foreign_advance_rejected') is True
                 and e.get('source_independent_online_pair') is True,'missing overlapping authenticated group isolation')
            realms=tuple(COURTS)
            self.checked_home(c,realms[e['actor_realm']-1])
            need(self.passed.get('arrival/'+realms[e['peer_realm']-1])==peer,'peer home not proven')
        elif case=='lifecycle/rejoin':
            a=c['a'];s=self.online.get(a)
            n=e.get('left_seq');m=e.get('joined_seq')
            need(int_range(n,c['issued_seq']+1,self.seq-1) and int_range(m,n+1,self.seq-1)
                 and self.events.get(n)==('leave',a,c['s']) and self.events.get(m)==('join',a,s) and s!=c['s']
                 and not intents and int_range(e.get('realm_before'),1,3)
                 and self.actor_classes.get(a) is not None
                 and within_expected(e.get('class_before'),self.actor_classes[a])
                 and within_expected(e.get('realm_after'),e['realm_before']) and within_expected(e.get('class_after'),e['class_before'])
                 and e.get('ticket_reissued_automatically') is False,'missing actual network reconnect')
            realm=tuple(COURTS)[e['realm_before']-1]
            self.checked_home(c,realm)
            need(self.passed.get('class/'+realm)==a,'prior canonical class not proven')
        elif case=='lifecycle/death':
            a=c['a'];s=c['s'];realm=e.get('realm')
            need(realm in COURTS,'missing realm provenance on death')
            self.checked_home(c,realm)
            n=e.get('death_seq');m=e.get('respawn_seq')
            need(int_range(n,c['issued_seq']+1,self.seq-1) and int_range(m,n+1,self.seq-1)
                 and self.events.get(n)==('death',a,s) and self.events.get(m)==('respawn',a,s)
                 and near(e.get('return_feet'),COURTS[realm][1],1.65)
                 and not intents and e.get('same_realm') is True and e.get('old_ticket_closed') is True
                 and int_range(e.get('old_nonce'),1,2**31-1) and e.get('post_nonce') is None
                 and int_range(e.get('death_count_before'),0,2**31-2)
                 and within_expected(e.get('death_count_after'),e['death_count_before']+1)
                 and e.get('no_console_kill_or_tp') is True,'missing actual player death/respawn and cancellation')

    def report(self):
        pending=sorted(checks(self.rows)-set(self.passed))
        return {'valid_chain':True,'scope':self.t['mode'],'authenticated_client_verified':
                self.t['mode']=='authenticated' and self.sealed and not pending,
                'fixture_verified':self.t['mode']=='fixture' and self.sealed and not pending,
                'events_checked':self.seq,'last_checkpoint':self.prev,'completed':sorted(self.passed),
                'pending':pending,'native_boss_verified':False,'reward_verified':False}

def check(path,trust,key,rows=None):
    v=Verification(trust,key,rows or dataset())
    need(path.stat().st_size<=16_000_000,'oversize journal')
    with path.open('rb') as f:
        for line in f:
            need(0<len(line)<=16000,'bad line length')
            v.submit(read_json(line))
    return v.report()

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('journal',type=Path)
    p.add_argument('--trusted-run',type=Path,required=True);p.add_argument('--key-file',type=Path,required=True)
    args=p.parse_args()
    try:report=check(args.journal,read_json(args.trusted_run.read_bytes()),args.key_file.read_bytes())
    except (ValueError,KeyError,TypeError,AttributeError,OSError):
        p.exit(2,'Rejected incomplete, inconsistent or unauthenticated journal; no player proof credited.\n')
    print(json.dumps(report,indent=2))
