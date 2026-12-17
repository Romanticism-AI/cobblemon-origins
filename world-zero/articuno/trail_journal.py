"""Private Articuno itinerary, bound to author coordinates and game-owned evidence."""
import json

NAMESPACE = 'origins_journal'
CHECKS = (
    ('stillwing_service_3', 'owzc_class', 'Enroll for this private Hunter trial at Trail Desk: /trigger owzc_input set 2.'),
    ('frostpine_hollow', 'owzc_level', 'Follow Shelterwood Pass to Frostpine Hollow. Training victories unlock the temporary Hunter pilot.'),
    ('moraine_intake', 'om_paid', 'Follow the sheltered bank to the Intake; learn the surge signal and use raised ground.'),
    ('hangingwater_forge', 'owzf_mining', 'Carry the Moraine record to Hangingwater Forge and request the Tier II tool with /trigger owzf_work set 4.'),
    ('iceglass_relay', 'oire_paid', 'Balance three circuits, one at a time. Each player has an independent valve state.'),
    ('whiteout_roost', 'owzr_clear', 'Choose the high traverse or leeward path; the egg ritual takes two players. Solo visitors can still return.'),
)
TARGET = {'owzc_class':'1..','owzc_level':'3..'}


def msg(message, color='aqua'):
    return 'tellraw @s '+json.dumps({'text':message,'color':color},ensure_ascii=False,separators=(',',':'))


def pack(geometry):
    sites=geometry['sites']
    if any(key not in sites for key,_,_ in CHECKS):
        raise ValueError('Trail Journal requires the full, exact Articuno milestone map')
    if geometry.get('whiteout_stage')!='authored_volume' or geometry['realms']['articuno']['status']!='built':
        raise ValueError('Trail Journal cannot present a dormant route as a playable candidate')
    records={'pack.mcmeta':json.dumps({'pack':{'pack_format':48,'description':'World Zero | private Trail Journal'}})}
    def fn(n,lines):
        records[f'data/{NAMESPACE}/function/{n}.mcfunction']='\n'.join(lines)+'\n'
    def hook(n,lines):
        fn(n,lines)
        records[f'data/minecraft/tags/function/{n}.json']=json.dumps({'values':[NAMESPACE+':'+n]})
    hook('load',['scoreboard objectives add owz_journal trigger'])
    hook('tick',[
        'execute unless score #build owz_state matches 2 run return 0',
        'scoreboard players enable @a[gamemode=adventure,scores={owz_realm=1}] owz_journal',
        f'execute as @a[gamemode=adventure,scores={{owz_realm=1,owz_journal=1..}}] at @s if dimension minecraft:overworld run function {NAMESPACE}:read',
    ])
    steps=['scoreboard players set @s owz_journal 0']
    for p,(site_id,objective,tip) in enumerate(CHECKS,1):
        site=sites[site_id]
        x,y,z=site['x'],site['feet_y'],site['z']
        if not(0<=x<geometry['width'] and 0<=z<geometry['depth'] and -63<=y<=317):
            raise ValueError('Journal landmark outside the authored world')
        steps.append(f"execute unless score @s {objective} matches {TARGET.get(objective,'1..')} run return run function {NAMESPACE}:step/{p}")
        fn(f'step/{p}', [
            msg(f"Trail Journal • {site['name']} ({x}, {y}, {z})"),
            msg(tip,'gray'),
        ])
    steps.append(msg('Trail Journal • Articuno trial complete. No public faction reward is granted.','green'))
    fn('read',steps)
    return records
