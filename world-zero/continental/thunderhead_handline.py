"""Exact optional Stormcut handline on the canonical Zapdos approach."""
import argparse
from collections import deque,defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile,ZIP_DEFLATED,ZipInfo
import zlib

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'platform'))
from offline_anvil import parse_chunk

JOB='02b3722bb0acf53d6a2ea2371a30f9c69217aad5615bb8b4675183f1ec30a81c'
PROOF='7c3f2befb3569fddc53597c3b1e26d74371830e2431db9aadeb3981d986ae3b4'
HOSTED='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
REGION='50310239213132bb100774c72d2263262e3a62bf3e2db87bea4f5b51e38cb3a0'
NS='origins_stormcut'
CTL='owhl_ctl'
USE='owhl_use'
GUIDE='owhl_guide'
LADDER='minecraft:ladder[facing=south,waterlogged=false]'
RUNGS=((2044,138,-975),(2044,139,-975))
LOW=RUNGS[0]
TOP=(2044,140,-976)
ROAD=(2044,142,-980)
CONTACT=(1963,137,-918)   # Canonical Array contact, which the handline never touches.
WEIGHTS={  # Exact support/approach/landing and three natural ridge steps.
    (2044,137,-975):'tuff',(2044,138,-976):'andesite',(2044,139,-976):'tuff',
    (2044,136,-974):'tuff',(2044,140,-977):'tuff',(2044,141,-978):'tuff',
    (2044,141,-979):'polished_tuff',(2044,141,-980):'polished_tuff',
}
GUARDS={**WEIGHTS,
   **{(x,137,-975):'tuff' for x in (2043,2045)},
   **{(x,139,-976):'tuff' for x in (2043,2045)},
}
AIR=tuple((x,y,z) for x in (2043,2044,2045) for y,z in
          ((138,-975),(139,-975),(140,-975),(141,-975),(140,-976),(141,-976),(142,-976)))
AUTH=('owca_gate','owpa_gate')

def pin(path,digest):
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=digest:
        raise ValueError('Unreviewed exact handline source: '+path.name)
    return raw

def native_cells(archive,coords):
    with ZipFile(archive) as z:
        b=z.read('ORIGINS-Private-Rehearsal/region/r.3.-2.mca')
    if sha256(b).hexdigest()!=REGION:
        raise ValueError('Unreviewed native approach region')
    cache={}
    out={}
    for x,y,z in coords:
        cx,cz=x//16,z//16
        if (cx//32,cz//32)!=(3,-2):raise ValueError('Out of reviewed region')
        if (cx,cz) not in cache:
            i=((cx%32)+(cz%32)*32)*4
            offset=int.from_bytes(b[i:i+3],'big')*4096
            count=b[i+3]
            size=int.from_bytes(b[offset:offset+4],'big')
            if offset<8192 or offset+count*4096>len(b) or not 2<=size<=count*4096-4 or b[offset+4]!=2:
                raise ValueError('Unexpected reviewed chunk encoding')
            payload=zlib.decompress(b[offset+5:offset+4+size])
            cache[cx,cz]=parse_chunk(payload,cx,cz)
        out[x,y,z]=cache[cx,cz].get((x%16,y,z%16),'minecraft:air').removeprefix('minecraft:')
    return out

def verify(job,proof,archive):
    job=json.loads(pin(job,JOB))
    p=json.loads(pin(proof,PROOF))
    pin(archive,HOSTED)
    if job['job_id']!='storm_12' or p['realm']!='zapdos' or p['end']!=[1971,143,-918] or list(ROAD) not in p['route']:
        raise ValueError('Exact Stormcut connector source changed')
    if any(c['realm']!='zapdos' for c in job['chunks']):
        raise ValueError('Outside reviewed owner')
    b={(16*c['cx']+x,y,16*c['cz']+z): mat for c in job['chunks']
       for x,z,lo,hi,mat in c['columns'] for y in range(lo,hi+1)}
    footprint={**GUARDS,**{q:'air' for q in AIR}}
    for y,z in [(137,-974),(141,-977),(142,-978),(142,-979),(142,-980)]:
        for i in range(2):footprint[2044,y+i,z]='air'
    native=native_cells(archive,footprint)
    if native!=footprint or any(b.get(q,'air')!=m for q,m in footprint.items()):
        raise ValueError(('Native and authored support, clear landing or catch changed',
                          {q:(m,native.get(q),b.get(q,'air')) for q,m in footprint.items() if native.get(q)!=m or b.get(q,'air')!=m}))
    floors=defaultdict(set)
    for x,y,z in b:
        if (x,y+1,z) not in b and (x,y+2,z) not in b:floors[x,z].add(y+1)
    def walk(start,target):
        work=deque([start]);parent={start:None}
        while work:
            x,y,z=q=work.popleft()
            if q==target:break
            for u,v in [(x-1,z),(x+1,z),(x,z+1),(x,z-1)]:
                for h in floors[u,v]:
                    d=(u,h,v)
                    if d in parent or abs(h-y)>1 or (h>y and (x,y+2,z) in b) or (h<y and (u,h+2,v) in b):continue
                    parent[d]=q;work.append(d)
        if target not in parent:raise ValueError('No independent walk')
        q=target;route=[]
        while q is not None:
            route.append(q);q=parent[q]
        return route[::-1]
    detour=walk(LOW,TOP)
    if len(detour)-1!=33 or len(walk(TOP,LOW))-1!=33:
        raise ValueError(('Unexpected ordinary ascent detour',len(detour)-1))
    upper=walk(TOP,ROAD)
    # A conservative 3-column strip catches misalignment or a dropped handline;
    # measured drop at the ladder's center is exactly two blocks.
    for x in (2043,2044,2045):
        if 138 not in floors[x,-975] or 140 not in floors[x,-976]:
            raise ValueError('Lost lateral dry catch/landing')
    if max(a for a in range(138,144) if b.get((2044,a,-976)) is not None)!=139:
        raise ValueError('Unexpected overhang at the crest')
    return {'schema':'origins/private-stormcut-handline/1','exact_hosted_archive_sha256':HOSTED,
       'approach_proof_sha256':PROOF,'storm12_job_sha256':JOB,'native_region_sha256':REGION,
       'stage':'optional exterior approach, westward to Weather Chart Hall; no room authority',
       'two_reserved_air_cells':RUNGS,'low_catch':LOW,'upper_landing':TOP,'ridge_road':ROAD,'array_contact':CONTACT,
       'ordinary_ascent_without_ladder_steps':len(detour)-1,'ordinary_slope_route':detour,
       'ladder_rise':2,'normal_drop_catch_rise':2,'upper_dry_route':upper,
       'no_walkway_removed':True,'initially_off':True,'persistent_progress':False,
       'introduces_damage':False,'native_client_tested':False}

def pack(job,proof,archive):
    evidence=verify(job,proof,archive); files={}
    def obj(p,o):files[p]=(json.dumps(o,sort_keys=True,separators=(',',':'))+'\n').encode()
    def fn(p,*lines):files[f'data/{NS}/function/{p}.mcfunction']=('\n'.join(lines)+'\n').encode()
    def xyz(q):return ' '.join(map(str,q))
    def call(n):return 'function '+NS+':'+n
    def need(q):return 'execute unless '+q+' run return 0'
    def say(s,color='aqua'):return 'tellraw @s '+json.dumps({'text':s,'color':color},separators=(',',':'))
    def active():return f'score #armed {CTL} matches 1'
    auth=tuple(f'score #armed {gate} matches 1' for gate in AUTH)
    scope='gamemode=adventure,scores={owz_realm=2,owpa_home=2,owpa_slot1=1,owzp_class=1..5,owzp_lv=6..10,owca_death=0},nbt={DeathTime:0s}'
    sel=f'@a[x=2044.5,y=139,z=-975.5,distance=..7,{scope}]'
    def stance(p):
        x,y,z=p
        grounded=scope.replace('DeathTime:0s','DeathTime:0s,OnGround:1b')
        return f'@s[x={x+.5},y={y},z={z+.5},distance=..0.79,{grounded}]'
    near='@a[x=2044.5,y=139,z=-975.5,distance=..4]'
    obj('pack.mcmeta',{'pack':{'pack_format':48,'description':'Stormcut Handline (Private OFF)'}})
    obj('origins-stormcut-evidence.json',evidence)
    for k in ('load','tick'):obj(f'data/minecraft/tags/function/{k}.json',{'values':[NS+':'+k]})
    fn('load',f'scoreboard objectives add {CTL} dummy',f'scoreboard objectives add {USE} trigger',
       f'scoreboard objectives add {GUIDE} dummy',f'scoreboard players set #armed {CTL} 0',
       f'scoreboard players add #owned {CTL} 0',f'scoreboard players reset * {USE}',f'scoreboard players reset * {GUIDE}')
    fn('operator/arm',*(need(q) for q in auth),f'scoreboard players set #armed {CTL} 1','return 1')
    fn('operator/disarm',f'scoreboard players set #armed {CTL} 0',
       f'scoreboard players reset * {USE}',f'scoreboard players reset * {GUIDE}',
       'execute in minecraft:overworld run '+call('retract/safe'),'return 1')
    fn('tick',f'execute unless {active()} in minecraft:overworld run return run '+call('retract/safe'),
       *(f'execute unless {q} run return run '+call('operator/disarm') for q in auth),
       f'execute as @a[scores={{{GUIDE}=1}}] at @s unless dimension minecraft:overworld run '+call('leave'),
       f'execute in minecraft:overworld as @a[scores={{{GUIDE}=1}}] at @s if dimension minecraft:overworld unless entity @s[x=2044.5,y=139,z=-975.5,distance=..7,{scope}] run '+call('leave'),
       f'execute in minecraft:overworld as {sel} at @s if dimension minecraft:overworld run '+call('player'))
    fn('leave',f'scoreboard players reset @s {GUIDE}',f'scoreboard players reset @s {USE}')
    fn('player',f'execute unless score @s {GUIDE} matches 1 run '+call('guide'),
       f'execute if score @s {USE} matches 1 run '+call('request'),
       f'scoreboard players set @s {USE} 0',f'scoreboard players enable @s {USE}')
    fn('guide',f'scoreboard players set @s {GUIDE} 1',
       'tellraw @s '+json.dumps([{'text':'Stormcut Handline: the longer footpath stays open. At either landing, '},
           {'text':'[Unfold the handline]','color':'aqua','clickEvent':{'action':'run_command','value':f'/trigger {USE} set 1'}},
           {'text':' for a short two-rung climb between the dry catch bench and the upper ridge.'}],separators=(',',':')))
    fn('request',need(active()),*(need(q) for q in auth),need('dimension minecraft:overworld'),
       f'execute unless entity {stance(LOW)} unless entity {stance(TOP)} run return run '+say('Stand on the tuff landing at the base or top of the cut to unfold the handline.','yellow'),
       f'execute if score #owned {CTL} matches 1 run return run '+say('The handline is already unfolded. Climb it or stay on the longer footpath.'),
       f'execute unless {call("shape")} run return run '+say('The handline cannot be opened safely here. Use the longer footpath.','yellow'),
       call('deploy'))
    fn('shape',*(need(f'loaded {xyz(q)}') for q in RUNGS),
       *(need(f'block {xyz(q)} minecraft:{m}') for q,m in GUARDS.items()),
       *(need(f'block {xyz(q)} minecraft:air') for q in AIR),'return 1')
    fn('deploy',need(active()),need(call('shape')),
       f'scoreboard players set #owned {CTL} 1',
       *(f'setblock {xyz(q)} {LADDER} keep' for q in RUNGS),
       f'execute if block {xyz(RUNGS[0])} {LADDER} if block {xyz(RUNGS[1])} {LADDER} run return run '+
          say('Stormcut Handline unfolded. Face the wall to climb; the lower footpath still reaches the ridge.'),
       f'scoreboard players set #armed {CTL} 0',
       say('The handline did not unfold fully. Step away and take the footpath.','yellow'))
    fn('retract/safe',need(f'score #owned {CTL} matches 1'),
       *(need(f'loaded {xyz(q)}') for q in RUNGS),f'execute if entity {near} run return 0',
       *(f'execute if block {xyz(q)} {LADDER} run setblock {xyz(q)} minecraft:air replace' for q in RUNGS),
       f'scoreboard players set #owned {CTL} 0','return 1')
    return files,evidence

def export(job,proof,archive,output):
    files,report=pack(job,proof,archive)
    with ZipFile(output,'x',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for k,v in sorted(files.items()):
            i=ZipInfo(k,(2024,1,1,0,0,0));i.compress_type=ZIP_DEFLATED
            z.writestr(i,v)
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('job','proof','archive','output'):p.add_argument(k,type=Path)
    a=p.parse_args()
    print(json.dumps(export(a.job,a.proof,a.archive,a.output),indent=2))
