"""Report readiness of an exact private Alpha review target; never grant live permission."""
from argparse import ArgumentParser
from dataclasses import dataclass
import json
from pathlib import Path

from run_private_nine_fields_fabric import inspect_stage, PIN as STAGE
from stage_private_nine_fields_fabric import GEO
from run_private_twelve_fields_fabric import inspect_stage as inspect_twelve, PIN as TWELVE_STAGE
from stage_private_twelve_fields_fabric import GEO as TWELVE_GEO
from run_alpha_onboarding_headless import ALL, ABSENT_OBJECTIVE
from stage_private_five_fields_fabric import exact, need, sha

ROOT=Path(__file__).resolve().parents[1]
CANONICAL_PACKSET='7b02db083e428157e474dd4b68cea4ca9cf74d65bf95cf3b1cb95713d81ba6d1'
SOURCE='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
COBBLEMON='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
NINE='nine-fields'
TWELVE='twelve-fields'
WHITEOUT_KEY='region/r.-2.-5.mca'
KETTLECUT_KEY='region/r.-4.-3.mca'
WHITEOUT_REGION='2f24620b5fe62a8dae1258286400a71e7cfe2a145ae8c93ef495fff030cc14a8'
KETTLECUT_REGION='3b63b434bbc971efdc632f921177fb8ed46dc02b8b0cc443f3cad1e7ca90efbe'
KETTLECUT_PACKS={'spruce-lee':'c35d97859a35b706a57facc79dc8e23e915946518b067f7e61a05521365327d2',
                 'cold-rim':'832e6d6b9cc5342a2c2d376c4c9a1eb147b59bdd2b7167c1d3d1f4a0d260836c'}
STOCK_JAR='f721ace78ca61c0ff7e0c564646be309e6afbcaf2cb8283b24c0846813f6bc6d'
VANILLA_SOURCE='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
PRIEST_PACK='4f04c2833c6abde5fe1e2f54a11950e8e09a079c6487b5ba3615b8358da14d38'
WHITEOUT_PACK='42236848c23bf306ae12596b32a3b2f51cac9fa186f2c99244bf579e37405465'
MILESTONES='c3e34b1998a240c10678b541c9b17ee4c5f73a14936c2f19f066ef10e20dc3ce'


@dataclass(frozen=True)
class Review:
    key: str
    path: str
    digest: str
    tier: str
    revision: str
    preview: str


E='qa/gameplay/evidence/'
TWELVE_NATIVE_PATH=E+'Twelve-Fields-Fabric-Zero-Client.json'
TWELVE_NATIVE_SHA='abc4c2106c924157a79ea35f6ceb368a83630a3b80d6a9bd4772eee474ba1595'
REVIEWED=(
    Review('sealed',E+'Nine-Fields-Fabric-Zero-Client.json','10339022661ea6674480c395e33912008cbadd232d2fb696c67461c44bfd53e3',
           'fabric_no_client','exactTargetCanonicalPacks','fabric_boot_and_signed_loaded_blocks'),
    Review('whiteout',E+'Whiteout-Proposed-Sneasel-Native-V2.json','c68319e42a775882eb8af18f25e81b215c87119b945bb44186616790eff49e4c',
           'fabric_no_client','exactTargetWithOneSeparateOptionalSmokePack','whiteout_stock_spawn_and_disposal'),
    Review('kettlecut',E+'Kettlecut-Cobblemon-Two-Bed-No-Player.json','69ce292250a294d418820ad48dbd14f1fcda1b27c29fca986d87c4301fbf9114',
           'fabric_no_client','exactTerrainWithTwoSeparateOptionalSmokePacks','kettlecut_stock_spawn_and_disposal'),
    Review('stock', 'wildlife/native/npc_battle_qa/Native-Stock-NPC-Negative-25589.json',
           '549a39a56fbe1085a2dae75eb6c0c6f6db104f030d1437207b9e8295718b556e',
           'stock_npc_only','separateFlatFixtureAndPrivateMod','npc_move_faint_without_player_observation'),
    Review('priest',E+'Priest-L4-Aid-Native-V2.json','4085e475320e87440aafd54191ebfcc587fe551cd691a7630fd2c4317603b08e',
           'vanilla_bots','olderVanillaArchiveAndDifferentOptionalPack','priest_level_four_vanilla_ability'),
)
# No receipts presently reviewed against this target have an authenticated trusted player callback.
NON_AUTHENTICATED=frozenset({'vanilla_bots','stock_npc_only','parser','screenshot','atlas','fabric_no_client'})
def authority(tier):
    # A tier label is not authorization. Any future trusted authenticated source needs an explicit new
    # named and pinned Review plus exact scope verification. No uploaded/unknown JSON is accepted here.
    if tier in NON_AUTHENTICATED:
        return False
    raise ValueError('unregistered evidence tier cannot grant capability')


def packset_digest(packs):
    return sha(json.dumps(packs,sort_keys=True,separators=(',',':')).encode())


def verify_stage(staged):
    need(staged['geometrySha256']==GEO and staged['sourceZipSha256']==SOURCE,'not the exact readiness terrain revision')
    need(len(staged['canonicalPacks'])==18 and packset_digest(staged['canonicalPacks'])==CANONICAL_PACKSET,
         'wrong exact canonical pack revision')
    need(staged['optionalPacks'] is False and staged['serverStarted'] is False,'not a pristine review target')


def validate(review,d):
    if review.key=='sealed':
        need(d['stageSha256']==STAGE and d['geometrySha256']==GEO and d['sourceZipSha256']==SOURCE
             and d['joinedPlayers']==0 and d['authenticatedLoginVerified'] is False and d['gameplayVerified'] is False
             and d['onlineMode'] is True and d['whitelistEnforced'] is True and d['optionalPacksLoaded'] is False
             and d['loopbackOnly'] is True and d['noRconOrQuery'] is True and d['preflightUnchanged'] is True,
             'not the reviewed closed no-client boot')
        need(len(d['rounds'])==1,'unexpected sealed round count')
        r=d['rounds'][0]
        gates=r['gates']
        need(len(gates)==35 and all((value is None if key in (
                '#armed/osa_state','#skinning/owrp_gate') else type(value) is int and value==0)
                for key,value in gates.items()) and r['enrolledClients']==0
             and r['allDimensionsSaved'] is True and r['cleanExit'] is True and r['canonicalPacksUnchanged'] is True
             and len(r['actualEnabledCanonicalPacks'])==18 and len(r['loadedWitnesses'])==40,
             'closed no-client boundary was not witnessed')
        return {'closedGateValues':gates,'actualEnabledCanonicalPacks':r['actualEnabledCanonicalPacks']}
    if review.key=='whiteout':
        need(d['sourceStage']==STAGE and d['finalGeometry']==GEO and d['finalRegion']==WHITEOUT_REGION
             and d['packSha256']==WHITEOUT_PACK and d['species']=='cobblemon:sneasel'
             and d['canonicalPacksUnchanged'] is True and d['cleanStop'] is True and d['zeroPlayers'] is True
             and d['authenticatedLogin'] is False and d['battle'] is False and d['reward'] is False
             and d['specimenIsApproved'] is False and d['result']['cleanupVerified'] is True,
             'not the exact Whiteout no-player proposal proof')
        return {'optionalPackSha256':WHITEOUT_PACK,'regionSha256':WHITEOUT_REGION}
    if review.key=='kettlecut':
        need(d['terrain']==GEO and d['region']==KETTLECUT_REGION and d['packs']==KETTLECUT_PACKS
             and d['zero_players'] is True and d['online_mode'] is True and d['empty_whitelist'] is True
             and d['authentic_players_verified'] is False and d['natural_spawning_verified'] is False
             and d['battle_behavior_or_rewards_verified'] is False and d['clean_all_dimensions'] is True,
             'not the exact Kettlecut command-spawn no-player proof')
        return {'optionalPackHashes':KETTLECUT_PACKS,'regionSha256':KETTLECUT_REGION}
    if review.key=='stock':
        need(d['fixtureJarSha256']==STOCK_JAR and d['playerActors']==0 and d['registeredNativeNPCs']==2
             and d['authenticatedPlayerBattleVerified'] is False and d['guardianOrAlphaBattleVerified'] is False
             and d['nativePvW'] is False and d['rewardsVerified'] is False and d['nativeVictoryEvents']==d['nativeEndEvents']==1
             and d['dropObserverAccepted']==d['dropObserverHostLookups']==0 and d['allDimensionsSaved'] is True,
             'stock NPC isolated engine proof cannot be classified as player evidence')
        return {'privateFixtureJarSha256':STOCK_JAR}
    if review.key=='priest':
        need(d['sourceZipSha256']==VANILLA_SOURCE and d['runtime']=='vanilla-java-1.21.1'
             and d['microsoftAuthenticated'] is False and d['cobblemonLoaded'] is False and d['cleanStop'] is True
             and d['passes'] is True and d['checks']['priestAidTalent']['packSha256']==PRIEST_PACK,
             'not the exact private Vanilla Priest proof')
        return {'olderVanillaSourceSha256':VANILLA_SOURCE,'optionalPackSha256':PRIEST_PACK}
    raise ValueError('no named review validator')


REQUIRED={
    'authenticated_clients':{'requires':'ordinary Microsoft-authenticated native Cobblemon client on exact revision; realm selection, rejoin and death/respawn'},
    'natural_wild_lifecycle':{'requires':'managed natural spawn, threat/leash and retreat/reset against admitted players; not command spawn'},
    'wild_native_battle':{'requires':'real original wild PvW start, player contribution and native terminal events'},
    'native_capture_persistence':{'requires':'ordinary ball, native capture callback and exact owned specimen retained in Party/PC after restart'},
    'common_and_rare_drop_delivery':{'requires':'approved rates, naturally qualified common/rare rolls, actual inventory delivery and full-inventory replay across restart'},
    'authenticated_class_bond_equipment':{'requires':'live treasure/equipment, point spends and legal native species Bond actions against an authorized account'},
    'professions_economy_multiplayer':{'requires':'extraction/debit/craft/repair/trade and contention on authenticated clients with durable accounting'},
    'party_egg_and_faction_settlement':{'requires':'authenticated frozen party, independently authorized egg/reward/faction policy and idempotent credit'},
    'in_game_visual_review':{'requires':'actual client review of visual quality and discoverability; never substitutes for gameplay authority'},
}


def verify_twelve_stage(staged):
    need(staged['schema']=='origins/private-twelve-fields-fabric-stage/1'
         and staged['geometrySha256']==TWELVE_GEO and staged['sourceZipSha256']==SOURCE,
         'not the exact Twelve Fields readiness revision')
    need(len(staged['canonicalPacks'])==18 and packset_digest(staged['canonicalPacks'])==CANONICAL_PACKSET,
         'wrong Twelve Fields canonical pack revision')
    need(staged['optionalPacks'] is False and staged['serverStarted'] is False
         and staged['eulaAccepted'] is False and staged['gameplayVerified'] is False
         and staged['emptyWhitelist'] is True and staged['cobblemonSpawning'] is False
         and staged['vanillaSpawning'] is False,
         'Twelve Fields staging is not pristine and default OFF')
    need(len(staged['signedWitnesses'])==58 and staged['regionCount']==42
         and len(staged['changedRegions'])==10 and staged['unchangedRegions']==32,
         'unexpected Twelve Fields stage/runtime scope')
    regions=staged['regionHashes']
    need(regions.get(WHITEOUT_KEY)==WHITEOUT_REGION and regions.get(KETTLECUT_KEY)==KETTLECUT_REGION,
         'historical command-spawn regions do not match the Twelve Fields bytes')


def validate_twelve_native(d,staged):
    need(d['schema']=='origins/private-twelve-fields-fabric-sealed/1'
         and d['stageSha256']==TWELVE_STAGE and d['geometrySha256']==TWELVE_GEO
         and d['sourceZipSha256']==SOURCE and d['changedRegions']==staged['changedRegions'],
         'Twelve Fields native receipt is not for the exact target terrain and preflight')
    need(type(d['joinedPlayers']) is int and d['joinedPlayers']==0
         and all(d[key] is True for key in ('onlineMode','whitelistEnforced','loopbackOnly','noRconOrQuery',
                                            'eulaRemoved','preflightUnchanged'))
         and all(d[key] is False for key in ('authenticatedLoginVerified','gameplayVerified','publicDeployment',
                                             'optionalPacksLoaded','wildActions')),
         'native receipt is outside the zero-client closed scope')
    need(len(d['rounds'])==1,'expected one exact closed run')
    r=d['rounds'][0]
    need(type(r['enrolledClients']) is int and r['enrolledClients']==0
         and all(r[key] is True for key in ('allDimensionsSaved','cleanExit','canonicalPacksUnchanged',
                                            'noLeakedChunkTickets','worldIdentityPreserved')),
         'native receipt lacks clean save or closed zero-player state')
    packs=r['actualEnabledCanonicalPacks']
    need(len(packs)==18 and set(packs)==set(staged['canonicalPacks']),'wrong native canonical pack census')
    gates=r['gates']
    absent={f'{who}/{objective}' for who,objective in ABSENT_OBJECTIVE}|{'#skinning/owrp_gate'}
    need(len(gates)==35 and set(gates)=={f'{who}/{objective}' for who,objective in ALL}
         and all(value is None if name in absent else type(value) is int and value==0
                 for name,value in gates.items()),'missing or unexpectedly armed native gate')
    loaded=r['loadedWitnesses']
    expected={name:dict(plan,loadedAndExact=True) for name,plan in staged['signedWitnesses'].items()}
    need(len(loaded)==58 and loaded==expected,'58 signed block witnesses must be observed live without substitution')
    return dict(source=TWELVE_NATIVE_PATH,sha256=TWELVE_NATIVE_SHA,tier='fabric_no_client',
                countsAsAuthenticated=authority('fabric_no_client'),nativeBootVerified=True,
                joinedPlayers=0,enrolledClients=0,allDimensionsSaved=True,cleanExit=True,noLeakedChunkTickets=True,
                canonicalPacksObserved=len(packs),signedWitnessesObservedLive=len(loaded),closedGatesObservedLive=len(gates))


def report(root=ROOT,staged=None,*,candidate=NINE,stage_path=None,cache_path=None):
    if candidate==TWELVE:
        need(staged is None and stage_path is not None and cache_path is not None,
             'Twelve Fields requires explicit pristine stage and cache verification, not pre-parsed evidence')
        staged=inspect_twelve(stage_path,cache_path)
        verify_twelve_stage(staged)
    elif candidate==NINE:
        if staged is not None:
            verify_stage(staged)
    else:
        raise ValueError('unknown exact readiness target')
    preview={}
    for review in REVIEWED:
        if candidate==TWELVE and review.key not in ('whiteout','kettlecut'):
            continue
        d=json.loads(exact(root/review.path,review.digest))
        details=validate(review,d)
        if review.key=='sealed' and staged is not None:
            need(set(details['actualEnabledCanonicalPacks'])==set(staged['canonicalPacks']),
                 'sealed boot does not match the audited canonical pack names')
        relation=('historicalNineFieldsCommandSmokeWithIdenticalLocalRegionOnly'
                  if candidate==TWELVE else review.revision)
        preview[review.key]=dict(source=review.path,sha256=review.digest,revisionRelation=relation,
                                 tier=review.tier,proof=review.preview,countsAsAuthenticated=authority(review.tier),**details)
    milestones=json.loads(exact(root/'encounters/milestones.json',MILESTONES))
    need(milestones['activation'] is False and len(milestones['dungeons'])==9,'unexpected milestone activation or scope')
    bosses={}
    for d in milestones['dungeons']:
        need(d['activation'] is False and d['guardian']['status']=='proposed' and d['rewardPolicy'] is None,
             'unreviewed Guardian authority change')
        bosses[d['id']]={'realm':d['realm'],'level':d['level'],'proposedSpecies':d['guardian']['species'],
                         'approved':False,'rewardPolicy':None,'authenticatedNativeClear':False}
    unmet={key:{'status':'UNMET',**spec} for key,spec in REQUIRED.items()}
    unmet['rooted_dungeon_battles']={'status':'UNMET','requires':'real rooted authenticated player or party clears for all reviewed milestones',
                                    'dungeons':bosses}
    if candidate==TWELVE:
        exact_boot=json.loads(exact(root/TWELVE_NATIVE_PATH,TWELVE_NATIVE_SHA))
        compatibility=validate_twelve_native(exact_boot,staged)
        return {'schema':'origins/private-alpha-readiness/1','ready':False,
                'target':{'id':'exact-twelve-fields-canonical-private','sealedStageSha256':TWELVE_STAGE,
                          'geometrySha256':TWELVE_GEO,'baselineSha256':SOURCE,
                          'canonicalPackSetSha256':CANONICAL_PACKSET,'cobblemonSha256':COBBLEMON,
                          'pristineRuntimeRechecked':True},
                'exactTargetPristineReview':{'signedWitnessesPlanned':58,'changedRegions':10,
                                             'unchangedRegions':32,'canonicalPacks':18,
                                             'emptyWhitelist':True,'optionalPacks':False},
                'exactTargetNativeCompatibility':compatibility,
                'historicalPartial':preview,
                'excludedHistoricalProofs':{
                    'sealed':'different Nine Fields revision; no gate states or loaded observations inherited',
                    'stock':'separate flat fixture and private NPC-only mod',
                    'priest':'older Vanilla rehearsal and different optional pack'},
                'unmet':unmet}
    return {'schema':'origins/private-alpha-readiness/1','ready':False,
            'target':{'id':'exact-nine-fields-canonical-private','sealedStageSha256':STAGE,'geometrySha256':GEO,
                      'baselineSha256':SOURCE,'canonicalPackSetSha256':CANONICAL_PACKSET,'cobblemonSha256':COBBLEMON,
                      'pristineRuntimeRechecked':staged is not None},'previewOnly':preview,'unmet':unmet}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--candidate',choices=(NINE,TWELVE),default=NINE)
    p.add_argument('--stage',type=Path)
    p.add_argument('--cache',type=Path)
    p.add_argument('--report-only',action='store_true',help='emit diagnostic but do not enforce readiness exit status')
    a=p.parse_args()
    if bool(a.stage)!=bool(a.cache):
        p.error('--stage and --cache must be supplied together')
    if a.candidate==TWELVE and not a.stage:
        p.error('Twelve Fields requires explicit --stage and --cache; cannot reuse Nine Fields evidence')
    if a.candidate==TWELVE:
        out=report(candidate=TWELVE,stage_path=a.stage,cache_path=a.cache)
    else:
        out=report(staged=inspect_stage(a.stage,a.cache) if a.stage else None,candidate=NINE)
    print(json.dumps(out,indent=2,sort_keys=True))
    raise SystemExit(0 if out['ready'] or a.report_only else 2)
