"""Project the one exact private Coldroot PASS without publishing actor or location data."""
import argparse
import hashlib
import json
from pathlib import Path

RECEIPT='c18eb3d7b0cdcb199af485c64536bb708f32f4c4daf78b2f2b330c542d41fbf8'
CONSOLE='d32afd97046e19ea639d3ddac214890cd0e5a98a2d43bbcf30987b8adc317944'
TERRAIN='2133b3bc46ba7038c3a30267c30eb8d48e1ee3af8ca611bd6a0b5a490c21a03e'
TREAD='cdaddeb299a9239821c7dbff7a2373312a4f4d984b71707ca17f3af4c90fd47b'


def project(raw):
    if hashlib.sha256(raw).hexdigest()!=RECEIPT:
        raise ValueError('not the exact reviewed Coldroot PASS receipt')
    r=json.loads(raw)
    c=r['checks']['coldroot']
    stop=r['shutdownDiagnostics']
    if not (r['passes'] is True and r['cleanStop'] is True and len(stop)==1 and
            stop[0]['code']==0 and stop[0]['allDimensionsSaved'] is True and c['forcedCorrections']==0 and
            c['profileBefore']==c['profileAfter']==[1,1,3,1,0] and c['actualAuthentication'] is False
            and r['cobblemonLoaded'] is False and len(c['setupTeleport'])==3):
        raise ValueError('invalid Coldroot closure')
    def leg(row):
        if row['walkedCells']!=274 or row['walkedEdges']!=273 or row['serverMarkers'][-1]!=273:
            raise ValueError('not the exact lower leg')
        return {k:row[k] for k in ('walkedCells','walkedEdges','jumps','serverMarkers')}
    return dict(schema='origins/coldroot-vanilla-lower-public/1',terrainSha256=TERRAIN,treadSha256=TREAD,
                nativeReceiptSha256=RECEIPT,nativeConsoleSha256=CONSOLE,
                runtime='Minecraft Java 1.21.1, disposable loopback Vanilla protocol',
                independentLowerCorridorTrial=True,normalStillwingAdmission=True,
                declaredSetupPlacements=1,forcedCorrectionsDuringWalk=0,
                outbound=leg(c['outward']),returned=leg(c['returned']),progressUnchanged=True,
                allDimensionsSaved=True,highBranchVerified=False,externalApproachSpursVerified=False,
                authenticationVerified=False,cobblemonLoaded=False,stockOrEconomyVerified=False)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('private_receipt',type=Path)
    print(json.dumps(project(p.parse_args().private_receipt.read_bytes()),indent=2,sort_keys=True))
