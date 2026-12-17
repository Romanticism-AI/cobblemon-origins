"""Off-by-default first completed route proof, never a combat XP producer."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from realm_harvest import geometry, dry_reachable
from starter_work_orders import bind as bind_orders, SCOPE

NS='origins_starter_discovery'
GATE='owxd_gate'
TRIGGER='owxd_route'
# A distinct account-local state for each realm. 0 unstarted, 1 departed,
# 2 midpoint, 3 outward endpoint, 4 certified return.


def bind(manifest, path, articuno):
    sites=bind_orders(manifest,path,articuno)
    for district in manifest['districts']:
        realm=district['realm']
        if realm not in sites:
            continue
        geo=json.loads((articuno if realm=='articuno' else path/district['geometry']).read_bytes())
        at=geometry(geo)
        pts=sites[realm]['local_points']
        voxels=[]
        for x,y,z in pts:
            states=[at(x,y+offset,z) for offset in (-1,0,1)]
            if any(state=='void' for state in states):
                raise ValueError('A checkpoint is outside evidenced geometry')
            voxels.append(states)
        # Check the actual round trip, not just outward reachability from world spawn.
        for index in (0,2):
            dry_reachable({**geo,'spawn':pts[index]},pts)
        sites[realm]['voxels']=voxels
    return sites


def build(sites=None):
    f={}
    def put(key,*lines):
        f[key]='\n'.join(lines)+'\n'
    def call(key):
        return f'function {NS}:{key}'
    def say(text):
        return 'tellraw @s '+json.dumps({'text':text},ensure_ascii=False)
    def button(label,cmd):
        return 'tellraw @s '+json.dumps({'text':label,'color':'aqua',
                                         'clickEvent':{'action':'run_command','value':cmd}},ensure_ascii=False)
    put('load',f'scoreboard objectives add {TRIGGER} trigger',f'scoreboard objectives add {GATE} dummy',
        *(f'scoreboard objectives add owxd_r{scope[0]} dummy' for scope in SCOPE.values()),
        *(f'scoreboard players add #{r} {GATE} 0' for r in SCOPE))
    if not sites:
        put('tick','return 0')
        return f
    tick=[]
    for realm,site in sites.items():
        r=SCOPE[realm][0]
        state=f'owxd_r{r}'
        home,mid,end=site['labels']
        tick.append(f'execute if score #build owz_state matches 2 if score #{realm} {GATE} matches 1 '
                    f'as @a[gamemode=adventure,scores={{owz_realm={r}}}] at @s if dimension minecraft:overworld run '
                    +call('player/'+realm))

        def check(index):
            x,y,z=site['points'][index]
            ids=site['voxels'][index]
            return (f'if entity @s[x={x+.5},y={y},z={z+.5},distance=..0.79] '
                    + ' '.join(f'if block {x} {y+off} {z} minecraft:{block}'
                               for off,block in zip((-1,0,1),ids)))

        put('player/'+realm,
            f'scoreboard players add @s {state} 0',
            f'scoreboard players enable @s {TRIGGER}',
            f'execute if score @s {TRIGGER} matches 1 run '+call('read/'+realm),
            f'execute if score @s {TRIGGER} matches 9 if score @s {state} matches 1..3 {check(0)} run '+call('reset/'+realm),
            f'execute if score @s {TRIGGER} matches 2 if score @s {state} matches 0 {check(0)} run '+call('start/'+realm),
            f'execute if score @s {state} matches 1 {check(1)} run '+call('mid/'+realm),
            f'execute if score @s {state} matches 2 {check(2)} run '+call('end/'+realm),
            f'execute if score @s {state} matches 3 {check(0)} run '+call('return/'+realm),
            f'execute if score @s {state} matches 4 if score @s {TRIGGER} matches 3 {check(0)} '
            f'if score #{realm} owsr_gate matches 1 run '+call('handoff/'+realm))
        put('start/'+realm,f'scoreboard players set @s {state} 1',say(f'Route survey started. Find {mid}.'))
        put('mid/'+realm,f'scoreboard players set @s {state} 2',say(f'{mid} recorded on your route. Find {end}.'))
        put('end/'+realm,f'scoreboard players set @s {state} 3',say(f'{end} recorded. Return to {home} to certify the route.'))
        put('return/'+realm,f'scoreboard players set @s {state} 4',
            say('First completed survey recorded in your route ledger. No combat credit or material issued.'),
            button('[Check field work at this station]',f'/trigger {TRIGGER} set 3'))
        put('reset/'+realm,f'scoreboard players set @s {state} 0',say('Unfinished route cleared.'))
        put('handoff/'+realm,say('The existing workshop has a paid-in-material service order. This survey has not started it.'),
            button('[Read existing field work order]','/trigger owsr_order set 1'))
        put('read/'+realm,say(f'{realm.title()} Route Ledger: {home} → {mid} → {end} → {home}.'),
            f'execute if score @s {state} matches 0 '+check(0)+' run '+button('[Start survey]',f'/trigger {TRIGGER} set 2'),
            f'execute if score @s {state} matches 0 unless entity @s[x={site["points"][0][0]+.5},y={site["points"][0][1]},z={site["points"][0][2]+.5},distance=..0.79] run '+say(f'Start at {home}.'),
            f'execute if score @s {state} matches 1 run '+say(f'Next: {mid}.'),
            f'execute if score @s {state} matches 2 run '+say(f'Next: {end}.'),
            f'execute if score @s {state} matches 3 run '+say(f'Next: return to {home}.'),
            f'execute if score @s {state} matches 1..3 {check(0)} run '+button('[Reset unfinished survey]',f'/trigger {TRIGGER} set 9'),
            f'execute if score @s {state} matches 4 run '+say('Survey complete. You keep the record through relogs.'),
            f'execute if score @s {state} matches 4 {check(0)} if score #{realm} owsr_gate matches 1 run '+
            button('[Check field work]',f'/trigger {TRIGGER} set 3'))
    put('tick',*tick,*(f'scoreboard players set @a[scores={{{TRIGGER}={q}}}] {TRIGGER} 0' for q in ('..-1','1..')))
    return f


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--composition',type=Path)
    p.add_argument('--articuno',type=Path)
    a=p.parse_args()
    if bool(a.composition)!=bool(a.articuno):p.error('Supply both exact geometry inputs or neither.')
    sites=bind(json.loads(a.composition.read_text()),a.composition.parent,a.articuno) if a.composition else None
    with ZipFile(a.output,'w') as z:
        def write(k,v):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
        write('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'ORIGINS · First route ledger, off by default'}}))
        for name in ('load','tick'):
            write(f'data/minecraft/tags/function/{name}.json',json.dumps({'values':[f'{NS}:{name}']}))
        for name,commands in sorted(build(sites).items()):
            write(f'data/{NS}/function/{name}.mcfunction',commands)
        if sites:write('origins-first-survey-evidence.json',json.dumps(sites,sort_keys=True))


if __name__=='__main__':
    main()
