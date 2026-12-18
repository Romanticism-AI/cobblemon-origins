"""Sealed exact six-field Fabric boot; authorized fixture only, no players."""
import argparse
import json
from pathlib import Path
from stage_private_six_fields_fabric import GEO,MARKER
from run_private_five_fields_fabric import Scope, launch

PIN='9aa58359b8890a1254cc7b4ee254f06dee02be0eaf564f25651974c8337c0e3e'
SIX_SCOPE=Scope(MARKER,PIN,GEO,1,'origins/private-six-fields-fabric-sealed/1','Five-Field-Fabric-Preflight.json')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('stage','cache','java','report','log-dir'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--accept-eula-for-this-fixture',action='store_true',required=True)
    a=vars(p.parse_args());a.pop('accept_eula_for_this_fixture')
    print(json.dumps(launch(**a,scope=SIX_SCOPE),indent=2,sort_keys=True))
