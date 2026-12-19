"""Emit the exact synthetic ordinary-player legacy forge fixture; never start Java."""
import json
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from forge_economy import N, build

def write(target):
    files={'pack.mcmeta':json.dumps({'pack':{'pack_format':48,'description':'QA-only mixed Frostiron'}}),
           'data/fixture/function/init.mcfunction':'scoreboard objectives add owz_realm dummy\nscoreboard objectives add owz_state dummy\n'}
    for kind,values in {'load':[N+':load','fixture:init'],'tick':[N+':tick']}.items():
        files[f'data/minecraft/tags/function/{kind}.json']=json.dumps({'values':values})
    files.update({f'data/{N}/function/{key}.mcfunction':text for key,text in build([('Articuno',(0,104,0),[])]).items()})
    with ZipFile(target,'x',ZIP_DEFLATED) as z:
        for name,data in sorted(files.items()):
            z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),data,ZIP_DEFLATED,compresslevel=9)

if __name__=='__main__':
    if len(sys.argv)!=2: raise SystemExit('Usage: build_legacy_frostiron_fixture.py NEW_ZIP')
    write(Path(sys.argv[1]))
