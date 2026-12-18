"""Exact intermediary linkage and dangerous-write allowlist; no game JVM."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json,subprocess
from tempfile import TemporaryDirectory

SERVER='a67d4f4f121e3be617c61c60d728e6ea8a6f9a9771a8072076272b354ba75e96'
HERE=Path(__file__).resolve().parent

def check(server,libraries,jdk,pack):
    if sha256(server.read_bytes()).hexdigest()!=SERVER:raise ValueError('Pin the exact 1.21.1 intermediary server')
    digest=sha256(pack.read_bytes()).hexdigest()
    src=HERE/'BackwaterNativeAuthority.java'
    if f'LEASE_PACK="{digest}"' not in src.read_text():raise ValueError('Lease artifact does not bind this adapter')
    with TemporaryDirectory(prefix='origins-backwater-abi-') as d:
        cp=':'.join(map(str,[server,*sorted(libraries.rglob('*.jar'))]))
        subprocess.run([str(jdk/'javac'),'-proc:none','--release','21','-Werror','-Xlint:all,-classfile',
                       '-cp',cp,'-d',d,str(src)],check=True,timeout=35)
        api=subprocess.check_output([str(jdk/'javap'),'-c','-p','-classpath',d,'origins.backwater.BackwaterNativeAuthority'],text=True,timeout=15)
        for k in ('method_18854','method_3828','method_3860','method_14602','method_10758','method_10756',
            'method_49107','field_42633','comp_1285','method_8510','method_55410','method_44252','currentPrivateSeat',
            'function origins_canonical_stormfern:private/poll'):
            if k not in api:raise ValueError('Missing native guard: '+k)
        for k in ('method_8649','method_8501','teleport','forceload','createEntity','giveItem','startBattle'):
            if k in api:raise ValueError('Out of scope native effect: '+k)
    return dict(pinnedServer=SERVER,leasePack=digest,nativeTypesCompiled=True,policyOnly=True,
                registrationAdded=False,gameStarted=False,authenticatedClientProven=False,harvestProven=False)

if __name__=='__main__':
    a=ArgumentParser(description=__doc__)
    for n in ('server','libraries','jdk','pack'):a.add_argument('--'+n,type=Path,required=True)
    print(json.dumps(check(**vars(a.parse_args())),indent=2))
