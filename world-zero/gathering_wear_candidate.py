"""Private hosted-only conservation alternative: debit three uses on delivery.
Do not co-install with baseline or the independent gathering-practice variant.
"""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from gathering_practice_candidate import LANES, SOURCE, WORLD, fenced

# Both lanes already debit exactly three over three accepted hits in stock.
LEDGER = {1: 'owze_dur', 2: 'owrh_uses2'}
NOUN = {1: 'axe', 2: 'shears'}
EXPECTED_TOOL = {
    1: 'minecraft:wooden_axe[custom_model_data=423210,custom_data~{stillwing:{tool:1b}}]',
    2: 'minecraft:shears[custom_model_data=423230,custom_data~{origins_realm_harvest:{realm:2,tier:1,tool:1b}}]',
}
COST = 3


def replace(base, lane, *, fresh=False):
    src = fenced(base)
    out = src.copy()
    ns = 'origins_canonical_' + lane.provider
    prefix = f'data/{ns}/function/'
    wear = LEDGER[lane.realm]
    one = f'scoreboard players remove @s {wear} 1\n'.encode()
    wore = src[prefix + 'wear.mcfunction']
    if wore.count(one) != 1 or len(wore.splitlines()) != 3:
        raise ValueError('Expected one accepted-hit debit followed by the existing throttle')
    out[prefix + 'wear.mcfunction'] = wore.replace(one, b'')
    keys = [k for k in src if k.startswith(prefix + 'finish/') and k.endswith('.mcfunction')]
    if len(keys) != 3:
        raise ValueError('Expected three reviewed harvest sites')
    hint = json.dumps({'text':f'Your {NOUN[lane.realm]} needs three working uses to harvest. No wear spent.'})
    need_budget = f'execute unless score @s {wear} matches {COST}..12 run return run tellraw @s {hint}\n'
    for final in keys:
        node = final[len(prefix + 'finish/'):]
        mainhand = EXPECTED_TOOL[lane.realm]
        if f'if items entity @s weapon.mainhand {mainhand} run function {ns}:hit/'.encode() not in src[prefix+'node/'+node]:
            raise ValueError('Unrecognized authoritative native tool')
        hit = prefix + 'hit/' + node
        before_hit = src[hit].decode()
        stock_guard = f'execute unless score @s {wear} matches 1..12 run return run tellraw @s '
        hits = before_hit.splitlines(keepends=True)
        guards = [i for i,s in enumerate(hits) if s.startswith(stock_guard)]
        if len(guards) != 1 or not any('hits matches 2 run return run function ' in s for s in hits[guards[0]+1:]):
            raise ValueError('Expected wear eligibility before reservation and harvest continuation')
        hits[guards[0]] = need_budget
        out[hit] = ''.join(hits).encode()
        commit = src[final].decode().splitlines(keepends=True)
        denial = [i for i,s in enumerate(commit) if s.startswith(
            f'execute unless score @s {lane.receipt} matches 1 run return run tellraw @s ')]
        delivery = [i for i,s in enumerate(commit) if f'function {ns}:deliver/' in s]
        if (len(denial) != 1 or len(delivery) != 3 or max(delivery) >= denial[0] or 'owner =' not in commit[0]
            or not all(any(signal in s for s in commit[denial[0]+1:]) for signal in lane.commit)):
            raise ValueError('Expected exact delivery guards and committed shared state, no payment on failure')
        # The server main thread executes commands synchronously: ownership,
        # tool and budget are all rechecked before the first slot write.
        commit.insert(denial[0]+1, f'scoreboard players remove @s {wear} {COST}\n')
        commit[1:1] = [
            f'execute unless items entity @s weapon.mainhand {mainhand} run return 0\n',
            need_budget,
        ]
        out[final] = ''.join(commit).encode()
    meta = 'origins-deferred-gathering-wear-candidate.json'
    if meta in src:
        raise ValueError('Do not stack gathering variants')
    stamp={'private_only':True,'baseline_pack':sha256(base).hexdigest(),
           'partial_cost':0,'paid_debit':COST,'profession':lane.profession,
           'default_harvest_gate_unchanged':True,'no_regear_or_new_output':True}
    if fresh:
        stamp['scope']='fresh_private_compiler_not_historical_native_replay'
    else:
        stamp['baseline_source']=SOURCE
    out[meta] = json.dumps(stamp,sort_keys=True).encode()
    target = BytesIO()
    with ZipFile(target,'w') as z:
        for key,value in sorted(out.items()):
            z.writestr(ZipInfo(key,(2026,1,1,0,0,0)),value,ZIP_DEFLATED,compresslevel=9)
    return target.getvalue()


def use_fresh_stock(archives):
    """Replace both supported providers in a freshly generated trial, never add duplicates."""
    expected={lane.filename:lane for lane in LANES[:2]}
    present=[path for path in archives if path.name in expected]
    if len(present)!=2 or {path.name for path in present}!=set(expected):
        raise ValueError('Expected one fresh stock provider for both Frostpine and Stormfern')
    replacements={}
    for path in present:
        raw=path.read_bytes()
        src=fenced(raw)
        lane=expected[path.name]
        evidence={1:'origins-canonical-frostpine-evidence.json',
                  2:'origins-canonical-stormfern-proof.json'}[lane.realm]
        if evidence not in src or any(member.startswith(('origins-leegrass-', 'origins-deferred-', 'origins-gathering-'))
                                      for member in src):
            raise ValueError('Expected an unmodified physically bound stock provider')
        replacements[path]=replace(raw,lane,fresh=True)
    # Never touch a provider until both compilers passed their shape checks.
    for path,payload in replacements.items():
        path.write_bytes(payload)


def export(rehearsal, output):
    bits=rehearsal.read_bytes()
    if sha256(bits).hexdigest()!=SOURCE:
        raise ValueError('Require exact reviewed hosted baseline; no mixed replacement packs')
    archive=fenced(bits)
    results={lane.filename:replace(archive[WORLD+lane.filename],lane) for lane in LANES[:2]}
    output.mkdir()
    for key, data in results.items():
        (output/key).write_bytes(data)
    return {k:sha256(v).hexdigest() for k,v in results.items()}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('rehearsal',type=Path)
    p.add_argument('output_directory',type=Path)
    args=p.parse_args()
    print(json.dumps(export(args.rehearsal,args.output_directory),sort_keys=True))
