"""Read stopped, disposable Vanilla entity Anvil. No files modified."""
import argparse
import json
import re
import struct
import sys
from pathlib import Path
from uuid import UUID

MARKER = UUID('46ae9a74-7cf0-4121-8035-e0ed70734b06').bytes
OWNER = UUID('91bc21d5-bcdf-4af1-8adc-729b92b1b35a').bytes
MARK_TAG = 'qa.cinderline.negative.46ae'
OWNER_TAG = 'origins.cinderline.apron.v1.91bc'
POS = (-1786.002, 91.27, 1254.5)
EMPTY_SPAWN = Path('entities/r.-1.-1.mca')
RX, RZ = -4, 2
CX, CZ = -112, 78

def check(condition, message):
    if not condition:
        raise ValueError(message)

def audit(world, nbt, records, payload):
    marker = 0
    inspected = 0
    empty = 0
    check(world.is_dir() and not world.is_symlink(), 'not a plain disposed world directory')
    for p in sorted(world.rglob('*')):
        check(not p.is_symlink(), 'symlink in stopped disposable world')
        if p.parent.name != 'entities' or not p.is_file():
            continue
        matches = re.fullmatch(r'r\.(-?\d+)\.(-?\d+)\.mca', p.name)
        check(matches is not None, 'unexpected or external entity region spill; stop')
        rx, rz = (int(x) for x in matches.groups())
        size = p.stat().st_size
        if p.relative_to(world) == EMPTY_SPAWN and size == 0:
            empty += 1
            continue
        check(8192 <= size <= (1024*255+2)*4096, 'bad native entity region length')
        for slot, pkt in records(p.read_bytes()).items():
            chunk = nbt(payload(pkt)).root()
            inspected += 1
            stored = struct.unpack('>ii', chunk['Position'])
            check(chunk['DataVersion'] == 3955 and stored == (32*rx+slot%32,32*rz+slot//32),'wrong entity chunk version or index')
            for entity in chunk['Entities']:
                tags = entity.get('Tags', [])
                eid = entity.get('UUID')
                check(eid != OWNER and OWNER_TAG not in tags, 'label persisted after supposed cleanup')
                if eid == MARKER or MARK_TAG in tags:
                    check(eid == MARKER and MARK_TAG in tags and entity['id']=='minecraft:marker'
                          and tuple(entity['Pos'])==POS and (rx,rz,*stored)==(RX,RZ,CX,CZ)
                          and p.parent.parent==world, 'unrelated marker changed or relocated')
                    marker += 1
    check(marker == 1, 'missing or duplicate unrelated marker in saved entity records')
    return {'savedEntityChunksRead':inspected,'knownEmptySpawnRegions':empty,'ownedLabelRecordsAfterSave':0,
            'unrelatedExactMarkerRecordsAfterSave':1,'disposableStoppedSaveEntityEvidenceOnly':True}

def api():
    zero = Path(__file__).resolve().parents[2]
    sys.path[:0] = [str(zero / p) for p in ('continental','platform','qa')]
    from offline_anvil import NBT
    from galespine_lee_spall import records, payload
    return NBT, records, payload

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('world',type=Path)
    p.add_argument('--disposable-server-confirmed-stopped',required=True,action='store_true')
    a=p.parse_args()
    print(json.dumps(audit(a.world,*api()),sort_keys=True))
