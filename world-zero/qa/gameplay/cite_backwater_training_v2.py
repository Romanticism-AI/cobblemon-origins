"""Reproduce the allowlisted V2 native witness without profile, inventories or positions."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json

SOURCE='2ddce265a503818749b6d394a7fca6935f97aeb5f7eec919174bfdd6ffd4e442'
SITES=('Lower clay cutoff','Upper broken deflector','East-road retreat')

def citation(data):
    if sha256(data).hexdigest()!=SOURCE:raise ValueError('Only exact successful Backwater V2 eligible')
    a=json.loads(data);b=a['checks']['fulgarBackwaterTraining'];q=b['earnedLevel']
    w=b['physicalWalk']; d=a['shutdownDiagnostics']
    if (a['scope']!='fulgar-backwater-training-only' or a['runtime']!='vanilla-java-1.21.1'
            or not a['passes'] or not a['cleanStop'] or a['microsoftAuthenticated'] or a['cobblemonLoaded']
            or len(d)!=1 or not d[0]['allDimensionsSaved'] or d[0]['code']!=0
            or a['protocolDiagnostics']['unexpectedPartialReads']!=0
            or q['xpInjected'] or q['dungeonClear'] or not b['paidFirstService']['paidService']
            or (q['level'],q['xp'],q['checkpoints'])!=(4,6,1)
            or (w['firstLeg']['walkedEdges'],w['secondLeg']['walkedEdges'],w['forcedCorrections'])!=(140,46,0)
            or w['wholeRealmCampaignWalk'] or b['backwaterLeaseLoaded'] or b['wetAnvilLoaded']
            or not b['noRewardsOrProgressWrite'] or b['grantedXpByExercise']
            or not b['dryMossStayedUnplanted'] or not b['defaultOffAndWrongOrderDenied']
            or len(b['readings'])!=3 or any(r['phase']!=i or not r['wrongValueRejected'] or not r['duplicateRejected']
                or not r['exactLiteralRead'] or r['lookAwayRejected']!=(i<2) for i,r in enumerate(b['readings']))
            or len(b['fixturePlacements'])!=3 or not all(r['operator'] for r in b['fixturePlacements'])):
        raise ValueError('Exact native receipt scope not satisfied')
    return dict(schema='origins/fulgar-backwater-native-public-witness/1',
        privateReceiptSHA256=SOURCE,geometrySHA256=b['geometrySha256'],
        dryRegionSHA256=b['regionSha256'],trainingPackSHA256=b['packSha256'],
        runtime='Minecraft Java 1.21.1, disposable loopback Vanilla protocol',
        earnedQualification=dict(firstServicePaid=True,level=4,classXP=6,canonicalReedglassCheckpointCount=1,
                                 operatorXPInjection=False,qualificationWaypointPlacements=True),
        trainingFixturePlacementCount=3,positiveLocalWalkEdges=[140,46],forcedMovementAfterStart=0,
        wholeRealmOrDungeonWalkProven=False,defaultOffAndWrongOrderDenied=True,
        observations=[dict(site=name,exactNativeCue=True,wrongValueRejected=True,duplicateRejected=True,
                           **({'lookAwayRejected':True} if i<2 else {})) for i,name in enumerate(SITES)],
        inventoryAndXPAndWearAndRoomAuthorityUnchanged=True,backwaterHostStayedUnplanted=True,
        authenticatedPlayerVerified=False,cobblemonLoaded=False,wetSnapshotLoaded=False,nativeLeaseLoaded=False,
        recipeBookVerified=False,unexpectedPartialReads=0,cleanStop=True,allDimensionsSaved=True,exitCode=0)


if __name__=='__main__':
    a=ArgumentParser(description=__doc__)
    a.add_argument('source',type=Path);a.add_argument('output',type=Path);v=a.parse_args()
    r=citation(v.source.read_bytes())
    with v.output.open('x') as f:json.dump(r,f,indent=2);f.write('\n')
