"""One exact private harvesting overlay: conserved tools and earned practice together."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json

import gathering_practice_candidate as practice
import gathering_wear_candidate as wear


def compose(source):
    if sha256(source).hexdigest()!=practice.SOURCE:
        raise ValueError('only the exact reviewed 865e gathering rehearsal may be composed')
    entries=practice.fenced(source)
    output={}
    for lane in practice.LANES:
        original=entries[practice.WORLD+lane.filename]
        # One authoritative pack per profession. The atomic Blackglass path
        # already charges only after placement; don't apply a second debit.
        intermediate=wear.replace(original,lane) if lane.realm<=2 else original
        result=practice.replace(intermediate,lane)
        names=practice.fenced(result)
        root=f'data/origins_canonical_{lane.provider}/function/'
        ends=[body.decode().splitlines() for name,body in names.items()
              if name.startswith(root+lane.final+'/')]
        cost=wear.LEDGER.get(lane.realm,'owrh_uses3')
        debit=f'scoreboard players remove @s {cost} 3'
        guard=f'execute unless score @s {lane.receipt} matches 1 run return run '
        if len(ends)!=3 or any(lines.count(debit)!=1 or lines.count(lane.guard)!=1 or
               sum(s.startswith(guard) for s in lines)!=1 or
               not next(i for i,s in enumerate(lines) if s.startswith(guard)) <
                   lines.index(debit) < lines.index(lane.guard) for lines in ends):
            raise ValueError('practice must follow the exact successful paid harvest')
        output[lane.filename]=result
    return output


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('rehearsal',type=Path)
    p.add_argument('out',type=Path)
    args=p.parse_args()
    packs=compose(args.rehearsal.read_bytes())
    args.out.mkdir()
    for name,raw in packs.items():
        (args.out/name).write_bytes(raw)
    print(json.dumps({name:sha256(raw).hexdigest() for name,raw in packs.items()},sort_keys=True))
