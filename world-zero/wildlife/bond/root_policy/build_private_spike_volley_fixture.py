"""Deterministic opt-in data only: exact private F021 followup damage cooldown tag; no native mount."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

TYPE='origins_private:spike_volley_followup'
DAMAGE={'message_id':'player','scaling':'never','exhaustion':0.0,'effects':'hurt','death_message_type':'default'}
FILES={
 'pack.mcmeta':{'pack':{'pack_format':48,'description':'Private Shellder Spike Volley damage type fixture (OFF)'}},
 'data/origins_private/damage_type/spike_volley_followup.json':DAMAGE,
 'data/minecraft/tags/damage_type/bypasses_cooldown.json':{'replace':False,'values':[TYPE]},
}
def build():
    out=BytesIO()
    with ZipFile(out,'w') as z:
        for name,value in sorted(FILES.items()):
            info=ZipInfo(name,(2026,1,1,0,0,0));info.external_attr=0o100644<<16;info.compress_type=ZIP_DEFLATED
            z.writestr(info,(json.dumps(value,sort_keys=True,separators=(',',':'))+'\n').encode())
    return out.getvalue()
def verify(raw):
    with ZipFile(BytesIO(raw)) as z:
        if len(z.namelist())!=len(FILES) or set(z.namelist())!=set(FILES):raise ValueError('unexpected fixture member')
        for name,value in FILES.items():
            if json.loads(z.read(name))!=value:raise ValueError('changed private fixture '+name)
    return sha256(raw).hexdigest()
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('out',type=Path);a=p.parse_args();raw=build();print(verify(raw))
    with a.out.open('xb') as f:f.write(raw)
