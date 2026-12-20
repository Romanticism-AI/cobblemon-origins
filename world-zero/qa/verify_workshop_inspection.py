"""Run the pinned offline Minecraft parser on the optional three-realm workshop."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import canonical_workshops as workshop
from export_minecraft import make_preset
from test_canonical_workshop_inspection import fixture_courts
from verify_with_minecraft import audit


def verify(java,server_jar):
    with TemporaryDirectory(prefix='origins-workshop-inspection-') as temp:
        root=Path(temp)
        core=root/'ParserFixture.zip'
        with ZipFile(core,'x') as z:
            z.writestr('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'Offline parser fixture only'}}))
            z.writestr('data/origins_zero/worldgen/world_preset/void.json',json.dumps(make_preset()))
        out=root/'ORIGINS-Canonical-Workshops-Inspection-OFF.zip'
        courts=fixture_courts()
        data=json.loads(workshop.recipes.BASE.read_text())
        workshop.write(out,courts,workshop.build(data,courts,craft_inspection=True))
        print('Synthetic-court workshop archive SHA256:',sha256(out.read_bytes()).hexdigest(),flush=True)
        audit(core,java,server_jar,(out,))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--java',default='java')
    p.add_argument('--server-jar',type=Path)
    a=p.parse_args()
    verify(a.java,a.server_jar)
