"""Exact actual typed private lifecycle; full native source closure after ingress composition."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
WORLD=HERE.parents[2]
sys.path.insert(0,str(WORLD/'fishing/native/settlement'))
from compile_rebuilt_reference import verify as compile_native

CURRENT='cbe3e092444c7a75544a20d1519de581206b88ec5c4f48fae67b274b7398ef44'
def verify(base,archive,java='java',expanded=None,successor=None,regional=None,late=None,workshop=None):
    if sha256(archive.read_bytes()).hexdigest()!=CURRENT:raise ValueError('exact current reviewed rehearsal required')
    pins={n:base/(n+'.jar') for n in ('mojang','loader','intermediary','fabric','cobblemon')}
    archives={'current':archive,'expanded':expanded,'successor':successor,'regional':regional,'late':late,'workshop':workshop}
    return compile_native(**pins,loader_libs=base/'loader-libs',java=java,include_root_bond=True,lifecycle_archives=archives)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('inputs',type=Path);p.add_argument('archive',type=Path);p.add_argument('--java',default='java')
    for k in ('expanded','successor','regional','late','workshop'):p.add_argument('--'+k+'-archive',type=Path)
    a=p.parse_args();print(json.dumps(verify(a.inputs.resolve(),a.archive.resolve(),a.java,a.expanded_archive,a.successor_archive,a.regional_archive,a.late_archive,a.workshop_archive),indent=2))
