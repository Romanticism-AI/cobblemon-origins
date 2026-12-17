"""Offline arithmetic/replay checked against a canonical rehearsal's compiled packs."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
from zipfile import ZipFile

RECIPES = Path(__file__).resolve().parents[2] / 'profession_chains.json'
REALMS = (
    ('Articuno', 'Frostpine', 'frostpine', 'finish', 'owze_dur'),
    ('Zapdos', 'Stormfern', 'stormfern', 'finish', 'owrh_uses2'),
    ('Moltres', 'Blackglass-Copper', 'blackglass', 'harvest', 'owrh_uses3'),
)


def compiled(z, label, namespace):
    name = 'ORIGINS-Private-Rehearsal/datapacks/ORIGINS-Canonical-' + label + '-OFF.zip'
    with ZipFile(BytesIO(z.read(name))) as pack:
        prefix = f'data/{namespace}/function/'
        return {n[len(prefix):-len('.mcfunction')]: pack.read(n).decode('utf8')
                for n in pack.namelist() if n.startswith(prefix) and n.endswith('.mcfunction')}


def one(pattern, text):
    matches = re.findall(pattern, text, flags=re.M)
    if len(matches) != 1:
        raise ValueError(f'Expected exactly one compiled match for {pattern}: {matches}')
    return int(matches[0])


def require(fragment, text):
    if fragment not in text:
        raise ValueError(f'Expected approved compiled rule: {fragment}')


def cycle(capacity, wear, restore, cost):
    """Conserve inputs; harvest until a full-value repair fits, then pay."""
    seen = {}
    rows = []
    current = capacity
    while current not in seen:
        seen[current] = len(rows)
        n = 0
        remaining = current
        while remaining > capacity-restore or n < cost:
            if remaining < wear:
                raise ValueError('Conserved closed loop cannot afford prerequisites')
            remaining -= wear
            n += 1
        rows.append(dict(start=current, harvests=n, uses_before_repair=remaining,
                         uses_after_repair=remaining+restore, stock_surplus=n-cost))
        current = remaining+restore
    return dict(initial=rows[:seen[current]], repeating=rows[seen[current]:])


def workshop_recipe(compiled_workshop, recipes, machine_id):
    spec = recipes[machine_id]
    command = compiled_workshop[f'craft/{machine_id}/1']
    require(f'origins_craft:{{key:"{machine_id}",quality:1}}', command)
    require('scoreboard players add @s', command)
    require('run give @s', command)
    for key, count in spec['inputs'].items():
        require(f'Need {count} authentic {key.replace("_", " ").title()} Q1 or better.', command)
    return spec['inputs']


def audit(rehearsal):
    recipes = {r['id']:r for r in json.loads(RECIPES.read_text())['recipes']}
    with ZipFile(rehearsal) as z:
        tools = compiled(z,'Tools','origins_canonical_tool_issue')
        shop = compiled(z,'Workshops','origins_professions')
        timber = compiled(z,'Repair-Kit','origins_canonical_repair_kit')
        starter = compiled(z,'Starter-Service','origins_canonical_contract')
        wrap = workshop_recipe(shop,recipes,'stormfern_wrap')
        poultice = workshop_recipe(shop,recipes,'reedlock_poultice')
        rivet = workshop_recipe(shop,recipes,'blackglass_rivet')
        fitting = workshop_recipe(shop,recipes,'cistern_fitting')
        require('owxk_paid matches 2', timber['craft'])
        require('with minecraft:paper[custom_model_data=423212', timber['place/1'])
        costs = (2, wrap['stormfern_fiber'],
                 fitting['blackglass_copper'] + fitting['blackglass_rivet']*rivet['blackglass_copper'])
        output = {}
        for i, (realm, pack, namespace, terminal, tool_score) in enumerate(REALMS):
            key = realm.lower()
            f = compiled(z,pack,'origins_canonical_'+namespace)
            names = sorted(k.split('/')[1] for k in f if k.startswith(terminal+'/'))
            if len(names)!=3:
                raise ValueError(f'{realm} no longer has exactly three approved shared nodes')
            node = names[0]
            harvest, hit = f[f'{terminal}/{node}'], f[f'hit/{node}']
            restore_cmd = (timber['repair'] if i==0 else f['service/grade/1'] if i==1
                           else shop['use/cistern_fitting/1'])
            cap = one(rf'players set @s {tool_score} (\d+)$', tools['init/'+key])
            restore = one(rf'players add @s {tool_score} (\d+)$', restore_cmd)
            if i==0:
                require('Hold one basic Stillwing Repair Kit', restore_cmd)
            require(f'{tool_score} matches 0..{cap-restore}', restore_cmd)
            require('tag=!owxt.issued', tools['issue/'+key])
            require(f'owxw_r{i+1} matches 3',starter['player/'+key])
            require('run item modify entity @s weapon.offhand',starter['finish/'+key])
            require('onboarding/'+key+'/3',starter['finish/'+key])
            per_harvest = one(r'hits matches (\d+) run return run function', hit)+1
            require('with minecraft:',f['deliver/1'])
            require(' 1\n',f['deliver/1'])
            if i<2:
                require(':wear', hit)
                require(':wear', harvest)
                per_hit = one(rf'remove @s {tool_score} (\d+)$', f['wear'])
                wear = per_harvest*per_hit
            else:
                per_hit = 0
                wear = one(rf'remove @s {tool_score} (\d+)$', harvest)
                require(f'{tool_score} matches {wear}..{cap}',hit)
            lease = one(r'players add #[^ ]+ (?:owxft_lock|owxsf_until|owxb_lease) (\d+)$',hit)
            cooldown = one(r'players add #[^ ]+ (?:owxft_due|owxsf_ready|owxb_due) (\d+)$',harvest)
            require('unless score',hit)
            require(':claimed/'+node,hit)
            if any(re.search(r'players (?:set|add|remove) @s owzp_(?:xp|lv|pt) ', text)
                   for text in (*f.values(), *shop.values(), *timber.values())):
                raise ValueError('Gathering/workshop commands unexpectedly write character progression')
            output[realm] = dict(approved_nodes=names, successful_hits=per_harvest, raw_per_node=1,
                issued_uses=cap, uses_per_completed_harvest=wear, uses_per_abandoned_accepted_hit=per_hit,
                first_hit_lease_ticks=lease, shared_regeneration_ticks=cooldown, raw_per_basic_repair=costs[i],
                basic_repair_uses=restore, repair_allowed_at_or_below=cap-restore,
                net_uses_from_harvesting_one_repairs_ingredients=restore-costs[i]*wear,
                conserve_repair_ingredients=cycle(cap,wear,restore,costs[i]),
                two_players_from_empty_require_raw=2*costs[i],
                minimum_renewals_for_both_basic_parts=max(0,2*costs[i]-len(names)))
        zap = output['Zapdos']
        uses = zap['issued_uses']
        fiber = parts = drinks = 0
        trace = []
        def snap(action):
            trace.append(dict(action=action,shears_uses=uses,fiber=fiber,wraps=parts,poultices=drinks))
        snap('tool issued (once)')
        for _ in range(3):
            uses-=zap['uses_per_completed_harvest']; fiber+=zap['raw_per_node']; snap('successful node')
        fiber-=wrap['stormfern_fiber']; parts+=1; snap('craft Q1 Stormfern Wrap')
        fiber-=poultice['stormfern_fiber']; parts-=poultice['stormfern_wrap']; drinks+=1; snap('craft Q1 Reedlock Poultice')
        uses-=zap['uses_per_completed_harvest']; fiber+=zap['raw_per_node']; snap('successful node after renewal')
        require('owrh_uses2 matches 1..12',f_zap_hit(z))
        blocked_by_current_pack='safety/stormfern_reserve' in shop
        if blocked_by_current_pack:
            for q in (1,2,3):
                require('unless function origins_professions:safety/stormfern_reserve',
                        shop[f'craft/reedlock_poultice/{q}'])
        if (uses,fiber,parts,drinks)!=(0,1,0,1):
            raise ValueError('The reviewed legal softlock trace changed')
    return dict(rehearsal_sha256=sha256(rehearsal.read_bytes()).hexdigest(), realms=output,
                character_xp_from_harvest_craft_or_routine_repair=0,
                zapdos_recovery_softlock_without_reserve_guard=dict(trace=trace, solo_closed=True,
                  reserve_guard_present_in_audited_pack=blocked_by_current_pack,
                  reasons=['No further harvesting at 0 uses','A Wrap costs 2 Fiber; only 1 left',
                           'Poultice cannot be a service part or be reversed','Tool issuance is once per account']),
                scope='Offline audited command arithmetic; assumes approved gates open, clean successful harvests and inventory room. Not a live market, route pace, or Cobblemon test.')


def f_zap_hit(z):
    return compiled(z,'Stormfern','origins_canonical_stormfern')['hit/shelf']


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('rehearsal',type=Path)
    report = audit(parser.parse_args().rehearsal)
    print(json.dumps(report,indent=2,ensure_ascii=False))
