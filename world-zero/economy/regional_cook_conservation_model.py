"""Exact linked-peer structural audit and simulated multi-site stock/XP conservation."""
from dataclasses import dataclass,field
from io import BytesIO
from zipfile import ZipFile
import json

import regional_cook_expansion as e
import regional_cook_linked_review as linked

@dataclass(frozen=True)
class Rules:
    realm:int;pools:tuple;cooldown:int;lease:int;hits:int;minimum:int;window:tuple;cost:int;xp:tuple;bonus:int
RULES={
    2:Rules(2,('rushwater_original','reedbank','southern_shelf'),700,80,2,6,(8,14),2,(6,8),6),
    3:Rules(3,('ember_original','ashfold','basalt_runoff','cinder_road'),840,96,3,5,(7,11),3,(8,10,12),8)}

@dataclass
class Pool:
    owner:int=0
    leave:int=0
    last:int=0
    due:int=0
    ready:int=0
    taps:int=0
    grade:int=1
    successes:list=field(default_factory=list)
    def release(self):
        self.owner=self.leave=self.last=self.due=self.taps=0;self.grade=1

@dataclass
class Player:
    id:int
    leave:int=0
    raw:dict=field(default_factory=dict)
    prepared:dict=field(default_factory=dict)
    witness:set=field(default_factory=set)
    first:set=field(default_factory=set)
    practice:dict=field(default_factory=dict)
    xp:int=0

class Simulation:
    """A source-matched command-transition model, not a Minecraft player test."""
    def __init__(self):
        self.now=0
        self.pools={r:{k:Pool() for k in rule.pools} for r,rule in RULES.items()}
    def advance(self,tick):
        if type(tick) is not int or tick<self.now:raise ValueError('world clock cannot rewind')
        self.now=tick
        for pools in self.pools.values():
            for node in pools.values():
                if node.owner and node.due<=tick:node.release()
                if node.ready and node.ready<=tick:node.ready=0
    def reload(self):
        for pools in self.pools.values():
            for node in pools.values():node.release()
    def hit(self,realm,site,player,tick,*,full=False,exact=True,marker_count=1,event_tick=None):
        self.advance(tick);rule=RULES[realm];pools=self.pools[realm];node=pools[site]
        observed=tick if event_tick is None else event_tick
        # Both original and expansion use a genuine native marker, exact
        # authenticated profile/empty hand/stance and 0..1 tick fresh attack.
        if not exact or marker_count!=1 or not (0<=tick-observed<=1) or node.ready:return None
        if node.owner==player.id and node.leave!=player.leave:node.release()
        if node.owner==0:
            if any(v.owner==player.id for k,v in pools.items() if k!=site):return None
            node.owner=player.id;node.leave=player.leave;node.last=tick;node.due=tick+rule.lease;node.taps=1
            return 'claim'
        if node.owner!=player.id or node.leave!=player.leave:return None
        delta=tick-node.last
        if delta<rule.minimum:return None
        bonus=int(rule.window[0]<=delta<=rule.window[1])
        if node.taps<rule.hits-1:
            node.taps+=1;node.grade+=bonus;node.last=tick;node.due=tick+rule.lease
            return 'intermediate'
        # Final failed delivery changes neither stored grade, shared cooldown,
        # raw stock nor global recipe witness.
        if full:return None
        q=node.grade+bonus;player.raw[realm,q]=player.raw.get((realm,q),0)+1
        player.witness.add(realm);node.ready=tick+rule.cooldown;node.successes.append((tick,player.id,q));node.release()
        return q
    def cook(self,realm,grade,player,*,full=False,fresh=True,valid=True):
        rule=RULES[realm];key=realm,grade
        if (not fresh or not valid or full or realm not in player.witness or not 1<=grade<=len(rule.xp)
                or player.raw.get(key,0)<rule.cost):return 0
        player.raw[key]-=rule.cost;player.prepared[key]=player.prepared.get(key,0)+1
        player.practice[realm]=min(3,player.practice.get(realm,0)+1)
        award=rule.xp[grade-1]+(rule.bonus if realm not in player.first else 0);player.first.add(realm)
        old=player.xp;player.xp=min(576,old+award);return player.xp-old

def audit_linked(raw,originals):
    """Refuse substituted peers; audit actual emitted reciprocal and paid paths."""
    with ZipFile(BytesIO(raw)) as z:
        manifest=json.loads(z.read('Linked-Review-Proof.json'))
        members={k.removeprefix('REVIEW_ONLY/'):z.read(k) for k in z.namelist() if k.startswith('REVIEW_ONLY/')}
    e.need(manifest['active'] is False and {k:e.h(v) for k,v in members.items()}==manifest['members'],'wrong linked review member set')
    extra=members['ORIGINS-Regional-Cook-Expansion-OFF.zip'];e.need(e.h(extra)==linked.EXPANSION,'expansion replaced')
    with ZipFile(BytesIO(extra)) as z:add={k:z.read(k).decode() for k in z.namelist()}
    audits={}
    for realm,rule in RULES.items():
        b=e.BASES[realm];peer=members[linked.NAMES[realm]]
        e.need(e.h(originals[realm])==e.PINS[realm] and peer==e.link_base(originals[realm],realm),'linked original peer differ')
        with ZipFile(BytesIO(peer)) as z:f={k:z.read(k).decode() for k in z.namelist()}
        meta=json.loads(f['origins-rushwater-siltbud-cook.json' if realm==2 else 'origins-ember-scrape-sootcap-cook.json'])
        e.need(meta['stockPerSuccess']==1 and meta['cooldown']==rule.cooldown and meta['lease']==rule.lease
               and meta['qualityWindowTicks']==list(rule.window) and meta['cookCosts']==[rule.cost]*len(rule.xp),'authored Cook recipe or resource cadence changed')
        e.need('expansion_link' in '\n'.join(f) and f[b.B+'expansion_link.mcfunction']=='return 1\n','reciprocal peer handshake absent')
        first=f[b.B+'node/take.mcfunction'];e.need(f'unless function {e.NS}:lease/{realm}/original' in first,'original can bypass expansion lease')
        for s in [x for x in e.SITES if x.realm==realm]:
            path=f'data/{e.NS}/function/{s.key}/'
            t=add[path+'take.mcfunction'];claim=add[path+'first.mcfunction']
            e.need(f'#site {b.OWNER} = @s owze_id if score #site {b.DUE} matches 1..' in claim,'expansion can bypass original lease')
            e.need(f'owcse_ready {rule.cooldown}' in t and f'operation @s {b.WITNESS} = @s owze_id' in t,'expanded payout/cooldown changed')
        for q,award in enumerate(rule.xp,1):
            order=f[b.B+f'cook/order/{q}.mcfunction'];aw=f[b.B+f'cook/award/{q}.mcfunction']
            debit=f'run clear @s {b.stock(q)} {rule.cost}'
            e.need(debit in order and order.index(debit)<order.index(f'function {b.NS}:cook/deliver/{q}')<order.index(f'function {b.NS}:cook/award/{q}'),
                   'paid recipe debit/delivery/award boundary changed')
            e.need(f'scoreboard players set @s {b.GAIN} {award}' in aw and
                f'if score @s {b.FIRST} matches 0 run scoreboard players add @s {b.GAIN} {rule.bonus}' in aw,
                'exact paid Cook XP changed')
        audits[str(realm)]={'linkedPeerSha256':e.h(peer),'originalSha256':e.h(originals[realm]),'pools':rule.pools,
                            'cooldown':rule.cooldown,'cost':rule.cost,'xpByGrade':rule.xp,'firstBonus':rule.bonus}
    return audits
