"""Private Whiteout paired sightline compiler. No production, tickets or rewards."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

import whiteout_crosswind as source

NS='origins_whiteout_pair'
P='owfw_'
S={k:P+k for k in ('ctl','in','leave','stamp','role','offer','run','lease','answer','done','guide')}
HALL=source.HALL
PADS={1:source.COMMANDS['right'],2:source.COMMANDS['reverse']}
NAMES={1:'Wall Reader',2:'Vault Reader'}
VIEWS={i:source.FEATURES[key] for i,key in ((1,'wall'),(2,'vault'))}
FLOORS={VIEWS[1][0]:'polished_tuff',VIEWS[2][0]:'polished_tuff',
        PADS[1]:'andesite',PADS[2]:'polished_tuff'}
AUTH=('owca_gate','owpa_gate')
OFFER=160
LEASE=1600
WINDOW=100
RADIUS=18

def xyz(p):
    return ' '.join(str(v) for v in p)

def center(p):
    x,y,z=p
    return x+.5,y,z+.5

def build(job,proof):
    evidence=source.verify(job,proof)
    cells={}
    for c in json.loads(job.read_text())['chunks']:
        for x,z,lo,hi,material in c['columns']:
            cells.update({(c['cx']*16+x,y,c['cz']*16+z):material for y in range(lo,hi+1)})
    for (x,y,z),mat in FLOORS.items():
        if cells.get((x,y-1,z))!=mat or any((x,y+i,z) in cells for i in range(3)):
            raise ValueError('Unreviewed reader or compare footing')
    evidence.update(schema='origins/private-whiteout-pair/1',mode='local-two-player-voluntary-survey',
                    scope='local temporary survey lease, not general party or dungeon authority',
                    compare_pads=PADS,offer_ticks=OFFER,pair_lease_ticks=LEASE,compare_ticks=WINDOW,
                    live_geometry_ray=True,active_by_default=False,binds_canonical_duo_tickets=False,
                    native_execution_verified=False)
    out={}
    def obj(path,value):
        out[path]=(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
    def fn(path,*lines):
        out[f'data/{NS}/function/{path}.mcfunction']=('\n'.join(lines)+'\n').encode()
    def call(f):
        return 'function '+NS+':'+f
    def need(q):
        return 'execute unless '+q+' run return 0'
    def say(message,color='aqua'):
        return 'tellraw @s '+json.dumps({'text':message,'color':color},separators=(',',':'))
    def setv(holder,key,value):
        return f'scoreboard players set {holder} {S[key]} {value}'
    def add(holder,key,value):
        return f'scoreboard players add {holder} {S[key]} {value}'
    def cop(dst,key,src,field):
        return f'scoreboard players operation {dst} {S[key]} = {src} {S[field]}'
    def match(who,key,value):
        return f'score {who} {S[key]} matches {value}'
    def compare(who,key,op,other,field):
        return f'score {who} {S[key]} {op} {other} {S[field]}'
    def where(pt,r):
        return 'x='+str(center(pt)[0])+',y='+str(pt[1])+',z='+str(center(pt)[2])+',distance=..'+str(r)
    scope=where(HALL,RADIUS)
    core='owz_realm=1,owpa_home=1,owpa_slot1=1,owzp_class=1..5,owzp_lv=10,owca_death=0'
    def selector(base='@s',extra=scope,scores='',tags='',ground=False):
        nbt='DeathTime:0s'+(',OnGround:1b' if ground else '')
        fields=core+(','+scores if scores else '')
        return f'{base}[gamemode=adventure,{extra},nbt={{{nbt}}},scores={{{fields}}}'+(','+tags if tags else '')+']'
    eligible=selector()
    online=selector('@a')
    def witness(point,mat):
        x,y,z=point
        return [need(f'loaded {x} {y} {z}'),need(f'block {x} {y-1} {z} minecraft:{mat}'),
                *(need(f'block {x} {y+i} {z} minecraft:air') for i in range(3))]
    authority=['score #armed '+name+' matches 1' for name in AUTH]
    obj('pack.mcmeta',{'pack':{'pack_format':48,'description':'Whiteout Crosswind paired sightlines (Private OFF)'}})
    for name in ('load','tick'):
        obj(f'data/minecraft/tags/function/{name}.json',{'values':[NS+':'+name]})
    obj('origins-whiteout-pair-evidence.json',evidence)
    fn('load',*(f'scoreboard objectives add {s} '+('trigger' if k=='in' else
          'minecraft.custom:minecraft.leave_game' if k=='leave' else 'dummy') for k,s in S.items()),
       add('#serial','ctl',0),call('operator/disarm'))
    fn('operator/arm',*(need(x) for x in authority),setv('#armed','ctl',1),'return 1')
    reset=('stamp','role','offer','run','lease','answer','done','guide','in')
    fn('operator/disarm',setv('#armed','ctl',0),
       *(f'scoreboard players reset * {S[key]}' for key in reset),'return 1')
    fn('forget',*(f'scoreboard players reset @s {S[key]}' for key in reset if key!='guide'))
    fn('tick',need(match('#armed','ctl',1)),
       *(f'execute unless {x} run return run '+call('operator/disarm') for x in authority),
       'execute store result score #now '+S['ctl']+' run time query gametime',
       need(match('#now','ctl','0..2000000000')),
       'execute in minecraft:overworld run '+call('hall'))
    fn('hall',
       f'execute as @a[scores={{{S["guide"]}=1..}}] at @s unless dimension minecraft:overworld run '+call('exit'),
       f'execute as @a[scores={{{S["guide"]}=1..}}] at @s if dimension minecraft:overworld unless entity {eligible} run '+call('exit'),
       f'execute as {online} at @s if dimension minecraft:overworld run '+call('player'),
       call('pair/seek'))
    fn('exit',call('forget'),f'scoreboard players reset @s {S["guide"]}')
    fn('player',
       f'execute if {match("@s","run","1..")} run '+call('pair/check'),
       f'execute unless {match("@s","guide",1)} run '+call('help'),
       f'execute if {match("@s","in","1..")} run '+call('input'),
       f'execute if {match("@s","in","..-1")} run '+setv('@s','in',0),
       f'scoreboard players enable @s {S["in"]}')
    def link(label,code):
        return {'text':label,'color':'aqua','clickEvent':{'action':'run_command','value':f'/trigger {S["in"]} set {code}'}}
    fn('help',setv('@s','guide',1),
       'tellraw @s '+json.dumps([
         {'text':'Crosswind Survey: bring a second Articuno reader. Stand on the north wall shelf and the south vault shelf. Face your inlaid clue, then ','color':'yellow'},
         link('[Observe and volunteer]',1),{'text':'. Two matching observations within eight seconds form a local pair. '},
         link('[Repeat directions]',5),{'text':' or '},link('[Leave the survey]',9),{'text':'. The passage stays open.'}],
         separators=(',',':')))
    fn('input',cop('#input','ctl','@s','in'),setv('@s','in',0),
       f'execute if {match("#input","ctl",9)} run return run '+call('cancel'),
       f'execute if {match("#input","ctl",5)} run return run '+call('help'),
       f'execute if {match("@s","done",1)} run return run '+say('This pair already compared its readings. No new reward or dungeon clear.','gray'),
       f'execute if {match("#input","ctl",1)} run return run '+call('observe'),
       f'execute if {match("#input","ctl","3..4")} run return run '+call('compare/input'),'return 0')
    fn('cancel',call('forget'),say('You left the local Crosswind Survey.','gray'),'return 1')
    fn('observe',
       f'execute if {match("@s","run","1..")} run return run '+say('Your two readings are already held. Meet at the compare pads.'),
       *(f'execute if entity {selector(extra=where(VIEWS[i][0],.38),ground=True)} run return run '+call(f'observe/{i}') for i in (1,2)),
       say('Stand at the center of one reader shelf, then aim at its physical inlay.','yellow'))
    def timer(field,delta):
        return [cop('@s',field,'#now','ctl'),add('@s',field,delta)]
    for n,(seat,target,mat) in VIEWS.items():
        obj(f'data/{NS}/predicate/target/{n}.json',{'condition':'minecraft:location_check','predicate':
            {'position':{axis:{'min':v,'max':v+.999999} for axis,v in zip('xyz',target)}}})
        fn(f'observe/{n}',*witness(seat,FLOORS[seat]),need(f'block {xyz(target)} minecraft:{mat}'),
           setv('#ray','ctl',0),
           f'execute store result score #hit {S["ctl"]} anchored eyes positioned ^ ^ ^0.20 anchored feet run '+call(f'ray/{n}'),
           f'execute unless {match("#hit","ctl",1)} run return run '+say('That line does not touch the inlay first. Try looking directly at it from this shelf.','yellow'),
           add('@s','leave',0),cop('@s','stamp','@s','leave'),setv('@s','role',n),*timer('offer',OFFER),
           say(f'{NAMES[n]}: sightline recorded. Wait here for the other reader.'),'return 1')
        fn(f'ray/{n}',need('loaded ~ ~ ~'),
           f'execute if predicate {NS}:target/{n} if block ~ ~ ~ minecraft:{mat} run return 1',
           'execute unless block ~ ~ ~ minecraft:air unless block ~ ~ ~ minecraft:cave_air run return 0',
           add('#ray','ctl',1),need(match('#ray','ctl','..68')),
           f'execute positioned ^ ^ ^0.20 run return run '+call(f'ray/{n}'))
    def role(who,i):
        return match(who,'role',i)
    def online_role(i,pt,r,more=''):
        return selector('@a',where(pt,r),f'{S["role"]}={i}'+(','+more if more else ''))
    seek=[]
    for i in (1,2):
        seats=online_role(i,VIEWS[i][0],.38)
        seek += [setv(f'#n{i}','ctl',0),f'execute as {seats} at @s if dimension minecraft:overworld unless {match("@s","run","1..")} if {compare("@s","offer",">","#now","ctl")} if {compare("@s","leave","=","@s","stamp")} run '+call(f'pair/candidate/{i}')]
        fn(f'pair/candidate/{i}',add(f'#n{i}','ctl',1),f'tag @s add owfw.offer{i}')
    fn('pair/seek',*(f'tag @a[tag=owfw.offer{i}] remove owfw.offer{i}' for i in (1,2)),*seek,
       f'execute if {match("#n1","ctl",1)} if {match("#n2","ctl",1)} if {match("#serial","ctl","..1999999999")} run '+call('pair/bind'),
       *(f'tag @a[tag=owfw.offer{i}] remove owfw.offer{i}' for i in (1,2)))
    fn('pair/bind',add('#serial','ctl',1),
       *(f'execute as @a[tag=owfw.offer{i},limit=1] at @s run '+call('pair/bind/self') for i in (1,2)))
    fn('pair/bind/self',cop('@s','run','#serial','ctl'),*timer('lease',LEASE),setv('@s','offer',0),
       setv('@s','done',0),setv('@s','answer',0),
       'tellraw @s '+json.dumps([
         {'text':'Both sightlines are recorded. Wall Reader: north compare pad. Vault Reader: south compare pad. Choose the same reading within five seconds. ','color':'yellow'},
         link('[Copper Wall / Ice Vault]',3),{'text':'  '},link('[Ice Wall / Copper Vault]',4)],separators=(',',':')),
       'return 1')
    active=f'{S["run"]}=1..'
    finished=f'{S["done"]}=0'
    partner=selector('@a',scores=active)
    def valid_local():
        return [need(compare('@s','leave','=','@s','stamp')),need(compare('@s','lease','>','#now','ctl'))]
    fn('pair/check',
       f'execute unless {compare("@s","leave","=","@s","stamp")} run return run '+call('forget'),
       f'execute unless {compare("@s","lease",">","#now","ctl")} run return run '+call('forget'),
       cop('#r','ctl','@s','run'),cop('#role','ctl','@s','role'),setv('#peers','ctl',0),
       f'execute as {partner} at @s if dimension minecraft:overworld if {compare("@s","run","=","#r","ctl")} unless {compare("@s","role","=","#role","ctl")} if {compare("@s","leave","=","@s","stamp")} if {compare("@s","lease",">","#now","ctl")} run '+add('#peers','ctl',1),
       f'execute unless {match("#peers","ctl",1)} run '+call('forget'))
    fn('compare/input',need(match('@s','run','1..')),*valid_local(),
       *(f'execute if {role("@s",i)} if entity {selector(extra=where(PADS[i],.60),ground=True)} run return run '+call(f'compare/{i}') for i in (1,2)),
       say('Both readers need their own compare pads: Wall Reader north, Vault Reader south.','yellow'))
    for i in (1,2):
        other=3-i
        peer=online_role(other,PADS[other],.60,active+','+finished)
        fn(f'compare/{i}',*witness(PADS[i],FLOORS[PADS[i]]),
           f'execute if {match("#input","ctl",4)} run return run '+call('compare/wrong'),
           *timer('answer',WINDOW),cop('#r','ctl','@s','run'),
           'tag @a[tag=owfw.compare] remove owfw.compare',setv('#peers','ctl',0),
           f'execute as {peer} at @s if dimension minecraft:overworld if entity @s[nbt={{OnGround:1b}}] if {compare("@s","run","=","#r","ctl")} if {compare("@s","leave","=","@s","stamp")} if {compare("@s","lease",">","#now","ctl")} if {compare("@s","answer",">","#now","ctl")} run '+call(f'compare/peer/{other}'),
           f'execute if {match("#peers","ctl",1)} run return run '+call('compare/record'),
           say('Your reading is ready. The other reader has five seconds to confirm from their own pad.'))
        fn(f'compare/peer/{i}',*witness(PADS[i],FLOORS[PADS[i]]),add('#peers','ctl',1),'tag @s add owfw.compare')
    fn('compare/wrong',cop('#r','ctl','@s','run'),
       f'execute as {partner} at @s if dimension minecraft:overworld if {compare("@s","run","=","#r","ctl")} run '+setv('@s','answer',0),
       say('Those materials are reversed. Both readers can retry from their pads.','yellow'))
    fn('compare/record',setv('@s','done',1),setv('@s','answer',0),
       f'execute as @a[tag=owfw.compare,limit=1] run '+call('compare/confirmed'),
       'tag @a[tag=owfw.compare] remove owfw.compare',
       say('Crosswind Survey: both readers confirmed Copper Wall / Ice Vault. This is not a dungeon clear.','green'),'return 1')
    fn('compare/confirmed',setv('@s','done',1),setv('@s','answer',0),
       say('Crosswind Survey: both readers confirmed Copper Wall / Ice Vault. This is not a dungeon clear.','green'))
    return out,evidence

def export(job,proof,output):
    files,evidence=build(job,proof)
    with ZipFile(output,'x',compression=ZIP_DEFLATED,compresslevel=9) as pack:
        for p,content in sorted(files.items()):
            info=ZipInfo(p,date_time=(2024,1,1,0,0,0))
            info.compress_type=ZIP_DEFLATED
            pack.writestr(info,content)
    return evidence

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('job','proof','output'):
        p.add_argument(k,type=Path)
    a=p.parse_args()
    print(json.dumps(export(a.job,a.proof,a.output),indent=2))
