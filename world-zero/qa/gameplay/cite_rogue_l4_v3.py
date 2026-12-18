"""Produce a public-safe summary of one exact, successful disposable Vanilla check."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

RAW='e801d4dd15e3877600cfced138ea7bf9bea2f29d0b91409632547e9e8bb7bbae'
BASE='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
PACK='d271b74dd2d5df6fefe6a2cf4c539020711f8cf04fe549915ee1a999bd36ae8e'


def require(ok):
    if not ok:
        raise ValueError('missing or mismatched exact Rogue V3 native evidence')


def cite(raw):
    require(sha256(raw).hexdigest()==RAW)
    doc=json.loads(raw)
    require(doc['sourceZipSha256']==BASE and doc['scope']=='rogue-l4-only'
            and doc['runtime']=='vanilla-java-1.21.1' and doc['transport']=='loopback-disposable-offline'
            and doc['microsoftAuthenticated'] is False and doc['cobblemonLoaded'] is False
            and doc['passes'] is True and doc['cleanStop'] is True)
    require(len(doc['shutdownDiagnostics'])==1)
    shutdown=doc['shutdownDiagnostics'][0]
    require(shutdown['code']==0 and shutdown['allDimensionsSaved'] is True and shutdown['stopRequested'] is True)
    require(doc['protocolDiagnostics']['unexpectedPartialReads']==0)
    rr=doc['checks']['rogueL4']
    require(rr['packSha256']==PACK and rr['paidRogues']==2 and rr['bothEarnedL4'] is True)
    flags=('blockedFullOnExactSweptWall','shortSucceededSameWall','wrongScopeNoCooldown',
           'restoredOrdinaryAir','clearPrivateScratchOnDeniedAndSuccessfulCast','noAuthorityInventoryOrTalentWrites')
    require(all(rr[k] is True for k in flags) and rr['sweptWallSampleIndices']==[6,7,8])
    values={}
    for k,distance,start in [('off',1.0,100),('short',.625,55),('long',1.0,90)]:
        m=rr[k]
        require(abs(m['length']-distance)<.0001 and m['cooldownObserved']==start-1)
        values[k]={'measuredBlocks':round(m['length'],6),'observedCooldownTicks':m['cooldownObserved'],
                   'clientAndServerEndpointAgreed':True}
    # Never serialize actor names, UUIDs, raw packet/log lines, or exact
    # individual endpoint coordinates from the disposable player test.
    return {'schema':'origins/public-native-evidence/1','scope':'two earned Rogue Lv4 Stillwing Sidestep choices',
            'sourceZipSha256':BASE,'candidateSha256':PACK,'privateReceiptSha256':RAW,
            'runtime':'Vanilla Java 1.21.1', 'transport':'disposable loopback bot fixture',
            'microsoftAuthenticated':False,'cobblemonLoaded':False,'nativeBattleAttested':False,
            'ordinaryOperatorWaypointsUsed':True,'realWalkBetweenActivitiesAttested':False,
            'defaultActivation':False,'commercialReleaseAttested':False,
            'paidRogues':rr['paidRogues'],'bothEarnedL4':rr['bothEarnedL4'],
            'observedMovement':values,'witnessedChecks':{k:rr[k] for k in flags},
            'allDimensionsSaved':True,'cleanStop':True,'unexpectedPacketReads':0,'passes':True}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('receipt',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    result=json.dumps(cite(a.receipt.read_bytes()),sort_keys=True,indent=2)+'\n'
    with a.output.open('x') as f:f.write(result)
