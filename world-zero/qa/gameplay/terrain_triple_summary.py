"""Check what one exact native traversal of the reviewed terrain triple actually proves."""
from argparse import ArgumentParser
import json
from pathlib import Path

WORLD='b6f6a17bd9859bfedcb91e61ef183bced9d8f9f2b2946cb0e106cffb6ff1cedf'
GEOMETRY='fcffb83661d16235ae9d1cc2cbe994342c007f9187c1d8932992c57f1b7a86e5'


def need(a,label):
    if not a:raise ValueError(label)


def true(row,keys):
    return all(row.get(key) is True for key in keys)


def grade(d):
    need(d.get('schema')=='origins/vanilla-bot-gameplay/1' and d.get('sourceZipSha256')==WORLD
         and d.get('scope')=='reviewed-terrain-triple-only' and d.get('runtime')=='vanilla-java-1.21.1'
         and d.get('transport')=='loopback-disposable-offline'
         and d.get('microsoftAuthenticated') is False and d.get('cobblemonLoaded') is False
         and true(d,('passes','cleanStop')),'not the exact successful integrated native run')
    c=d['checks']; q=c['reviewedTerrainTriple']
    need(q['sequentialRealms']==['Moltres','Articuno','Zapdos'] and q['regionGeometrySha256']==GEOMETRY
         and true(q,('onePrivateFixture','encounterGateRemainedOff','noGameplayProgressBeyondLevelOneAdoption','entryGatesDisarmed')),
         'one reviewed save and independent sequential realms required')
    m,i,g=c['ashenCrownCollapseWalk'],c['iceglassShoulderWalk'],c['galespineLeeSpall']
    need(m['horizontalBlocks']==174 and m['midWalkCorrections']==0 and len(m['stands'])==9
         and all(v['serverGrounded'] is True for v in m['stands'].values())
         and true(m,('walkedOriginalFrontThroughCrownSurvey','returnedThroughIndependentRim','returnedToInitialRoad','gatesAndProgressUnchanged'))
         and len(m['cues'])==2 and all(true(v,('firstHit','lookAwayRejected')) for v in m['cues'].values()),
         'missing Ashen native walking or sightline evidence')
    need(i['horizontalBlocks']==56 and i['midWalkCorrections']==0 and len(i['receipts'])==10
         and all(v['serverGrounded'] is True for v in i['receipts'].values())
         and len(i['cues'])==2 and all(true(v,('firstHit','lookAwayRejected')) for v in i['cues'].values())
         and true(i,('walkedFromOriginalWaypoint','visitedPrismAndOriginalOptics','reachedOldReturnAndSocket',
                     'noJumpOrParkour','unchangedProgressionAndAuthority')),
         'missing Iceglass native walking or original optics evidence')
    need(g['candidateRegionSha256']=='4bd9323913eafc0b062cb7ab232bde3386571e61cdd21c1759ace7048d72362a'
         and g['outward']['horizontalBlocks']==g['returned']['horizontalBlocks']==9 and g['forcedMoves']==0
         and g['allOriginalSupportsKept']==4 and g['signedGroundBlocksVerified']==3
         and len(g['view'])==6 and all(v['firstHit']==v['point'] and v['lookAwayRejected'] is True for v in g['view'].values())
         and true(g,('visibleNewGeologyAndMoss','inventoryAndProgressionUnchanged'))
         and all(g.get(name) is False for name in ('spawnOrHuntAuthorityUsed','graphicalClientVerified','whole23BlockRouteWalked')),
         'missing exact Galespine route or native material/habitat rays')
    return {'schema':'origins/private-reviewed-terrain-triple-native/1','source_archive_sha256':WORLD,
            'source_geometry_sha256':GEOMETRY,'one_save_three_sequential_protocol_clients':True,
            'native_step_blocks':248,'native_sightlines_with_negative_controls':10,
            'server_position_corrections_during_walking':0,'clean_stop':True,'live_encounter_enabled':False,
            'data_does_not_certify':['authenticated users','Cobblemon combat','client graphics','full dungeon clears']}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('receipt',type=Path)
    a=p.parse_args()
    print(json.dumps(grade(json.loads(a.receipt.read_text())),indent=2))
