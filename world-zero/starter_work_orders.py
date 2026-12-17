"""Private, terrain-bound starter supply work orders; never enables a realm."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from realm_harvest import dry_reachable

N='origins_starter_work'
SCOPE={
 'articuno':(1,"Keeper's Store","frostpine_hollow","stillwing_service_2","shelterwood_pass",
            'paper[custom_data~{stillwing:{kit:1b}}]','wooden_axe[custom_data~{stillwing:{tool:1b}}]',
            'owze_dur',9),
 'zapdos':(2,"Stormkeeper's Bench","tollreed_exchange","stormlee_service_1","reedlock_causeway",
            'paper[custom_data~{origins_craft:{key:"stormfern_wrap",quality:1}}]',
            'shears[custom_data~{origins_realm_harvest:{realm:2,tier:1,tool:1b}}]',
            'owrh_uses2',8),
 'moltres':(3,"Old Rain Cistern","blackglass_cut","rain_cistern","ashford_rise",
            'copper_ingot[custom_data~{origins_craft:{key:"cistern_fitting",quality:1}}]',
            'wooden_pickaxe[custom_data~{origins_realm_harvest:{realm:3,tier:1,tool:1b}}]',
            'owrh_uses3',10),
}
STOCK={1:'Stillwing Repair Kit',2:'Stormfern Wrap Q1',3:'Cistern Fitting Q1'}

def bind(composition,data_root,articuno):
    if composition['schema']!='origins.world-zero.compose.v1':raise ValueError('Unreviewed composition schema')
    out={}
    occupied=set()
    for d in composition['districts']:
        realm=d['realm']
        if realm not in SCOPE:continue
        if realm in out or d['status']!=('existing' if realm=='articuno' else 'preview'):
            raise ValueError('Duplicate or unsupported realm binding')
        if realm=='articuno':raw=articuno.read_bytes()
        else:
            local=Path(d['geometry'])
            if str(local)!=local.name:raise ValueError('Composition geometry must be a single local file name')
            raw=(data_root/local).read_bytes()
            if sha256(raw).hexdigest()!=d['sha256']:raise ValueError('Composition geography changed')
        if 'sha256' in d and sha256(raw).hexdigest()!=d['sha256']:raise ValueError('Realm geography changed')
        g=json.loads(raw)
        if d['size']!=[g['width'],g['depth']]:raise ValueError('Incorrect district extent')
        _,home_name,end_id,home_id,mid_id,*_=SCOPE[realm]
        keys=(home_id,mid_id,end_id)
        sites=[g['sites'][k] for k in keys]
        if sites[0]['name']!=home_name or sites[0]['kind']!='service':raise ValueError('Workshop does not correspond to the authored site')
        points=[(s['x'],s['feet_y'],s['z']) for s in sites]
        if len(set(points))!=3:raise ValueError('Not a distinct route')
        for a,b in zip(points,points[1:]):
            if abs(a[0]-b[0])+abs(a[2]-b[2])<12:raise ValueError('Work order checkpoints must be properly separated')
        dry_reachable(g,points)
        dx,dz=d['origin']
        if type(dx) is not int or type(dz) is not int:raise ValueError('Non-integral world translation')
        w=[(x+dx,y,z+dz) for x,y,z in points]
        if occupied.intersection(w):raise ValueError('Translated sites overlap')
        occupied.update(w)
        out[realm]={'points':w,'labels':[s['name'] for s in sites],'local_points':points,'sha256':sha256(raw).hexdigest()}
    if set(out)!=set(SCOPE):raise ValueError('Supply all three actual districts or compile dormant without a site.')
    return out

def build(sites=None):
    f={}
    def fn(k,*lines):f[k]='\n'.join(lines)+'\n'
    def call(name):return 'function '+N+':'+name
    def say(message):return 'tellraw @s '+json.dumps({'text':message},ensure_ascii=False)
    def guard(c,s):return 'execute unless '+c+' run return run '+say(s)
    def label(s,i):return {'text':s,'color':'aqua','clickEvent':{'action':'run_command','value':f'/trigger owsr_order set {i}'}}
    def show(*parts):return 'tellraw @s '+json.dumps(list(parts),ensure_ascii=False)
    def where(p):x,y,z=p;return f'x={x+.5},y={y},z={z+.5},distance=..3.5'
    fn('load','scoreboard objectives add owsr_order trigger','scoreboard objectives add owsr_count dummy','scoreboard objectives add owsr_gate dummy',
       *[f'scoreboard objectives add owsr_s{r} dummy' for r in (1,2,3)],
       *[f'scoreboard objectives add owsr_done{r} dummy' for r in (1,2,3)],
       *[f'scoreboard players add #{realm} owsr_gate 0' for realm in SCOPE])
    if not sites:
        fn('tick','return 0')
        return f
    tick=[]
    for realm,site in sites.items():
        r,_,_,_,_,cargo,tool,wear,repair=SCOPE[realm]
        home,mid,end=site['points']
        a,b,c=site['labels']; names=f'{a} → {b} → {c}'
        state=f'owsr_s{r}'
        tick.append(f'execute if score #build owz_state matches 2 if score #{realm} owsr_gate matches 1 as @a[gamemode=adventure,scores={{owz_realm={r}}}] at @s if dimension minecraft:overworld run '+call('player/'+realm))
        fn('player/'+realm,'scoreboard players enable @s owsr_order',f'scoreboard players add @s {state} 0',
           f'execute if score @s owsr_order matches 1 if entity @s[{where(home)}] run '+call('menu/'+realm),
           f'execute if score @s owsr_order matches 2 if entity @s[{where(home)}] run '+call('start/'+realm),
           f'execute if score @s {state} matches 1 if entity @s[{where(mid)}] run '+call('checkpoint/'+realm),
           f'execute if score @s owsr_order matches 3 if entity @s[{where(end)}] run '+call('finish/'+realm),
           f'execute if score @s owsr_order matches 9 run scoreboard players set @s {state} 0',
           'scoreboard players set @s owsr_order 0')
        fn('menu/'+realm,
           say(f'Field service route: {names}. Bring one {STOCK[r]} you already crafted.'),
           show(label('Accept',2),{'text':' at the workshop; '},label('Service',3),{'text':' at the endpoint; '},label('Cancel',9)),
           say('No transport item or currency is issued. Service restores your already issued tool only.'))
        fn('start/'+realm,
           guard(f'score @s {state} matches 0','This route already has an open order.'),
           f'execute store result score @s owsr_count run clear @s minecraft:{cargo} 0',
           guard('score @s owsr_count matches 1..',f'Bring one {STOCK[r]} first.'),
           f'scoreboard players set @s {state} 1',say(f'Reach {b} on your way to {c}.'))
        fn('checkpoint/'+realm,f'scoreboard players set @s {state} 2',
           show({'text':f'{b} checked. Continue to {c} and use '},label('Service',3)))
        checks=[]
        if r==1:
            checks.append(guard('entity @s[tag=owze.issued]','Use your issued Stillwing Hand Axe.'))
        else:
            checks.append(guard(f'entity @s[tag=owrh.issued{r}]','Only your issued realm tool can be serviced.'))
        if r==1:
            # Give the established Fine Kit the same full repair it gets at the store.
            fine='paper[custom_data~{stillwing:{kit:1b,fine:1b}}]'
            spend=[f'execute store result score @s owsr_count run clear @s minecraft:{fine} 0',
                   f'execute if score @s owsr_count matches 1.. run clear @s minecraft:{fine} 1',
                   f'execute if score @s owsr_count matches 0 run clear @s minecraft:{cargo} 1',
                   f'execute if score @s owsr_count matches 1.. run scoreboard players set @s {wear} 12',
                   f'execute if score @s owsr_count matches 0 run scoreboard players add @s {wear} {repair}']
        else:
            spend=[f'clear @s minecraft:{cargo} 1',f'scoreboard players add @s {wear} {repair}']
        fn('finish/'+realm,
           guard(f'score @s {state} matches 2','The route checkpoint has not been logged.'),
           *checks,
           guard(f'items entity @s weapon.mainhand minecraft:{tool}','Hold the matching realm tool in your main hand.'),
           guard(f'score @s {wear} matches 0..11','This tool has no wear to service.'),
           f'execute store result score @s owsr_count run clear @s minecraft:{cargo} 0',
           guard('score @s owsr_count matches 1..',f'No {STOCK[r]} to hand over.'),
           *spend,
           f'execute if score @s {wear} matches 13.. run scoreboard players set @s {wear} 12',
           f'execute unless score @s owsr_done{r} matches 1 run scoreboard players set @s owsr_done{r} 1',
           f'scoreboard players set @s {state} 0',say(f'{c}: materials fitted, tool serviced.'))
    fn('tick',*tick)
    return f

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--composition',type=Path)
    p.add_argument('--articuno',type=Path)
    a=p.parse_args()
    if bool(a.composition)!=bool(a.articuno):p.error('Bind all three terrain sources or compile no-op.')
    sites=bind(json.loads(a.composition.read_text()),a.composition.parent,a.articuno) if a.composition else None
    data=build(sites)
    with ZipFile(a.output,'w',ZIP_DEFLATED) as z:
        def write(name,text):z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),text,ZIP_DEFLATED,compresslevel=9)
        write('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'ORIGINS · Starter field work, disabled by default'}}))
        for tag in ('load','tick'):write(f'data/minecraft/tags/function/{tag}.json',json.dumps({'values':[N+':'+tag]}))
        for k,v in sorted(data.items()):write(f'data/{N}/function/{k}.mcfunction',v)
        if sites:write('origins-starter-work-sites.json',json.dumps(sites,sort_keys=True,ensure_ascii=False))
if __name__=='__main__':main()
