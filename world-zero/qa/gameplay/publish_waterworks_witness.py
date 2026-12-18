"""Reduce the original private V3 receipt to a strict, non-identifying citation."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

V3='c6e5414d8affdfef82730b7706e0ed13394a283d743c473d188250459449be41'
SITES=('Driftglass Watch','Runoff Gauge','Iceglass Relay')
PASS=('paidFirstServiceRequired','defaultOff','outOfOrderDenied','ttlDidNotReplay',
      'reloadWithCanonicalRearmDidNotReplay','sameIssuedPlayerReconnected',
      'inventoryAndVanillaAndClassXPUnchanged','whiteoutProgressAndPrivateGateUnchanged',
      'whiteoutEntranceNotTraversed')

def public_receipt(blob: bytes):
    if sha256(blob).hexdigest()!=V3:raise ValueError('Only the exact successful Waterworks V3 receipt can be summarized')
    doc=json.loads(blob)
    w=doc['checks']['articunoWaterworks']
    d=doc['shutdownDiagnostics']
    q=w['paidQualification']
    verified=w['verifiedCheckpoints']
    if (not (doc['passes'] and doc['cleanStop']) or doc['microsoftAuthenticated'] or doc['cobblemonLoaded']
            or len(d)!=1 or d[0]['code']!=0 or d[0]['signal'] is not None or not d[0]['allDimensionsSaved']
            or doc['protocolDiagnostics']['unexpectedPartialReads']!=0
            or w['campaignWalkClaimed'] or w['realTtlTicks']!=24000 or not all(w.get(k) is True for k in PASS)
            or not q['paidService'] or (q['treesHarvested'],q['level'],q['xp'])!=(3,3,3)
            or not verified['expired']['ledgerUnchanged'] or not verified['reloadClearedBeforeReconnect']
            or tuple(r['site'] for r in w['records'])!=SITES
            or not all(all(r[k] is True for k in ('wrongValueRejected','lookAwayRejected','duplicateRejected'))
                       for r in w['records'])):
        raise ValueError('Receipt does not support full declared scope')
    return {
        'schema':'origins/articuno-waterworks-public-native-witness/1','privateReceiptSHA256':V3,
        'geometrySHA256':w['geometrySha256'],'privateOptInPackSHA256':w['packSha256'],
        'runtime':'Minecraft Java 1.21.1, disposable loopback Vanilla protocol',
        'ordinaryArticunoAdmission':True,'levelEarned':q['level'],'paidFirstService':True,
        'postServiceClassXP':q['xp'],'materialOrXPInjectedByTest':False,
        'landmarks':[dict(site=r['site'],correctReadingObserved=True,wrongValueRejected=r['wrongValueRejected'],
                          lookAwayRejected=r['lookAwayRejected'],duplicateRejected=r['duplicateRejected'])
                     for r in w['records']],
        'privateFixturePlacementCount':len(w['placements']),'betweenLandmarkFixturePlacements':True,
        'defaultOff':True,'outOfOrderDenied':True,'playedCampaignWalk':False,
        'ttlGameTicks':w['realTtlTicks'],'stockTickSprintUsed':True,'expiredReadRejected':True,
        'stockReload':True,'sameIssuedProfileRejoinedAfterCanonicalRearm':True,'staleReadRejectedAfterReload':True,
        'inventoryUnchanged':True,'classAndVanillaXPUnchanged':True,'whiteoutRelatedGateAndProgressUnchanged':True,
        'whiteoutEntered':False,'authenticatedPlayerVerified':False,'cobblemonLoaded':False,
        'recipeBookVerified':False,'expectedRecipeBookPacketExclusions':doc['protocolDiagnostics']['excludedRecipeBookReads'],
        'unexpectedPartialReads':0,'allDimensionsSaved':True,'cleanStop':True,'exitCode':0
    }

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('output',type=Path);v=p.parse_args()
    print_data=public_receipt(v.source.read_bytes())
    with v.output.open('x') as f:json.dump(print_data,f,indent=2);f.write('\n')
