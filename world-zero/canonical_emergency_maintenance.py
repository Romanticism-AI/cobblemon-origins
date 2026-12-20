"""Optional starter-tool recovery through a real walked sanctuary circuit.

No material, item, XP, rank, currency or entitlement grant. All gates default OFF.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
from canonical_starter_contracts import bind as bind_circuit
from starter_work_orders import SCOPE
from canonical_tool_issue import TAGS
from canonical_arrival import REALMS
from stormlee_first_hunt import verified

NS='origins_emergency_maintenance'
GATE='owem_gate'
TRIGGER='owem_order'
STAGE='owem_stage'
REALM='owem_realm'
ELAPSED='owem_elapsed'
DEATH='owem_death'
LEAVE='owem_leave'
D0='owem_d0'
L0='owem_l0'
DREAD='owem_dread'
LREAD='owem_lread'
PREVIEW='baf1f6b8a0d584341b535552f68382e378d2a4467dcb221b5fb5246e10fea40e'
MODELS={1:423210,2:423230,3:423232}


def bind(root):
    sites=bind_circuit(root)
    proof=(root/'Region-Preview-Verification.json')
    if not proof.is_file():proof=root/'regions/Region-Preview-Verification.json'
    raw=proof.read_bytes()
    if sha256(raw).hexdigest()!=PREVIEW:raise ValueError('Exact native first-hunt trail proof required')
    trail=verified(json.loads(raw))
    if not trail:raise ValueError('Missing signed Stormlee road')
    road,bend=trail[2],trail[3]
    first=sum(r['steps_from_previous'] for r in trail[:3]);second=bend['steps_from_previous']
    # The original Stormlee first service circuit is far longer than its
    # counterparts. Reuse two independently proved nearby road inspections
    # and their reciprocal route distances instead of sending a stranded
    # gatherer all the way to Rushwater.
    s=sites['zapdos']
    s.update(points=[s['points'][0],road['feet'],bend['feet']],
             floors=[s['floors'][0],road['floor'],bend['floor']],
             jobs=[s['jobs'][0],'verified_first_hunt_trail','verified_first_hunt_trail'],
             habitat='Upper Freight Bend',dry_graph_steps=[first,second,first+second],
             trail_sha256=PREVIEW,checkpoint_labels=[road['label'],bend['label']])
    for realm in ('articuno','moltres'):
        sites[realm]['habitat']=sites[realm]['habitat'].title()
        sites[realm]['checkpoint_labels']=['Road Marker',sites[realm]['habitat']+' Safe Margin']
    return sites


def build(sites=None):
    f={}
    def put(k,*rows):f[k]='\n'.join(rows)+'\n'
    def call(k):return f'function {NS}:{k}'
    def refuse(c):return f'execute unless {c} run return 0'
    def say(m):return 'tellraw @s '+json.dumps({'text':m})
    def setv(k,v):return f'scoreboard players set @s {k} {v}'
    def button(label,i):return 'tellraw @s '+json.dumps({'text':label,'color':'aqua','clickEvent':{'action':'run_command','value':f'/trigger {TRIGGER} set {i}'}})
    put('load',f'scoreboard objectives add {GATE} dummy',f'scoreboard objectives add {TRIGGER} trigger',
        *(f'scoreboard objectives add {k} dummy' for k in (STAGE,REALM,ELAPSED,D0,L0,DREAD,LREAD)),
        f'scoreboard objectives add {DEATH} deathCount',f'scoreboard objectives add {LEAVE} minecraft.custom:minecraft.leave_game',
        f'scoreboard players set #armed {GATE} 0',f'scoreboard players reset * {TRIGGER}',f'scoreboard players reset * {STAGE}')
    if not sites:put('tick','return 0');return f
    if set(sites)!=set(REALMS):raise ValueError('All three validated realm circuits required')
    deps=[refuse('score #armed owca_gate matches 1'),refuse('score #armed owpa_gate matches 1'),refuse('score #armed owxt_gate matches 1')]
    put('operator/arm',*deps,f'scoreboard players set #armed {GATE} 1','return 1')
    put('operator/disarm',f'scoreboard players set #armed {GATE} 0',f'scoreboard players reset * {TRIGGER}',f'scoreboard players reset * {STAGE}','return 1')
    put('clear',setv(STAGE,0),setv(ELAPSED,0),setv(REALM,0),'return 0')
    put('profile',refuse(f'score #armed {GATE} matches 1'),*deps,refuse('dimension minecraft:overworld'),
        refuse('entity @s[type=minecraft:player,gamemode=adventure,nbt={DeathTime:0s}]'),
        'execute if entity @s[nbt={Health:0.0f}] run return 0',
        refuse('score @s owz_entry_safe matches ..0'),
        refuse('function origins_canonical_class:eligible/starter_slot_1'),'return 1')
    # Every active route expires on reconnect, death, wrong realm, or profile loss.
    put('tick',refuse(f'score #armed {GATE} matches 1'),
        f'execute as @a at @s unless function {NS}:profile run {call("clear")}',
        *(f'execute as @a[scores={{owz_realm={SCOPE[r][0]}}}] at @s if function {NS}:profile run {call("player/"+r)}' for r in REALMS),
        *(f'scoreboard players set @a[scores={{{TRIGGER}={span}}}] {TRIGGER} 0' for span in ('..-1','1..')))
    for realm,site in sites.items():
        r,*_=SCOPE[realm];wear=SCOPE[realm][-2];tool=SCOPE[realm][-3]
        if tuple(site['points'][0])!=tuple(REALMS[realm][4]) or len(site['points'])!=3 or len(site['floors'])!=3 or len(set(map(tuple,site['points'])))!=3:
            raise ValueError('Wrong realm circuit')
        steps=site['dry_graph_steps']
        if len(steps)!=3 or any(type(x) is not int or not 5<=x<=10000 for x in steps):raise ValueError('Invalid dry graph distance')
        gap=[3*x for x in steps]
        tool=f'minecraft:{tool[:-1]},custom_model_data={MODELS[r]}]'
        def at(i):
            x,y,z=site['points'][i];floor=site['floors'][i]
            if not isinstance(floor,str) or not floor.replace('_','').isalnum():raise ValueError('Wrong floor')
            return (f'if entity @s[x={x+.5},y={y},z={z+.5},distance=..0.8,nbt={{OnGround:1b}}] if loaded {x} {y} {z} '
                    f'if block {x} {y-1} {z} minecraft:{floor} if block {x} {y} {z} minecraft:air if block {x} {y+1} {z} minecraft:air')
        put('low/'+realm,refuse('function '+NS+':profile'),refuse(f'score @s owpa_home matches {r}'),
            refuse(f'score @s owz_realm matches {r}'),refuse(f'entity @s[tag={TAGS[realm]}]'),
            refuse(f'score @s {wear} matches 0..2'),'return 1')
        put('held/'+realm,refuse('function '+NS+':low/'+realm),refuse(f'items entity @s weapon.mainhand {tool}'),'return 1')
        for i in range(3):put(f'foot/{realm}/{i}',f'execute {at(i)} run return 1','return 0')
        put('active/'+realm,refuse('function '+NS+':low/'+realm),refuse(f'score @s {REALM} matches {r}'),
            refuse(f'score @s {DREAD} = @s {D0}'),refuse(f'score @s {LREAD} = @s {L0}'),'return 1')
        put('player/'+realm,
            f'scoreboard players add @s {STAGE} 0',setv(DREAD,0),setv(LREAD,0),
            f'execute if score @s {DEATH} = @s {DEATH} run scoreboard players operation @s {DREAD} = @s {DEATH}',
            f'execute if score @s {LEAVE} = @s {LEAVE} run scoreboard players operation @s {LREAD} = @s {LEAVE}',
            f'execute if score @s {STAGE} matches 1..3 unless function {NS}:active/{realm} run {call("clear")}',
            f'execute if score @s {STAGE} matches 1..3 if score @s {ELAPSED} matches ..{max(gap)} run scoreboard players add @s {ELAPSED} 1',
            f'execute if function {NS}:foot/{realm}/0 if function {NS}:low/{realm} run scoreboard players enable @s {TRIGGER}',
            f'execute if score @s {TRIGGER} matches 1 run {call("menu/"+realm)}',
            f'execute if score @s {TRIGGER} matches 9 run {call("clear")}',
            f'execute if score @s {TRIGGER} matches 2 run {call("start/"+realm)}',
            f'execute if score @s {STAGE} matches 1 if score @s {ELAPSED} matches {gap[0]}.. if function {NS}:foot/{realm}/1 run {call("leg1/"+realm)}',
            f'execute if score @s {STAGE} matches 2 if score @s {ELAPSED} matches {gap[1]}.. if function {NS}:foot/{realm}/2 run {call("leg2/"+realm)}',
            f'execute if score @s {TRIGGER} matches 3 run {call("finish/"+realm)}')
        coords=lambda p:' '.join(str(x) for x in p)
        put('menu/'+realm,refuse('function '+NS+':foot/'+realm+'/0'),refuse('function '+NS+':low/'+realm),
            say('Emergency maintenance: restore enough tool wear for one extraction. No items or profession XP.'),
            say('Visit '+site['checkpoint_labels'][0]+' '+coords(site['points'][1])+', then '+site['checkpoint_labels'][1]+' '+coords(site['points'][2])+', and return.'),
            button('[Start field inspection]',2),button('[Finish at the service desk]',3),button('[Cancel]',9))
        put('start/'+realm,refuse(f'score @s {STAGE} matches 0'),refuse('function '+NS+':held/'+realm),refuse('function '+NS+':foot/'+realm+'/0'),
            f'scoreboard players operation @s {D0} = @s {DREAD}',f'scoreboard players operation @s {L0} = @s {LREAD}',
            setv(REALM,r),setv(STAGE,1),setv(ELAPSED,0),say('Inspection started. Walk to '+site['checkpoint_labels'][0]+'.'))
        for step in (1,2):
            put(f'leg{step}/{realm}',refuse('function '+NS+':active/'+realm),refuse(f'score @s {STAGE} matches {step}'),
                refuse(f'score @s {ELAPSED} matches {gap[step-1]}..'),refuse('function '+NS+':foot/'+realm+'/'+str(step)),
                setv(STAGE,step+1),setv(ELAPSED,0),say('Marker checked. '+('Continue to '+site['checkpoint_labels'][1]+'.' if step==1 else 'Return to the sanctuary service desk.')))
        put('finish/'+realm,refuse('function '+NS+':active/'+realm),refuse('function '+NS+':held/'+realm),refuse('function '+NS+':foot/'+realm+'/0'),
            refuse(f'score @s {STAGE} matches 3'),refuse(f'score @s {ELAPSED} matches {gap[2]}..'),
            # No give/clear or XP grant; only actual issued tool wear once.
            setv(wear,3),setv(STAGE,0),setv(ELAPSED,0),setv(REALM,0),say('Maintenance complete. Three working uses: enough for one successful cut.'),'return 1')
    return f


def compile_pack(root,out):
    sites=bind(root)
    funcs=build(sites)
    with ZipFile(out,'x') as z:
        def write(k,v):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
        write('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'ORIGINS emergency maintenance candidate (OFF)'}}))
        for tag in ('load','tick'):write(f'data/minecraft/tags/function/{tag}.json',json.dumps({'values':[f'{NS}:{tag}']}))
        for name,rows in sorted(funcs.items()):write(f'data/{NS}/function/{name}.mcfunction',rows)
        write('ORIGINS-emergency-maintenance-evidence.json',json.dumps({'sites':sites,'startsOff':True,'runtimeVerified':False,'itemOrXpGrant':False},sort_keys=True))
    return {'sha256':sha256(out.read_bytes()).hexdigest(),'functions':len(funcs),'legs':{r:s['dry_graph_steps'] for r,s in sites.items()},'runtimeVerified':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('evidence_root',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    print(json.dumps(compile_pack(a.evidence_root,a.output),indent=2))
