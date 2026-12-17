"""Compile and parse Fulgar beside the verified canonical runtime, not install it."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT), str(ROOT/'qa')]
from fulgar_grounding import export
from private_rehearsal_policy import PACKS
from verify_with_minecraft import audit

SUB='Field-Signs-PARSER-DO-NOT-INSTALL.zip'
ORIGINAL='ORIGINS-Field-Signs-OFF.zip'
SUB_SHA='633b1560232b418ca8021df49bda2098138677dff35e041ca571fd7cb074506d'
CANDIDATE='ORIGINS-Fulgar-Grounding-OFF.zip'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def parser_packs(runtime):
    root=runtime.resolve(strict=True)
    receipt=json.loads((root/'Trial-Verification.json').read_text())
    if (receipt.get('schema')!='origins/private-runtime-trial/1'
            or receipt.get('verified_native_parser') is not True
            or receipt.get('all_default_gates_unarmed') is not True
            or receipt.get('live_server') is not False
            or receipt.get('packs')!=list(PACKS)
            or receipt.get('parser_syntax_only_substitutions')!=[ORIGINAL]):
        raise ValueError('Use a fresh exact canonical runtime, with its known parser-only Field Signs substitute')
    hashes=receipt.get('pack_sha256',{})
    if not isinstance(hashes,dict) or set(hashes)!=set(PACKS):
        raise ValueError('Unexpected canonical pack identities')
    packs=[]
    for name in PACKS:
        path=root/('iceglass' if name=='ORIGINS-Iceglass-Observation-Private.zip' else '')/name
        if not path.resolve(strict=True).is_relative_to(root) or digest(path)!=hashes[name]:
            raise ValueError('Canonical pack bytes differ from reviewed runtime: '+name)
        if name==ORIGINAL:
            path=root/SUB
            if (not path.is_file() or not path.resolve(strict=True).is_relative_to(root)
                    or digest(path)!=SUB_SHA):
                raise ValueError('Missing or altered reviewed parser-only Field Signs substitute')
        packs.append(path)
    return packs


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for option in ('mask','job','proof','runtime','core','server-jar','out'):
        p.add_argument('--'+option,type=Path,required=True)
    p.add_argument('--java',default='java')
    args=p.parse_args()
    packs=parser_packs(args.runtime)
    out=args.out
    out.mkdir(parents=True,exist_ok=False)
    candidate=out/CANDIDATE
    results=export(args.mask,args.job,args.proof,candidate)
    audit(args.core,args.java,args.server_jar,[*packs,candidate])
    result={**results,'overlay_sha256':digest(candidate),'native_parser_passed':True,
            'booted_server':False,'real_client_interacted':False,'included_in_base_runtime':False,
            'base_runtime_receipt_sha256':digest(args.runtime/'Trial-Verification.json')}
    (out/'Fulgar-Offline-Native-Parser.json').write_text(json.dumps(result,indent=2)+'\n')
