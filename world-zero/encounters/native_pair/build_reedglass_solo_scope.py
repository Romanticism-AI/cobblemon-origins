"""Independently scoped canonical solo geometry candidate; no optional-pair conversion."""
from argparse import ArgumentParser
import json
from pathlib import Path
from verify_reedglass_optional_pair import proof,body,GUARD,FIRST,COMBINE,RETURN,MAP,sha
def build(archive,catalog,jar):
    p=proof(archive,catalog,jar)
    samples={tuple(x[:3]):x[3] for x in p['witnesses']}
    feet=body(GUARD)|{FIRST,COMBINE,RETURN}
    for key in ('firstCombine','firstReturn','soloCombineToGuardian','soloGuardianToReturn'):
        feet.update(p['routes'][key])
    cells={(x,y+h,z) for x,y,z in feet for h in (-1,0,1,2)}
    cells.update(p['rays'][0]);need=set(samples)>=cells
    if not need:raise ValueError('missing solo-only exact native witness')
    return dict(schema='origins/reedglass-canonical-solo-native-draft/1',mapSha256=MAP,regionSha256=p['regionSha256'],
                canonicalPartyMinimum=1,canonicalEgg=False,guardian=GUARD,player=FIRST,combine=COMBINE,returnAnchor=RETURN,
                routes={k:p['routes'][k] for k in ('firstCombine','firstReturn','soloCombineToGuardian','soloGuardianToReturn')},
                ray=p['rays'][0],witnesses=[[*q,samples[q]] for q in sorted(cells)],guardianSpecimen=p['guardianSpecimen'],
                approval=False,activation=False,actualNativeBattle=False)
if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for k in ('archive','catalog','jar','out'):parser.add_argument('--'+k,required=True,type=Path)
    a=parser.parse_args();raw=json.dumps(build(a.archive,a.catalog,a.jar),sort_keys=True,separators=(',',':')).encode()+b'\n'
    with a.out.open('xb') as f:f.write(raw)
    print(sha(raw))
