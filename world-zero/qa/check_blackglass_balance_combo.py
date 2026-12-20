"""Check exact optional room authority composition without adding duplicate providers."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

ROOM='ORIGINS-Canonical-Room-Authority-OFF.zip'
PUZZLE='ORIGINS-Blackglass-Counterweight-OFF.zip'

def validate(stock,option):
    reports=[]
    for root in (stock,option):
        r=json.loads((root/'Trial-Verification.json').read_text())
        if not r['all_default_gates_unarmed'] or r['live_server'] or r['live_client']:
            raise ValueError('not an inactive compiler output')
        if len(r['packs'])!=len(set(r['packs'])):raise ValueError('duplicate provider')
        with ZipFile(root/'ORIGINS-Private-Canonical-Runtime.zip') as z:
            if {x for x in z.namelist() if x.startswith('datapacks/')}!={'datapacks/'+n for n in r['packs']}:
                raise ValueError('bundle differs from reported providers')
            for n in r['packs']:
                if sha256(z.read('datapacks/'+n)).hexdigest()!=r['pack_sha256'][n]:
                    raise ValueError('pack bytes differ from report')
        reports.append(r)
    a,b=reports
    if len(a['packs'])!=18 or set(b['packs'])!=set(a['packs'])|{PUZZLE} or len(b['packs'])!=19:
        raise ValueError('expected one separate puzzle provider')
    differences={n for n in a['packs'] if a['pack_sha256'][n]!=b['pack_sha256'][n]}
    if differences!={ROOM} or a.get('blackglass_balance') is not None or b.get('blackglass_balance')!={'provider':'Blackglass-Counterweight','canonicalControl':'combine','perSeat':True,'live_tested':False}:
        raise ValueError('unexpected room scope or pack variation')
    if a['region_sha256']!=b['region_sha256']:raise ValueError('geometry changed')
    return {'stockProviders':18,'optionalProviders':19,'changed':sorted(differences),'added':PUZZLE,'liveVerified':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('stock',type=Path);p.add_argument('option',type=Path)
    a=p.parse_args();print(json.dumps(validate(a.stock,a.option),indent=2))
