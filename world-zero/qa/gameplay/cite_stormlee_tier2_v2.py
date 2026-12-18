"""Publish only the pinned, identifier-free Stormlee Tier II V2 witness."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json

SOURCE='644eb2dea992f16b1a0c10aebb88091d255b5925dfe856c1a9587cdde60970ed'
ISSUER='de4501de065ab4c841808d1918b393538615d65d9ff1cb3cecc801926bed5423'

def citation(data):
    if sha256(data).hexdigest()!=SOURCE:
        raise ValueError('Only exact approved successful Stormlee V2 receipt eligible')
    a=json.loads(data);b=a['checks']['stormleeTier2'];p=b['paidFirstService']
    paid=dict(q1=1,q2=0,typedOwnerTools=1,allRootweaveTools=1)
    if not (a['scope']=='stormlee-tier2-issuance-only' and a['runtime']=='vanilla-java-1.21.1'
            and a['passes'] and a['cleanStop'] and not a['microsoftAuthenticated'] and not a['cobblemonLoaded']
            and len(a['shutdownDiagnostics'])==1 and a['shutdownDiagnostics'][0]['code']==0
            and a['shutdownDiagnostics'][0]['allDimensionsSaved']
            and a['protocolDiagnostics']['unexpectedPartialReads']==0 and b['issuerSha256']==ISSUER
            and p['paidService'] and not p['fabricatedProgression'] and (p['level'],p['xp'])==(3,3)
            and p['operatorWaypointPlacement'] and not p['routeWalked'] and b['qualificationHadPlacements']
            and [(r['quality'],r['cuts'],r['actualWear']) for r in b['earnedAdditionalHarvests']]==[(2,3,3),(2,3,3),(1,3,3)]
            and b['q2CraftUsedTwoGenuineFibers'] and b['incompletePrerequisitesDenied']
            and b['realQ1RepairReserveCrafted'] and b['wrongGradeDenied']
            and len(b['safeGradeSwaps'])==2 and all(s['serverEmpty'] and s['serverRetainedPrevious'] for s in b['safeGradeSwaps'])
            and b['wrongGradeNativeReadback']==dict(q1=1,q2=1,tools=0,rank=None,owner=None,wear=2)
            and b['issuedNativeReadback']==paid and b['reconnectedNativeReadback']==paid and b['issued']
            and b['paymentSpent']==1 and b['repairReservePreserved'] and b['originalWearUnchanged']
            and b['directReplayDenied'] and b['sameIssuedProfileReconnected'] and b['noDuplicateOnReconnect']
            and not any(b[k] for k in ('realAuthenticatedAccount','backwaterLeaseLoaded','harvestWithTier2Tested'))):
        raise ValueError('Stormlee V2 witness outside exact validated scope')
    return dict(schema='origins/stormlee-tier2-native-public-witness/1',privateReceiptSHA256=SOURCE,
        issuerSHA256=ISSUER,runtime='Minecraft Java 1.21.1, disposable loopback Vanilla protocol',
        nativePaidServiceLevel=3,declaredQualificationAndCollectionWaypointPlacements=True,
        continuousRouteWalkProven=False,genuineAdditionalHarvestGrades=[2,2,1],
        q2PaymentCraftedFromTwoEarnedQ2Fibers=True,earnedSeparateRepairReserve=True,
        incompleteAndWrongGradeDeniedWithoutSpend=True,serverWitnessedBothSafeOffhandGradeSwaps=True,
        privateTierTwoIssued=True,rootweaveCMD=423274,boundToSameIssuedProfile=True,
        exactlyOneQ2Spent=True,exactlyOneToolIssuedAndRecoveredOnRejoin=True,
        xpOriginalWearOriginalToolAndRepairReserveUnchangedDuringIssuance=True,
        sameSessionAndRejoinDuplicateDenied=True,authenticatedPlayerVerified=False,cobblemonLoaded=False,
        nativeBackwaterLeaseLoaded=False,gatheringWithIssuedToolProven=False,recipeBookVerified=False,
        unexpectedPartialReads=0,cleanStop=True,allDimensionsSaved=True,exitCode=0)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    result=citation(a.source.read_bytes())
    with a.output.open('x') as f:
        json.dump(result,f,indent=2);f.write('\n')
