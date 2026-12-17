"""Compile the private Cinderline Lost Return Survey against exact canonical terrain."""
import argparse
from collections import deque
from hashlib import sha256
from math import dist, floor
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

NS='origins_cinderline_survey'
JOB='5482f1b6e34b3b245aa9a4005da1dd748ed697c891db950323504e3a55c58c49'
PROOF='466db0dc52ab3bdd6c97005944033a2e9f5d94990d62ea301abc12fb3130b792'
AUTH=('owca_gate','owpa_gate')
STATE=('ctl','read','gauge','trace','trail','wrong','done','guide','leave','stamp')
S={v:'owcr_'+v for v in STATE}
VIEWS={
    'gauge':((-1755,96,1249),(-1755,101,1252),'sea_lantern','tuff_bricks'),
    'trace':((-1755,97,1273),(-1757,101,1273),'cyan_terracotta','tuff'),
}
LANE=[((-1772,98,1273),'tuff'),((-1780,99,1273),'tuff'),((-1788,99,1269),'tuff')]
LOW=(-1784,96,1249)
OUT=(-1789,99,1269)  # Exact old-source basalt seam; not owned by this sparse job.
GUARD=(-1695,95,1248)
LABELS={'gauge':'Survey Gauge', 'trace':'Cyan Return Trace'}
NOTES={
    'gauge':'Survey Gauge logged. The clear lamp marks the lower survey datum, not the return. Take the rising passage south and read the cyan strip overhead.',
    'trace':'Cyan Return Trace logged. The cyan strip marks the upper inspection return. Stay on the raised gallery and follow it toward the old basalt road.',
}

def xyz(p):
    return ' '.join(str(v) for v in p)

def centered(p):
    x,y,z=p
    return x+.5,y,z+.5

def eye_hit(blocks,seat,target):
    # Sample the exact runtime ray interval, not a line that can pass above a roof.
    x,y,z=seat
    eye=(x+.5,y+1.62,z+.5)
    q=(target[0]+.5,target[1]+.20,target[2]+.5)
    length=dist(eye,q)
    d=tuple((v-u)/length for u,v in zip(eye,q))
    return next((p for i in range(1,66) if
                 (p:=tuple(floor(v+.2*i*n) for v,n in zip(eye,d))) in blocks),None)

def verify(job,proof):
    j,p=job.read_bytes(),proof.read_bytes()
    if (sha256(j).hexdigest(),sha256(p).hexdigest())!=(JOB,PROOF):
        raise ValueError('Unreviewed canonical Cinderline sparse job or proof')
    j,p=json.loads(j),json.loads(p)
    if (j['job_id']!='cinderline_l3' or j['mask_sha256']!=p['mask_sha256'] or
        p['realm']!='moltres' or p['level_candidate']!=3 or
        tuple(p['anchors']['guardian'])!=GUARD or tuple(p['independent_return_mouth'])!=LANE[-1][0] or
        tuple(p['entry'])!=LOW or tuple(p['source_road_joins'][-1])!=OUT):
        raise ValueError('Cinderline review scope changed')
    blocks={(c['cx']*16+x,y,c['cz']*16+z):m for c in j['chunks'] for x,z,lo,hi,m in c['columns'] for y in range(lo,hi+1)}
    if (*VIEWS['gauge'][1],VIEWS['gauge'][2]) not in map(tuple,p['fixtures']['survey_gauges']) or (
       *VIEWS['trace'][1],VIEWS['trace'][2]) not in map(tuple,p['fixtures']['return_trace']):
        raise ValueError('Not an authored Cinderline fixture')
    for k,(seat,point,mat,support) in VIEWS.items():
        if blocks.get(point)!=mat or eye_hit(blocks,seat,point)!=point:
            raise ValueError('Missing canonical eye witness: '+k)
        other=VIEWS['trace' if k=='gauge' else 'gauge'][0]
        if eye_hit(blocks,other,point)==point:
            raise ValueError('Distinct-view identity was lost')
    for (x,y,z),support in [(v[0],v[3]) for v in VIEWS.values()]+LANE+[(LOW,'tuff')]:
        if blocks.get((x,y-1,z))!=support or any((x,y+i,z) in blocks for i in range(3)):
            raise ValueError('Canonical dry footing changed')
    outsp=(*OUT[:1],OUT[1]-1,OUT[2])
    if outsp in blocks:
        raise ValueError('Old-road contact unexpectedly owned by dungeon')
    # Independent search over actual source cells; the old basalt join is
    # a separate unchanged source and is checked by the live pack/harness.
    floors={(x,y+1,z) for (x,y,z) in blocks if (x,y+1,z) not in blocks and (x,y+2,z) not in blocks}
    def walk(start):
        q=deque([start]); seen={start:0}
        while q:
            x,y,z=q.popleft()
            for u,v in [(x+1,z),(x-1,z),(x,z+1),(x,z-1)]:
                for h in (y,y-1,y+1):
                    k=(u,h,v)
                    if k not in floors or k in seen:continue
                    if h>y and (x,y+2,z) in blocks:continue
                    if h<y and (u,h+2,v) in blocks:continue
                    seen[k]=seen[x,y,z]+1;q.append(k)
        return seen
    start=VIEWS['gauge'][0]
    graph=walk(start)
    targets={'lower_mouth':LOW,'upper_mouth':LANE[-1][0]}
    if any(t not in graph or start not in walk(t) for t in targets.values()):
        raise ValueError('Both normal walk-outs must remain open')
    if any(q not in graph for q in [VIEWS['trace'][0], *(pt for pt,_ in LANE)]):
        raise ValueError('Actual high return decision is disconnected')
    return {'schema':'origins/private-cinderline-lost-survey/1','proof_sha256':PROOF,'sparse_job_sha256':JOB,
        'reads':VIEWS,'high_return_witnesses':LANE,'low_mouth':LOW,'old_road_join':OUT,
        'geometry_writes':False,'per_player':True,'rewards':False,'guardian':GUARD,'active_by_default':False,
        'earns_dungeon_clear':False,'independent_dry_mouth_distances':{k:graph[v] for k,v in targets.items()},
        'runtime_client_verified':False}

def compile_pack(job,proof):
    evidence=verify(job,proof)
    entries={}
    def obj(p,value):
        entries[p]=(json.dumps(value,sort_keys=True,separators=(',',':'))+'\n').encode()
    def fn(p,*body):
        entries[f'data/{NS}/function/{p}.mcfunction']=('\n'.join(body)+'\n').encode()
    def call(name):
        return 'function '+NS+':'+name
    def need(q):
        return 'execute unless '+q+' run return 0'
    def say(msg,color='aqua'):
        return 'tellraw @s '+json.dumps({'text':msg,'color':color},separators=(',',':'))
    def setv(holder,field,value):
        return f'scoreboard players set {holder} {S[field]} {value}'
    def match(holder,field,num):
        return f'score {holder} {S[field]} matches {num}'
    def add(holder,field,value):
        return f'scoreboard players add {holder} {S[field]} {value}'
    center=VIEWS['gauge'][0]
    def region(p,range):
        x,y,z=centered(p)
        return f'x={x},y={y},z={z},distance=..{range}'
    def stance(p,r):
        return f'@s[{region(p,r)},nbt={{OnGround:1b,DeathTime:0s}}]'
    def footing(p,mat):
        x,y,z=p
        return [need(f'loaded {x} {y} {z}'),need(f'block {x} {y-1} {z} minecraft:{mat}'),
                *(need(f'block {x} {y+i} {z} minecraft:air') for i in range(3))]
    def scope(sel):
        return (f'{sel}[{region(center,58)},gamemode=adventure,nbt={{DeathTime:0s}},'
            'scores={owz_realm=3,owpa_home=3,owpa_slot1=1,owzp_class=1..5,owzp_lv=3..10,owca_death=0}]')
    clear=('read','gauge','trace','trail','wrong','done','guide','stamp')
    obj('pack.mcmeta',{'pack':{'pack_format':48,'description':'Cinderline: Lost Return Survey (Private OFF)'}})
    obj('origins-cinderline-survey-evidence.json',evidence)
    for n in ('load','tick'):obj(f'data/minecraft/tags/function/{n}.json',{'values':[f'{NS}:{n}']})
    fn('load',*(f'scoreboard objectives add {S[k]} '+('trigger' if k=='read' else
        'minecraft.custom:minecraft.leave_game' if k=='leave' else 'dummy') for k in STATE),call('operator/disarm'))
    fn('operator/arm',*(need('score #armed '+k+' matches 1') for k in AUTH),setv('#armed','ctl',1),'return 1')
    fn('operator/disarm',setv('#armed','ctl',0),*(f'scoreboard players reset * {S[k]}' for k in clear),'return 1')
    fn('forget',*(f'scoreboard players reset @s {S[k]}' for k in clear),'return 1')
    fn('tick',need(match('#armed','ctl',1)),
       *(f'execute unless score #armed {k} matches 1 run return run '+call('operator/disarm') for k in AUTH),
       f'execute as @a[scores={{{S["guide"]}=1}}] at @s unless dimension minecraft:overworld run '+call('forget'),
       f'execute as @a[scores={{{S["guide"]}=1}}] at @s if dimension minecraft:overworld unless entity {scope("@s")} run '+call('forget'),
       f'execute in minecraft:overworld as {scope("@a")} at @s if dimension minecraft:overworld run '+call('player'))
    def button(text,n):
        return {'text':text,'color':'aqua','clickEvent':{'action':'run_command','value':f'/trigger {S["read"]} set {n}'}}
    fn('guide',add('@s','leave',0),f'scoreboard players operation @s {S["stamp"]} = @s {S["leave"]}',setv('@s','guide',1),
       'tellraw @s '+json.dumps([{'text':'Lost Return Survey: recover two readings for the old quarry route. From the Survey Cut floor, face the lamp set into the far ceiling. From the raised southern bend, face the cyan strip instead. '},
          button('[Read the inlay in view]',1),{'text':'  '},button('[Repeat journal]',5),{'text':'  '},button('[Clear this attempt]',9),
          {'text':'. Both paths out remain open.'}],separators=(',',':')))
    fn('player',add('@s','leave',0),
       f'execute if {match("@s","guide",1)} unless score @s {S["leave"]} = @s {S["stamp"]} run '+call('forget'),
       f'execute unless {match("@s","guide",1)} run '+call('guide'),
       f'execute if {match("@s","read",9)} run return run '+call('cancel'),
       f'execute if {match("@s","read",5)} run '+call('guide'),
       f'execute if {match("@s","read",1)} run '+call('read'),
       setv('@s','read',0),f'scoreboard players enable @s {S["read"]}',
       f'execute if {match("@s","gauge",1)} if {match("@s","trace",1)} unless {match("@s","done",1)} run '+call('route'))
    fn('cancel',call('forget'),say('This local survey attempt was cleared. Leave or read again when ready.','gray'))
    fn('read',f'execute if {match("@s","done",1)} run return run '+say('Your return survey is already logged for this visit.','gray'),
       *(f'execute if entity {stance(v[0],.82)} run return run '+call('read/'+k) for k,v in VIEWS.items()),
       say('Read from the Survey Cut floor or the raised southern bend; move under the correct inlay and look up.','yellow'))
    for name,(seat,point,mat,support) in VIEWS.items():
        obj(f'data/{NS}/predicate/clue/{name}.json',{'condition':'minecraft:location_check','predicate':
            {'position':{axis:{'min':v,'max':v+.999999} for axis,v in zip('xyz',point)}}})
        fn('read/'+name,*footing(seat,support),need(f'block {xyz(point)} minecraft:{mat}'),setv('#ray','ctl',0),
           f'execute store result score #hit {S["ctl"]} anchored eyes positioned ^ ^ ^0.20 anchored feet run '+call('ray/'+name),
           f'execute unless {match("#hit","ctl",1)} run return run '+say('That sightline does not meet the quarry inlay first. Aim directly at its exposed face.','yellow'),
           f'execute if {match("@s",name,1)} run return run '+say(LABELS[name]+' is already in your journal.','gray'),
           setv('@s',name,1),say(NOTES[name]),'return 1')
        fn('ray/'+name,need('loaded ~ ~ ~'),
           f'execute if predicate {NS}:clue/{name} if block ~ ~ ~ minecraft:{mat} run return 1',
           'execute unless block ~ ~ ~ minecraft:air unless block ~ ~ ~ minecraft:cave_air run return 0',
           add('#ray','ctl',1),need(match('#ray','ctl','..64')),f'execute positioned ^ ^ ^0.20 run return run '+call('ray/'+name))
    fn('route',add('@s','trail',0),
       f'execute if entity {stance(LOW,.81)} unless {match("@s","wrong",1)} run return run '+call('route/low'),
       *(f'execute if entity {stance(p,.85)} if {match("@s","trail",i)} run return run '+call(f'route/{i}')
         for i,(p,_) in enumerate(LANE)),
       f'execute if entity {stance(OUT,.45)} if {match("@s","trail",3)} run return run '+call('route/finish'),
       f'execute if entity {stance(OUT,.45)} if {match("@s","trail","..2")} unless {match("@s","wrong",2)} run '+call('route/skipped'))
    fn('route/low',*footing(LOW,'tuff'),setv('@s','trail',0),setv('@s','wrong',1),
       say('The low mouth is safe, but it is the intake road. Neither reading is lost. For the missing return, take the cyan-marked climb above the quarry.','yellow'))
    fn('route/skipped',setv('@s','wrong',2),say('This is the old basalt join. The survey still needs the high gallery itself: follow its cyan strip to this ledge.','yellow'))
    for i,(p,mat) in enumerate(LANE):
        fn(f'route/{i}',*footing(p,mat),setv('@s','trail',i+1),setv('@s','wrong',0),'return 1')
    fn('route/finish',*footing(OUT,'basalt'),
       setv('@s','done',1),say('Lost Return Survey recovered: clear gauge below, cyan strip above, old basalt road at the high mouth. Your journal is complete for this visit, not a dungeon clear.','green'),'return 1')
    return entries,evidence

def export(job,proof,out):
    files,evidence=compile_pack(job,proof)
    with ZipFile(out,'x',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for k,v in sorted(files.items()):
            info=ZipInfo(k,(2024,1,1,0,0,0));info.compress_type=ZIP_DEFLATED
            z.writestr(info,v)
    return evidence

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('job','proof','output'):p.add_argument(k,type=Path)
    a=p.parse_args()
    print(json.dumps(export(a.job,a.proof,a.output),indent=2))
