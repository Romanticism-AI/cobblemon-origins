"""Verify only the separate OFF-by-default Whiteout survey in the native parser."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'encounters'),str(ROOT/'qa')]
from audit_fulgar_pack import parser_packs
from verify_with_minecraft import audit
from whiteout_pair import export


def main():
    p=ArgumentParser(description=__doc__)
    for name in ('job','proof','runtime','core','server-jar','out'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--java',default='java')
    a=p.parse_args()
    packs=parser_packs(a.runtime)
    a.out.mkdir(parents=True,exist_ok=False)
    candidate=a.out/'Whiteout-Paired-Crosswind-OFF.zip'
    result=export(a.job,a.proof,candidate)
    audit(a.core,a.java,a.server_jar,[*packs,candidate])
    result.update(overlay_sha256=sha256(candidate.read_bytes()).hexdigest(),
                  native_parser_passed=True,included_in_base_runtime=False,
                  player_tested_by_this_parser=False)
    (a.out/'Whiteout-Pair-Parser-Evidence.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
