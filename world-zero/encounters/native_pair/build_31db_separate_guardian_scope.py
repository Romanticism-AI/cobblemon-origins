"""Explicit separate 31db geometry candidate; no operator packset/deployment approval."""
from argparse import ArgumentParser
import json
from pathlib import Path
from check_31db_existing_scenario_witnesses import compare,BASE,LATER,sha,need
OLD='c070697f70e0793bd11e4913ca43dcd6d65ec42a35f7ca583324a7af5c7e91be'
AUDIT='6843965103732e6bb01e979489cb5345a9fbd9d3bb176f8fc7a08577d81c2ee6'
INVENTORY='77177fdfaa328f435cf3805b90e2fa963db4b556864ccdd44cb6750a746b41e2'
VERSION='V3-PHYSICAL-COMMERCIAL'
def build(base,later,scope='eight'):
    proof=compare(base,later);raw=json.dumps(proof,sort_keys=True,separators=(',',':')).encode()+b'\n'
    need(sha(raw)==AUDIT and proof['laterRegionInventory']==INVENTORY,'wrong independent exact raw comparison')
    need(sum(r['total'] for r in proof['sites'])==1439 and all(r['regionBytesIdentical'] and r['total']==r['unchanged'] for r in proof['sites']),'later arena differs')
    if scope in ('reedglass-optional','reedglass-solo'):
        name=('reedglass-optional-pair-02c.json' if scope=='reedglass-optional' else 'reedglass-canonical-solo-02c.json')
        prior=('0e0cf510df76b1b21aaa8345e6b28f29e8e19e18c5493a15440c63149e1ad907' if scope=='reedglass-optional'
               else '9f0776ea64c6d14f9237a7126ff4c5a960b17e99d61cd0837b9c279d758542c8')
        old=Path(__file__).with_name(name).read_bytes();need(sha(old)==prior,'wrong immutable old Reedglass source')
        d=json.loads(old);need(d['mapSha256']==BASE,'wrong old separate Reedglass scope')
        d.update(mapSha256=LATER,priorGeometryManifestSha256=prior,separateWitnessComparisonSha256=AUDIT,
                 regionInventorySha256=INVENTORY,operatorPacksetAuthority=False,explicitSeparatePacksetApprovalRequired=True)
        return d
    old=Path(__file__).with_name('guardian_multi_arenas-full-v3-physical-starters.json').read_bytes()
    need(sha(old)==OLD,'wrong immutable prior full arena manifest')
    d=json.loads(old);need(d['mapGeometrySha256']==BASE and sum(len(x['witnesses']) for x in d['rows'])==1038,'wrong previous full scope')
    d.update(mapVersion=VERSION,mapGeometrySha256=LATER,priorFullMapManifestSha256=OLD,
             separateWitnessComparisonSha256=AUDIT,regionInventorySha256=INVENTORY,
             operatorPacksetAuthority=False,explicitSeparatePacksetApprovalRequired=True)
    return d
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','later','out'):p.add_argument('--'+k,required=True,type=Path)
    p.add_argument('--scope',choices=('eight','reedglass-optional','reedglass-solo'),default='eight')
    a=p.parse_args();raw=json.dumps(build(a.base,a.later,a.scope),sort_keys=True,separators=(',',':')).encode()+b'\n'
    with a.out.open('xb') as f:f.write(raw)
    print(sha(raw))
