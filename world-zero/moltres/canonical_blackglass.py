"""Proof-bound Ashford Pick mining on the three exact Scoria dry faces, OFF by default."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from blackglass_copper_hosts import evaluate, load_field, read_profile, pos, lower, above
from realm_harvest import PROFILES, item
from profession_chains import BASE as RECIPE_BASE, compile_graph

NS = 'origins_canonical_blackglass'
O = 'owxb_'
COOLDOWN, LEASE, WEAR, HITS = 700, 100, 3, 3
SLOTS = tuple(f'{kind}.{i}' for kind, count in [('hotbar', 9), ('inventory', 27)] for i in range(count))
PROFILE = PROFILES['moltres']
TOOL = 'minecraft:wooden_pickaxe[custom_model_data=423232,custom_data~{origins_realm_harvest:{realm:3,tier:1,tool:1b}}]'
STOCK = {q: item(PROFILE, 'material', q) for q in (1, 2, 3)}
NEEDS = ('owca_gate', 'owpa_gate', 'owxt_gate', O+'gate')
ELIGIBLE = 'gamemode=adventure,tag=owxt.issued,tag=owrh.issued3,scores={owz_realm=3,owrh_id=1..,owrh_rank=1..}'


def bind(root):
    fields = root/'fields-six' if (root/'fields-six').is_dir() else root/'fields'
    mask = root/'continent/Continental-Masks.json.gz'
    profile_hash = read_profile(ROOT/'realm_harvest.py')
    cells, route, digest = load_field(fields/'Scoria-Foothills-Sparse-Job.json',
                                      fields/'Scoria-Foothills-Proof.json', mask)
    sites, paths = evaluate(cells, route)
    if any((x,y+2,z) in cells for site in sites for x,y,z in [site['standing_feet']]):
        raise ValueError('A Scoria stance lacks third-block swing clearance')
    graph = compile_graph(json.loads(RECIPE_BASE.read_text()))
    recipes = {r['id']:r['inputs'] for r in graph['recipes']}
    if (recipes.get('blackglass_rivet') != {'blackglass_copper': 2}
        or recipes.get('cistern_fitting') != {'blackglass_rivet': 1, 'blackglass_copper': 1}
        or graph['items']['cistern_fitting']['cmd'] != 423244
        or PROFILE['respawn'] != COOLDOWN):
        raise ValueError('Approved Moltres loop changed')
    return dict(nodes=sites, dry_gate_steps=paths, mask_sha256=digest,
                existing_item_profile_sha256=profile_hash, minimum_copper_for_fitting=3,
                runtime_armed=False, client_verified=False)


from harvest_feedback import actionbar, countdown
def build(sites=()):
    f = {}
    def put(k, *commands): f[k] = '\n'.join(commands) + '\n'
    def call(k): return f'function {NS}:{k}'
    def guard(test): return 'execute unless '+test+' run return 0'
    def say(s): return 'tellraw @s '+json.dumps({'text': s})
    def setv(k, n, a='@s'): return f'scoreboard players set {a} {O+k} {n}'
    def add(k, n, a='@s'): return f'scoreboard players add {a} {O+k} {n}'
    def op(a, k, operator, b, j):
        return f'scoreboard players operation {a} {O+k} {operator} {b} {O+j}'
    def gate(k): return f'score #armed {k} matches 1'
    def world(command): return 'execute in minecraft:overworld '+command
    registered = 'gate now phase period owner lease due hits last delta quality next placed out wait'.split()
    load = [*(f'scoreboard objectives add {O+k} dummy' for k in registered if sites or k=='gate'),
            setv('gate',0,'#armed')]
    if not sites:
        put('load',*load)
        put('tick','return 0')
        return f
    load.append(setv('wait',20,'#twenty'))
    if len(sites) != 3:
        raise ValueError('Require the three reviewed Scoria nodes')
    checks = [guard(gate(k)) for k in NEEDS]
    cleanup = world('run kill @e[type=minecraft:interaction,tag=owxb.node]')
    put('operator/disarm', setv('gate',0,'#armed'), cleanup, *(call('release/'+s['id']) for s in sites))
    put('operator/arm', guard('dimension minecraft:overworld'), *checks[:-1],
        *(guard('function '+NS+':ore/'+s['id']) for s in sites), setv('gate',1,'#armed'),'return 1')
    put('operator/place_hosts', guard('dimension minecraft:overworld'),
        guard('score #armed '+O+'gate matches 0'), 'execute if entity @a run return 0',
        *(guard('function '+NS+':empty_or_existing/'+s['id']) for s in sites),
        *(call('place/'+s['id']) for s in sites),
        *(guard('function '+NS+':ore/'+s['id']) for s in sites), 'return 1')
    tick = [*(f'execute unless {gate(k)} in minecraft:overworld run kill @e[type=minecraft:interaction,tag=owxb.node]'
              for k in NEEDS),
            *checks, 'execute store result score #global owxb_now run time query gametime',
            op('#global','phase','=','#global','now'),
            setv('period',10,'#global'), op('#global','phase','%=','#global','period')]
    for site in sites:
        k,h,p = site['id'],tuple(site['host']),tuple(site['standing_feet'])
        a = '#'+k
        load.extend([add('due',0,a),call('release/'+k)])
        x,y,z=p
        loc=f'{x+.5+.32*(h[0]-x):g} {y} {z+.5+.32*(h[2]-z):g}'
        marker=f'@e[type=minecraft:interaction,tag=owxb.{k},distance=..0.19,sort=nearest,limit=1]'
        work=f'@s[{ELIGIBLE},x={x+.5},y={y},z={z+.5},distance=..0.85,nbt={{DeathTime:0s}}]'
        common=[guard('dimension minecraft:overworld'),*(guard('loaded '+pos(t)) for t in (h,p)),
                guard('block '+pos(lower(h))+' '+site['host_base']),
                guard('block '+pos(lower(p))+' '+site['standing_floor']),
                *(guard('block '+pos(t)+' minecraft:air') for t in (above(h),p,above(p),(x,y+2,z)))]
        put('ore/'+k,*common,guard('block '+pos(h)+' minecraft:copper_ore'),'return 1')
        put('empty_or_existing/'+k,*common,
            'execute if block '+pos(h)+' minecraft:copper_ore run return 1',
            guard('block '+pos(h)+' minecraft:air'),
            'execute positioned '+pos(h)+' if entity @e[dx=0,dy=1,dz=0] run return 0','return 1')
        put('place/'+k,'execute if entity @a run return 0',guard('score #armed '+O+'gate matches 0'),
            guard('function '+NS+':empty_or_existing/'+k),
            'execute if block '+pos(h)+' minecraft:air run setblock '+pos(h)+' minecraft:copper_ore keep')
        tick += [
           world(f'positioned {loc} unless function {NS}:ore/{k} run kill {marker}'),
           world(f'positioned {loc} if function {NS}:ore/{k} if entity @a[{ELIGIBLE},distance=..15] unless entity {marker} '
                 f'run summon minecraft:interaction ~ ~ ~ {{width:.52f,height:1.25f,response:1b,Tags:["owxb.node","owxb.{k}"]}}'),
           world(f'positioned {loc} if function {NS}:ore/{k} as {marker} run '+call('node/'+k))]
        put('release/'+k,*(setv(obj,v,a) for obj,v in (('owner',0),('lease',0),('hits',0),('last',0),('quality',1))))
        put('node/'+k,
            f'execute if score {a} {O}due matches 1.. if score {a} {O}due <= #global {O}now run '+setv('due',0,a),
            f'execute if score {a} {O}owner matches 1.. if score {a} {O}lease <= #global {O}now run '+call('release/'+k),
            op(a,'delta','=','#global','now'),op(a,'delta','-=',a,'last'),
            f'execute if score #global {O}phase matches 0 if score {a} {O}due matches 0 if score {a} {O}owner matches 0 run particle minecraft:happy_villager ~ ~0.5 ~ .11 .10 .11 0 1 normal @a[distance=..10]',
            f'execute if score #global {O}phase matches 0 if score {a} {O}due matches 1.. run particle minecraft:smoke ~ ~0.3 ~ .12 .10 .12 0 1 normal @a[distance=..10]',
            f'execute if score #global {O}phase matches 0 if score {a} {O}owner matches 1.. if score {a} {O}delta matches 8..14 run particle minecraft:crit ~ ~0.6 ~ .08 .12 .08 0 2 normal @a[distance=..7]',
            f'execute if data entity @s attack on attacker if entity {work} if function origins_canonical_class:eligible/starter_slot_1 if items entity @s weapon.mainhand {TOOL} run '+call('hit/'+k),
            'execute if data entity @s attack run data remove entity @s attack')
        put('recovering/'+k,*countdown(O,a,O+'due','#global',O+'now','Blackglass vein · ready in '))
        put('claimed/'+k,*countdown(O,a,O+'lease','#global',O+'now','Claimed by another worker · releases in '))
        put('hit/'+k,
            *checks,guard('function '+NS+':ore/'+k),
            f'execute if score {a} {O}due matches 1.. run return run '+call('recovering/'+k),
            f'execute if score @s {O}next > #global {O}now run return 0',
            f'execute if score {a} {O}owner matches 1.. unless score {a} {O}owner = @s owrh_id run return run '+call('claimed/'+k),
            f'execute unless score @s owrh_uses3 matches {WEAR}..12 run return run '+say('Your Ashford Pick needs a Cistern Fitting.'),
            f'execute if score {a} {O}hits matches {HITS-1} run return run '+call('harvest/'+k),
            f'execute if score {a} {O}owner matches 0 run '+call('release/'+k),
            f'scoreboard players operation {a} {O}owner = @s owrh_id',
            op(a,'lease','=','#global','now'),add('lease',LEASE,a),
            f'execute if score {a} {O}hits matches 1 if score {a} {O}delta matches 8..14 run '+add('quality',1,a),
            add('hits',1,a), op(a,'last','=','#global','now'),call('swing'),
            actionbar('Work the node again when the sparks appear. Three hits harvest; the sparks mark the quality window.'))
        put('harvest/'+k,
            guard(f'score {a} {O}owner = @s owrh_id'),
            guard(f'score @s owrh_uses3 matches {WEAR}..12'),
            op('@s','out','=',a,'quality'),
            f'execute if score {a} {O}delta matches 8..14 run '+add('out',1),
            setv('placed',0),
            *(f'execute if score @s {O}out matches {q} run '+call('deliver/'+str(q)) for q in STOCK),
            f'execute unless score @s {O}placed matches 1 run return run '+say('Clear one inventory slot. No material or wear changed.'),
            f'scoreboard players remove @s owrh_uses3 {WEAR}',
            op(a,'due','=','#global','now'),add('due',COOLDOWN,a),call('release/'+k), call('swing'),
            say('Blackglass Copper extracted. The exposed face will recover.'))
    put('load',*load)
    put('swing',op('@s','next','=','#global','now'),add('next',6))
    for q,value in STOCK.items():
        put('deliver/'+str(q),*(f'execute if score @s {O}placed matches 0 unless items entity @s {slot} * '
            f'store success score @s {O}placed run item replace entity @s {slot} with {value} 1' for slot in SLOTS))
    put('tick',*tick)
    return f


def write(out, evidence=None):
    files = build(evidence['nodes'] if evidence else ())
    def emit(z,name,content):
        z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),content,ZIP_DEFLATED,compresslevel=9)
    with ZipFile(out,'x') as z:
        emit(z,'pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'ORIGINS · Canonical Blackglass mining (OFF)'}}))
        for tag in ('load','tick'):
            emit(z,f'data/minecraft/tags/function/{tag}.json',json.dumps({'values':[NS+':'+tag]}))
        for k,commands in sorted(files.items()):
            emit(z,f'data/{NS}/function/{k}.mcfunction',commands)
        if evidence:
            emit(z,'origins-canonical-blackglass-evidence.json',json.dumps(evidence,sort_keys=True))
    return sha256(out.read_bytes()).hexdigest()


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--evidence-root',type=Path)
    a = p.parse_args()
    print(write(a.output,bind(a.evidence_root) if a.evidence_root else None))
