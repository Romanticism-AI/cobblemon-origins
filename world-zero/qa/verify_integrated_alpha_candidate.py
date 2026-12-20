"""Verify exact integrated addon set; only substitute a known mod entity in syntax fixture."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from io import BytesIO
import json,os
from verify_with_minecraft import audit
from check_pack_set import inspect

CANDIDATE='0724b29129138c3c18de7b5cbb8b8fd9a23e5ec91ca7f76fad0c8fcac44a9f69'
FIELD='ORIGINS-Field-Signs-OFF.zip'
PRESENCE={f'data/origins_field_signs/function/{r}/presence.mcfunction' for r in ('articuno','zapdos','moltres')}

def digest(raw):return sha256(raw).hexdigest()
def need(ok,why):
    if not ok:raise ValueError(why)

def substitute(raw):
    """Never install this fixture. Exact 3 selector references only, no other edits."""
    out=BytesIO();seen=set()
    with ZipFile(BytesIO(raw)) as src,ZipFile(out,'w') as z:
        for name in sorted(src.namelist()):
            data=src.read(name)
            if name in PRESENCE:
                need(data.count(b'cobblemon:pokemon')==1,'Unknown Field Signs scope')
                data=data.replace(b'cobblemon:pokemon',b'minecraft:husk')
                seen.add(name)
            z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),data,ZIP_DEFLATED,compresslevel=9)
    need(seen==PRESENCE,'Incomplete syntax substitution')
    return out.getvalue()

def verify(candidate,core,server,java='java'):
    need(digest(candidate.read_bytes())==CANDIDATE,'Exact integrated review archive required')
    with TemporaryDirectory(prefix='origins-integrated-syntax-') as d:
        root=Path(d);packs=[]
        with ZipFile(candidate) as z:
            report=json.loads(z.read('Compatibility-Proof.json'))
            need(len(report['exactPacks'])==19,'Wrong compatibility manifest')
            for n,h in sorted(report['exactPacks'].items()):
                need('/' not in n and n.endswith('.zip'),'Untrusted pack path')
                raw=z.read('REVIEW_ONLY/'+n);need(digest(raw)==h,'Pack drift')
                path=root/n;path.write_bytes(raw);packs.append(path)
        original=inspect([core,*packs])
        print('Original full reference audit:',original,flush=True)
        path=root/'ORIGINS-Field-Signs-PARSER-ONLY.zip'
        path.write_bytes(substitute((root/FIELD).read_bytes()))
        syntax=[path if p.name==FIELD else p for p in packs]
        # The scope is deliberately only stock syntax. The genuine mod entity
        # type still requires an actual Fabric/Cobblemon registry at runtime.
        os.environ.setdefault('_JAVA_OPTIONS','-Xmx512m -XX:+UseSerialGC -XX:ActiveProcessorCount=2')
        audit(core,java,server,syntax)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('candidate','core','server'):p.add_argument(n,type=Path)
    p.add_argument('--java',default='java');a=p.parse_args()
    verify(a.candidate,a.core,a.server,a.java)
