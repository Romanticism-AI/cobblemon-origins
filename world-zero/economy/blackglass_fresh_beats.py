"""Exact OFF Blackglass timing cue and native hit-window replacement. No stock/grade rebalance."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo

PIN='24b05644caff36b1b63fe0e12a32f6ffa5c3bb887f541e2eeb89d653238c2a92'
NS='origins_canonical_blackglass'
F=f'data/{NS}/function/'
SITES=('basalt_shoulder','calcite_rib','dry_fan')
EVENT='owxb_event'; AGE='owxb_age'; LEAVES='owxb_leave'; HELD='owxb_cleft'
OLD_NS='owxb_'
WINDOW=(8,14)
CUES=(8,11,13)
CLOCK='owxb_now'


def need(ok,why):
    if not ok:raise ValueError(why)


def read(raw,pin):
    need(sha256(raw).hexdigest()==pin,'exact V5/V7 Blackglass source required')
    with ZipFile(BytesIO(raw)) as z:
        need(len(set(z.namelist()))==len(z.namelist()),'duplicate Blackglass member')
        return {key:z.read(key) for key in z.namelist()}


def build(raw):
    files=read(raw,PIN)

    def get(k):return files[F+k+'.mcfunction'].decode().splitlines()
    def put(k,rows):
        p=F+k+'.mcfunction';need(p in files,'missing exact node')
        files[p]=('\n'.join(rows)+'\n').encode()
    def replace(rows,old,new):
        need(rows.count(old)==1,'exact native source boundary changed: '+old)
        at=rows.index(old);rows[at:at+1]=new
    def guard(x):return f'execute unless {x} run return 0'
    def call(k):return f'function {NS}:{k}'
    def op(a,o,p,b,c):return f'scoreboard players operation {a} {o} {p} {b} {c}'
    def setv(a,o,n):return f'scoreboard players set {a} {o} {n}'

    load=get('load')
    need(not any(f' {o} ' in v for v in load for o in (EVENT,AGE,LEAVES,HELD)), 'objectives occupied')
    i=load.index('scoreboard players set #armed owxb_gate 0')
    load[i:i]=[f'scoreboard objectives add {o} dummy' for o in (EVENT,AGE,HELD)]+[
        f'scoreboard objectives add {LEAVES} minecraft.custom:minecraft.leave_game']
    put('load',load)
    replace(swing:=get('swing'),op('@s','owxb_next','=','#global',CLOCK),[op('@s','owxb_next','=','#global',EVENT)])
    put('swing',swing)

    for k in SITES:
        a='#'+k
        node=get('node/'+k)
        old_cue=next(x for x in node if ' run particle minecraft:crit ' in x)
        need('owxb_phase matches 0 ' in old_cue and f'{a} owxb_delta matches 8..14' in old_cue,
             'unexpected original quality cue')
        owner=f'as @a[distance=..7,gamemode=adventure,scores={{owz_realm=3}}] if score @s owrh_id = {a} owxb_owner if score @s {LEAVES} = {a} {HELD}'
        pre=f'execute if score {a} owxb_owner matches 1.. if score {a} owxb_delta matches '
        flashes=[f'{pre}6 {owner} run particle minecraft:small_flame ~ ~0.55 ~ 0.04 0.06 0.04 0 1 normal @s']
        flashes.extend(f'{pre}{t} {owner} run particle minecraft:crit ~ ~0.6 ~ 0.07 0.10 0.07 0 2 normal @s' for t in CUES)
        replace(node,old_cue,flashes)
        attack=next(x for x in node if 'attack on attacker' in x)
        need(attack.startswith('execute if data entity @s attack on attacker if entity @s[')
             and attack.endswith('run '+call('hit/'+k)) and 'nbt={DeathTime:0s}' in attack,'exact native attack selector changed')
        fresh=attack.replace('if data entity @s attack on attacker','if data entity @s attack.timestamp if score #global '+AGE+
            ' matches 0..1 on attacker').replace('nbt={DeathTime:0s}','nbt={OnGround:1b,DeathTime:0s}')
        fresh=fresh.replace('] if function origins_canonical_class:','] unless entity @s[nbt={Health:0.0f}] if function origins_canonical_class:')
        need('unless entity @s[nbt={Health:0.0f}]' in fresh,'live actor selector not applied')
        replace(node,attack,[
            setv('#global',EVENT,-1),setv('#global',AGE,-1),
            f'execute if data entity @s attack.timestamp store result score #global {EVENT} run data get entity @s attack.timestamp 1',
            f'execute if score #global {EVENT} matches 0.. run '+op('#global',AGE,'=','#global',CLOCK),
            f'execute if score #global {EVENT} matches 0.. run '+op('#global',AGE,'-=','#global',EVENT),
            fresh])
        # No stale marker exception sticks globally. Cue comes from retained
        # processing-time visual delta; strike classification below is stamped.
        need(node[-1]=='execute if data entity @s attack run data remove entity @s attack','do not retain attack')
        node.extend((setv('#global',AGE,-1),setv('#global',EVENT,-1)))
        put('node/'+k,node)

        hit=get('hit/'+k)
        wear=next(x for x in hit if 'owrh_uses3 matches 3..12' in x)
        at=hit.index(wear)
        hit[at:at]=[
            guard(f'score #global {AGE} matches 0..1'),
            guard(f'score #global {EVENT} matches 0..'),
            f'scoreboard players add @s {LEAVES} 0',
            f'execute if score {a} owxb_owner matches 1.. if score {a} owxb_owner = @s owrh_id unless score {a} {HELD} = @s {LEAVES} run '+call('release/'+k),
            op(a,'owxb_delta','=','#global',EVENT),op(a,'owxb_delta','-=',a,'owxb_last'),
        ]
        replace(hit,f'execute if score @s owxb_next > #global {CLOCK} run return 0',[
            f'execute if score @s owxb_next > #global {EVENT} run return 0'])
        claim=op(a,'owxb_owner','=','@s','owrh_id')
        replace(hit,claim,[claim,op(a,HELD,'=','@s',LEAVES)])
        replace(hit,op(a,'owxb_last','=','#global',CLOCK),[op(a,'owxb_last','=','#global',EVENT)])
        prose=next(x for x in hit if 'Three hits harvest' in x)
        replace(hit,prose,[prose.replace('Work the node again when the sparks appear. Three hits harvest; the sparks mark the quality window.',
          'Tap at white sparks. The amber spark is an early cue, not the quality window.')])
        put('hit/'+k,hit)

        release=get('release/'+k)
        release.append(setv(a,HELD,0))
        put('release/'+k,release)
        harvest=get('harvest/'+k)
        exact=guard(f'score {a} owxb_owner = @s owrh_id')
        replace(harvest,exact,[exact,guard(f'score {a} {HELD} = @s {LEAVES}'),
          guard(f'score #global {AGE} matches 0..1')])
        need(guard('score @s owrh_uses3 matches 3..12') in harvest
             and f'scoreboard players add {a} owxb_due 700' in harvest
             and 'scoreboard players remove @s owrh_uses3 3' in harvest
             and call('profession/award') in harvest,'exact paid producer authority changed')
        put('harvest/'+k,harvest)

    files['origins-blackglass-fresh-beats.json']=json.dumps({
        'schema':'origins/blackglass-fresh-beats/1','exactReplacedPack':PIN,
        'affectedNodes':SITES,'originalQualityWindowTicks':WINDOW,'privateWhiteCueTicks':CUES,
        'privatePreCueTick':6,'timestampMaxObservationDelay':1,'stockPerPaidCut':1,
        'paidWear':3,'sharedCooldownTicks':700,'noExperienceChange':True,'noNewResource':True,
        'active':False,'nativePlayed':False,'longClockMigration':False},
        sort_keys=True,separators=(',',':')).encode()+b'\n'
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for k,v in sorted(files.items()):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('exact_pack',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();body=build(a.exact_pack.read_bytes())
    with a.out.open('xb') as f:f.write(body)
    print(sha256(body).hexdigest())


if __name__=='__main__':main()
