"""Private first-arrival text only; preserve exact move, respawn and all gates."""

from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from canonical_arrival import NS, REALMS, write

BASE='872386680739b16559e9d842c11d1b74400a7dce45331df92d269098bb06c97b'
GUARDED_BASE='4510bf2a5d101543931c0b05f16ae4d53d44eac7c14db9771cf0401657de8c09'
TEXT={
    'articuno': 'For Moraine Intake, turn around and take the west gate. The east road leads to Threshold Archive.',
    'zapdos': 'The weather altar is ahead. Turn around and follow the south path to Levee Desk.',
    'moltres': 'Firecrest marks the altar ahead. Turn around for Ashford Road to the north.',
}


def source_file(realm):
    return f'data/{NS}/function/choose/{realm}.mcfunction'


def amended_choice(original,realm):
    if realm not in TEXT:
        raise ValueError('unreviewed first-arrival heading')
    code,label,*_=REALMS[realm]
    expected=(
        f'execute unless function {NS}:move/{realm} run return 0\n'
        f'scoreboard players set @s owz_realm {code}\n'
        'scoreboard players set @s owca_death 0\n'
        f'tellraw @s {json.dumps({"text":"Home bound: "+label,"color":"green"},separators=(",",":"))}\n'
        'return 1\n')
    if not original.endswith(expected):
        raise ValueError('exact committed arrival and terminal first-choice command expected')
    hint='tellraw @s '+json.dumps({'text':TEXT[realm],'color':'yellow'},separators=(',',':'))+'\n'
    return original[:-len('return 1\n')]+hint+'return 1\n'


def build(before,out):
    raw=before.read_bytes()
    base=sha256(raw).hexdigest()
    if base not in (BASE, GUARDED_BASE):
        raise ValueError('exact canonical dormant arrival pack required')
    with ZipFile(BytesIO(raw)) as z:
        if len(z.namelist())!=len(set(z.namelist())) or z.testzip() is not None:
            raise ValueError('malformed exact pack')
        original={n:z.read(n).decode() for n in z.namelist()}
    output=dict(original)
    for realm in TEXT:
        n=source_file(realm)
        output[n]=amended_choice(original[n],realm)
        delta=output[n][len(original[n])-len('return 1\n'):-len('return 1\n')]
        if (not delta.startswith('tellraw @s ') or delta.count('\n')!=1 or
            output[n].replace(delta,'',1)!=original[n]):
            raise ValueError('a non-text command would change')
    changes=sorted(n for n,b in output.items() if b!=original[n])
    if set(changes)!={source_file(r) for r in TEXT}:
        raise ValueError('unexpected runtime changes')
    write(out,output)
    return {'schema':'origins/arrival-wayfinding-message-review/1','baseSha256':base,
            'packSha256':sha256(out.read_bytes()).hexdigest(),'changedChooseFunctions':changes,
            'changesEveryRespawn':False,'movesOrChangesPlayerAuthority':False,
            'changesTerrainOrRewards':False,'defaultArmed':False,
            'mounted':False,'clientTested':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('original',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    print(json.dumps(build(a.original,a.output),indent=2))
