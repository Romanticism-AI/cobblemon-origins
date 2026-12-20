"""Original spend requests remain identical; preview names never mint points."""
from argparse import ArgumentParser
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
import json,re
from named_talent_review import build, sha, MENU, TRIALS, inspection
def main(path):
 raw=path.read_bytes();new=build(raw)
 assert new==build(raw)
 assert sha(new)=='df9e422c5ecd9ed0f5299d80e68bd53645f6d3d42a71e17d6c6cb7f9fc85f52f'
 with ZipFile(BytesIO(raw)) as a,ZipFile(BytesIO(new)) as b:
  assert all(a.read(n)==b.read(n) for n in a.namelist() if n!=MENU)
  prior=a.read(MENU).decode().splitlines();current=b.read(MENU).decode().splitlines()
  assert current[:2]+current[2+len(inspection()):]==prior
  preview=current[2:2+len(inspection())]
  assert all('clickEvent' not in x and 'scoreboard players' not in x and 'function ' not in x for x in preview)
  assert sum(len(x) for x in TRIALS.values())==9
  for role,rows in TRIALS.items():
   for n,(an,ad,bn,bd) in rows.items():
    assert any(f'score @s owzp_class matches {role}' in p and f'Lv{n} preview' in p and an in p and bn in p for p in preview)
  assert json.loads(b.read('origins-named-talent-inspection.json'))['newEffects'] is False
 print('9 role/level previews; exact unchanged original spend choices, request/eligibility functions, and deterministic output PASS')
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('base',type=Path);main(p.parse_args().base)
