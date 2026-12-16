"""Inspect the exported Stillwing Minecraft datapack. Does not run Minecraft."""
import argparse
import json
import re
from zipfile import ZipFile

def check(pack):
    with ZipFile(pack) as z:
        names=z.namelist()
        funcs={n:z.read(n).decode('utf8') for n in names if n.endswith('.mcfunction')}
        defs='\n'.join(funcs.values())
        assert json.loads(z.read('pack.mcmeta'))['pack']['pack_format']==48
        for hook in ('load','tick'):
            j=json.loads(z.read(f'data/minecraft/tags/function/{hook}.json'))
            assert any(s.startswith('origins_zero:') for s in j['values']),f'Missing World Zero {hook}'
    def has(p): return bool(re.search(p,defs,re.M))
    for p,reason in (
        (r'objectives add owz_realm dummy','Missing durable realm profile'),
        (r'objectives add owz_realm_death deathCount','Missing death detector'),
        (r'objectives add owz_realm_pick trigger','Missing survival-client realm picker'),
        (r'owz_realm_pick matches 10\b','Missing real Articuno picker code'),
        (r'owz_realm_death(?: matches |=)1\.\.','Missing positive death dispatch'),
        (r'(?:spawnpoint|respawn) [^\n]*\b158(?:\.5)? 112(?:\.0)? 116(?:\.5)?\b','Missing physical sanctuary respawn point'),
        (r'(?:tp|teleport) [^\n]*\b158(?:\.5)? 112(?:\.0)? 116(?:\.5)?\b','Missing explicit safe arrival'),
        (r'\bStillwing Sanctuary\b','Missing named in-game destination'),
    ):assert has(p),reason
    def fn(key):return funcs[f'data/origins_zero/function/realm/{key}.mcfunction']
    for realm in ('zapdos','moltres'):
        rejected=fn(realm+'/pick')
        assert not re.search(r'\b(?:function|teleport|tp|spawnpoint|gamemode)\b|set @s owz_realm \d', rejected)
    init=fn('init');assert init.index('unless score @s owz_realm matches 0')<init.index('realm/neutral')
    travel=fn('articuno/travel');safe=fn('articuno/safe')
    assert travel.index('realm/articuno/safe')<travel.index('run spawnpoint')<travel.index('run teleport')
    assert safe.count('unless block')>=27 and 'unless loaded' in safe
    for callback in ('pick','respawn'):
        body=fn('articuno/'+callback)
        assert body.index('realm/articuno/travel')<body.index('owz_realm_move matches 1')<body.index('set @s owz_realm_death 0')
    print('PASS pack structure: load/tick, realm picker, durable score, positive death detection, named Articuno destination and exact arrival/respawn coordinates.')
    print('Not demonstrated by this audit: runtime no-teleport for unavailable realms and runtime profile isolation, effective collision, real first join/rejoin/death, or item/health retention. Inspect branch returns and perform the native-client matrix.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('pack');check(p.parse_args().pack)
