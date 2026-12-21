"""Reproduce, compose, and audit the exact Iceglass V4 map. No server boot."""
from argparse import ArgumentParser
from hashlib import file_digest
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from compose_iceglass_exterior_review import compose,BASE,EXPECTED
from iceglass_relay_exterior_v4 import build,PARENT,MASK,EXPECTED as LOCAL,CODEC
from verify_iceglass_exterior_routes import run
from verify_broad_emberwell_routes import REFERENCE
from verify_anvil_with_minecraft import audit,SERVER_SHA256

def preflight(inputs):
    pins={'needlewind':PARENT,'ownership_mask':MASK,'base':BASE,
          'signed_routes':REFERENCE,'server_jar':SERVER_SHA256}
    if set(inputs)!=set(pins):raise ValueError('Exact input inventory required')
    failures=[]
    for key,pin in pins.items():
        path=inputs[key]
        if not path.is_file():
            failures.append(f'{key}: missing {path}; required SHA-256 {pin}')
            continue
        with path.open('rb') as stream:
            actual=file_digest(stream,'sha256').hexdigest()
        if actual!=pin:failures.append(f'{key}: hash {actual}; required {pin}')
    if failures:raise ValueError('Iceglass replay inputs unavailable or inexact:\n'+'\n'.join(failures))
    return pins

def replay(needlewind,ownership_mask,base,signed_routes,server_jar,out,java='java'):
    pins=preflight(dict(needlewind=needlewind,ownership_mask=ownership_mask,base=base,
                        signed_routes=signed_routes,server_jar=server_jar))
    if out.exists():raise FileExistsError(f'Will not overwrite existing review: {out}')
    out.parent.mkdir(parents=True,exist_ok=True)
    # Quarantine incomplete output. No reusable review folder is exposed until
    # all exact bytes, native codec and signed route audits finish successfully.
    with TemporaryDirectory(prefix='.iceglass-replay-',dir=out.parent) as temp:
        stage=Path(temp)/'verified';stage.mkdir()
        local=stage/'ORIGINS-Iceglass-Relay-Exterior-V4-DO-NOT-INSTALL.zip'
        codec=stage/'Iceglass-Relay-Exterior-V4-CODEC-ONLY.zip'
        combined=stage/'ORIGINS-Broad-Emberwell-Iceglass-DO-NOT-INSTALL.zip'
        authored=build(needlewind,ownership_mask,local,codec)
        composed=compose(base,local,combined)
        if (authored['archive'],authored['codec'],composed['archive'])!=(LOCAL,CODEC,EXPECTED):
            raise ValueError('Reconstructed archive SHA-256 differs')
        audit(codec,java,server_jar)
        route_proof=run(base,combined,signed_routes)
        if route_proof['globalRoutes']['preservedSignedDistances']!=42:
            raise ValueError('Unexpected campaign route evidence count')
        report={'schema':'origins.iceglass-exterior-v4-replay.v1','inputs':pins,'authored':authored,
                'composition':composed,'routeProof':route_proof,
                'nativeChangedRegionCodecVerified':True,'runtimeVerified':False,'visualApproval':False}
        (stage/'Iceglass-Exterior-V4-Replay-Proof.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
        if out.exists():raise FileExistsError(f'Will not overwrite existing review: {out}')
        stage.rename(out)
        return report

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('needlewind','ownership_mask','base','signed_routes','server_jar','out'):p.add_argument(n,type=Path)
    p.add_argument('--java',default='java')
    a=p.parse_args();print(json.dumps(replay(**vars(a)),sort_keys=True,indent=2))
