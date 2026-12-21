"""OFF exact current native Workshop craft+field request/menu bridge. No writer authority."""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from hashlib import sha256
import json,re
import workshop_native_cas as w
from iceglass_commercial_miner import SHELF_GEOMETRY,verify_shelf_geometry,need
NS='origins_native_workshop_input'
GATE='owfn_gate';HOST='owfn_host';INPUT='owfn_input';PENDING='owfn_pending'
REALMS={'articuno':(1,(-1175.5,116,-501.5)), 'zapdos':(2,(672.5,79,290.5)), 'moltres':(3,(-895.5,104,673.5))}
FIELDS={'frostiron_brace':70,'reedlock_poultice':80,'cistern_fitting':90}
def h(v):return sha256(v).hexdigest()
def score(k,n):return f'score @s {k} matches {n}'
def guard(s):return 'execute unless '+s+' run return 0'
def fn(s):return 'function '+NS+':'+s
def say(s):return 'tellraw @s '+json.dumps({'text':s},separators=(',',':'))
def near(r):return 'entity @s[x=%s,y=%s,z=%s,distance=..3]' % REALMS[r][1]
def build(geometry,graph,workshop):
    verify_shelf_geometry(geometry);book=w.Book(graph,workshop,physical_geometry=geometry);source=w.read(workshop,w.WORKSHOP);f={};orders={}
    def put(k,*rows):f[f'data/{NS}/function/{k}.mcfunction']='\n'.join(rows)+'\n'
    gates=[guard('dimension minecraft:overworld'),guard('score #armed owca_gate matches 1'),*(guard(f'score #{r} owrp_gate matches 0') for r in REALMS),guard(f'score #armed {GATE} matches 1'),guard(f'score #native_host {HOST} matches 1')]
    put('load',*(f'scoreboard objectives add owfn_{k} dummy' for k in ('gate','host','now','pending','profile','p_realm','p_tick','p_leave','seen','oldrealm','oldleave','oldprofile','age')),
        'scoreboard objectives add owfn_leave minecraft.custom:minecraft.leave_game',f'scoreboard objectives add {INPUT} trigger',f'scoreboard players set #armed {GATE} 0',f'scoreboard players set #native_host {HOST} 0',f'scoreboard players reset * {INPUT}','scoreboard players reset * owfn_seen','return 1')
    put('operator/arm',*gates[:-2],guard(f'score #native_host {HOST} matches 1'),f'scoreboard players set #armed {GATE} 1','return 1')
    put('operator/disarm',f'scoreboard players set #armed {GATE} 0',f'scoreboard players reset * {INPUT}','scoreboard players reset * owfn_seen','return 1')
    tick=[*gates,'execute store result score #now owfn_now run time query gametime','execute unless score #now owfn_now matches 0..2147483000 run return run '+fn('operator/disarm')]
    graph_data=json.loads(graph)
    for realm,(rid,coords) in REALMS.items():
        profile='owze_id' if realm=='articuno' else 'owrh_id'
        player=f'@a[gamemode=adventure,tag=owxt.issued,nbt={{DeathTime:0s,OnGround:1b}},scores={{owz_realm={rid},owz_entry_safe=..0,{profile}=1..}}]'
        tick.append(f'execute as {player} at @s unless entity @s[nbt={{Health:0.0f}}] if function origins_professions:court/{realm} run '+fn('player/'+realm))
        command=source[w.P+'player/'+realm+'.mcfunction'].decode()
        lines=[guard('dimension minecraft:overworld'),guard(f'entity @s[gamemode=adventure,nbt={{DeathTime:0s,OnGround:1b}},scores={{owz_realm={rid},{profile}=1..}}]'),guard(f'function origins_professions:court/{realm}')]
        put('player/'+realm,*lines,'scoreboard players add @s owfn_leave 0',
            f'execute if score @s {INPUT} matches 1.. run '+fn('request/'+realm),f'scoreboard players set @s {INPUT} 0',f'scoreboard players enable @s {INPUT}','scoreboard players operation @s owfn_seen = #now owfn_now','scoreboard players operation @s owfn_oldrealm = @s owz_realm','scoreboard players operation @s owfn_oldleave = @s owfn_leave',f'scoreboard players operation @s owfn_oldprofile = @s {profile}')
        request=[*lines,guard('score @s owfn_oldrealm = @s owz_realm'),guard('score @s owfn_oldleave = @s owfn_leave'),guard(f'score @s owfn_oldprofile = @s {profile}'),guard(score('owfn_seen','0..')),'scoreboard players set @s owfn_age -1','scoreboard players operation @s owfn_age = #now owfn_now','scoreboard players operation @s owfn_age -= @s owfn_seen',guard(score('owfn_age','0..1')),
          f'execute if score @s {PENDING} matches 1.. run return run '+say('A native request remains pending. Nothing has been spent by this input bridge.'),
          f'execute if score @s {INPUT} matches 1 if {near(realm)} run return run '+fn('menu/craft/'+realm),f'execute if score @s {INPUT} matches 8 run return run '+fn('menu/field/'+realm)]
        menus={'craft':[say('Workshop — select one exact grade. Native authority validates and settles. ')],'field':[say('Field Kit — hold the exact crafted grade in your offhand. ')]}
        for (key,q),recipe in sorted(book.recipes.items()):
            if recipe.realm!=realm:continue
            for kind,code in [('craft',recipe.code+q),*([('field',FIELDS[key]+q)] if key in FIELDS else [])]:
                pattern=f'owrp_input matches {code} run function origins_professions:'+('craft/' if kind=='craft' else 'use/')+f'{key}/{q}'
                need(pattern in command,'exact old request command changed')
                orders[code]={'realm':realm,'key':key,'grade':q,'kind':kind,'source':w.h(source[w.P+('craft/' if kind=='craft' else 'use/')+f'{key}/{q}.mcfunction'])}
                prefix=f'execute if score @s {INPUT} matches {code}'+(f' if {near(realm)}' if kind=='craft' else '')
                request.append(prefix+' run return run '+fn('stamp/'+str(code)))
                # Capture exact request code only; never stock or mutation.
                put('stamp/'+str(code),guard(f'function origins_professions:court/{realm}'),*( [guard(near(realm))] if kind=='craft' else []),
                    f'execute if score @s {PENDING} matches 1.. run return 0',
                    f'scoreboard players operation @s owfn_profile = @s {profile}','scoreboard players operation @s owfn_p_realm = @s owz_realm','scoreboard players operation @s owfn_p_tick = #now owfn_now','scoreboard players operation @s owfn_p_leave = @s owfn_leave',f'scoreboard players set @s {PENDING} {code}',say('Native request submitted. No payment or effect has occurred.'))
                name=graph_data['items'][key]['name']
                menus[kind].append('tellraw @s '+json.dumps([{'text':f'[{name} Q{q}]','color':'green','clickEvent':{'action':'run_command','value':f'/trigger {INPUT} set {code}'}}],separators=(',',':')))
        put('request/'+realm,*request,'return 0')
        for kind,rows in menus.items():put('menu/'+kind+'/'+realm,*rows,'return 1')
    tick.append(f'scoreboard players reset @a[scores={{{INPUT}=1..}}] {INPUT}')
    put('tick',*tick)
    for k in ('load','tick'):f[f'data/minecraft/tags/function/{k}.json']=json.dumps({'values':[NS+':'+k]},sort_keys=True)
    f['pack.mcmeta']=json.dumps({'pack':{'pack_format':48,'description':'OFF Native Workshop request/menu — no item or wear authority'}})
    f['origins-native-workshop-input.json']=json.dumps({'schema':'origins/native-workshop-input/1','geometry':SHELF_GEOMETRY,'workshop':w.WORKSHOP,'orders':orders,'active':False,'nativeHostMounted':False,'mutationAuthority':False,'mailbox':'per-player score, pending written last; independent native accepted trigger callback required; no in-pack acknowledgement'},sort_keys=True)
    need(len(orders)==24,'missing exact native order roster')
    allcmd='\n'.join(v for k,v in f.items() if k.endswith('.mcfunction'))
    need(not any(v in allcmd for v in (' run give ',' run clear ','item replace','item modify','effect give','scoreboard players set #native_host owfn_host 1','scoreboard players reset * owfn_pending','scoreboard players reset @s owfn_pending')),'unexpected native input mutation')
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for k,v in sorted(f.items()):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
    return out.getvalue()
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('geometry','graph','workshop','out'):p.add_argument(k,type=Path)
    a=p.parse_args();raw=build(a.geometry.read_bytes(),a.graph.read_bytes(),a.workshop.read_bytes())
    with a.out.open('xb') as f:f.write(raw)
    print(h(raw))
