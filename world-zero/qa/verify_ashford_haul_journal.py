"""Official Java parser only: a plain preset fixture plus the dormant route journal."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from export_minecraft import make_preset
from encounters.ashford_haul_journal import NS, STATIONS
from verify_with_minecraft import audit


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('pack',type=Path)
    p.add_argument('--java',default='java')
    p.add_argument('--server-jar',required=True,type=Path)
    a=p.parse_args()
    with TemporaryDirectory(prefix='origins-ashford-haul-parser-') as tmp:
        stub=Path(tmp)/'offline-preset.zip'
        # The stock audit decodes advancement codecs but not standalone
        # predicates. Embed exact route predicates as player conditions in
        # unreachable test-only criteria to exercise their native codec.
        with ZipFile(a.pack) as candidate:
            criteria={n:{'trigger':'minecraft:tick','conditions':{'player':[
                json.loads(candidate.read(f'data/{NS}/predicate/{n}.json'))]}}
                      for n in STATIONS}
        with ZipFile(stub,'x') as z:
            z.writestr('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':'Offline parser fixture only'}}))
            z.writestr('data/origins_zero/worldgen/world_preset/void.json',json.dumps(make_preset()))
            z.writestr('data/origins_qa/advancement/haul_predicates.json',json.dumps({'criteria':criteria}))
        audit(stub,a.java,a.server_jar,(a.pack,))
