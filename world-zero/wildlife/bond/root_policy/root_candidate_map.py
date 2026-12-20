"""Exact source registry of independent, unmounted root decision candidates."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
from audit_root_policy import PINS
HERE=Path(__file__).resolve().parent
# Stable rooted family IDs, deliberately not a gameplay registration table.
ROOT_CANDIDATES={
'F001':'GeodudeSturdy','F002':'IgglybuffSing','F003':'MagikarpDesperateFighter',
'F004':'PidgeyKeenEye','F008':'BergmiteGlacialRecovery','F009':'BuizelTidePursuit',
'F010':'ChinglingHelpingHand','F011':'CleffaCuteCharm','F012':'FrillishHex','F013':'HoothootDreamEater',
'F014':'LitwickWicklight','F015':'MisdreavusAstonish','F016':'OshawottShellDuel','F018':'RaltsEmpathicWard',
'F019':'RuffletSkywardChallenge','F020':'SeelDivingRescue','F021':'ShellderSpikeVolley',
'F022':'SneaselKeenEye','F023':'SnomSilkLine','F024':'SnoruntSnowHollow','F025':'SphealPackShelter',
'F026':'SquirtleTorrent','F027':'StarlyFlockRhythm','F028':'SwinubScentMark','F029':'TogepiWish',
'F030':'VanilliteIceBeam','F031':'ZoruaFalseTrail','F032':'ZubatSupersonic','F033':'AronIronBrace',
'F034':'BeldumPolarity','F035':'BudewDewpatch','F036':'BulbasaurSeedHarvest','F037':'CaterpieThreadLine',
'F038':'ChikoritaSootheWind','F039':'CroagunkPressureVent','F040':'DreepyDriftline','F041':'DuskullWatchfulGaze','F042':'FletchlingGaleWings','F043':'GastlyFogLens','F044':'JoltikClingThread','F045':'LotadLeafRill','F046':'MachopGuardbreaker','F047':'MagnemitePolarTrace',
'F048':'MareepGroundedRelay','F049':'OddishNightPowder','F050':'PichuStatic','F051':'RioluInnerFocus','F052':'RookideeUnnerve','F053':'RowletOvergrow','F054':'ScytherCarveArc','F055':'SewaddleThreadGuard','F056':'ShinxPursuitCurrent','F057':'ShroomishClearMycelium','F058':'SolosisPressureCollapse','F059':'SpearowReclaimShot','F060':'TaillowGuts','F061':'TurtwigWithdraw','F062':'WeedlePinpointVenom','F063':'AxewNotchedCleave','F064':'BagonRamline','F065':'CharmanderHeatVent','F066':'CherubiFruitMend','F067':'CyndaquilBlaze','F068':'DeinoBlindjaw','F069':'DwebbleShellArmor','F070':'EkansCoilvenom','F071':'FuecocoFurnaceChorus','F072':'GibleFissureLine','F073':'GrowlitheKeenNose',
'F074':'HappinyPatchUp','F075':'HoundourDuskPen','F076':'LarvitarRockMaul','F077':'NacliBrineDraw','F078':'NumelMagmaPin','F079':'PetililSunleafInfusion','F080':'PonytaCinderShot','F081':'RhyhornRockHead','F082':'SandileDuneMark','F083':'SandshrewSandVeil','F084':'TorchicHearthKick','F085':'TrapinchPitMarker','F086':'VulpixFoxfireSequence','F087':'ParasEffectSpore','F088':'PoliwagEddyRush','F089':'OnixFaultline','F090':'DiglettSandForce',
}
# Separate historical decision suites are checked by test_other_root_candidates.
# F017 also has a prior typed Tide Slide policy; only expiry/replay is rehearsed
# by that pure runner. All remain OFF.
SEPARATE_CANDIDATES={'F006':'RattataSuckerPunch','F007':'RiftRingBlink','F017':'TideSlidePolicy'}
def exact_catalog(raw):
    if sha256(raw).hexdigest()!=PINS['catalog']:raise ValueError('Wrong Stage II catalog')
    rows=json.loads(raw)['registry']
    if len(rows)!=90 or len({r['id'] for r in rows})!=90:raise ValueError('Wrong roots')
    return rows
def validate(rows):
    known={r['id']:r for r in rows}
    if not ROOT_CANDIDATES.keys()<=known.keys() or set(ROOT_CANDIDATES)&SEPARATE_CANDIDATES.keys():
        raise ValueError('Unknown or repeated candidate')
    if len(set(ROOT_CANDIDATES.values()))!=len(ROOT_CANDIDATES):raise ValueError('Reused candidate implementation')
    for f,name in ROOT_CANDIDATES.items():
        source=(HERE/(name+'.java')).read_text()
        test=(HERE/(name+'Test.java')).read_text()
        if f not in source+test:raise ValueError('Mismatched rooted source '+f)
        if known[f]['species'].lower() not in (source+test).lower():raise ValueError('Wrong native family '+f)
def coverage(raw):
    rows=exact_catalog(raw);validate(rows)
    all_ids=set(ROOT_CANDIDATES)|set(SEPARATE_CANDIDATES)
    roles=Counter(r['class'] for r in rows if r['id'] in all_ids)
    realms=Counter(k for r in rows if r['id'] in all_ids for k in r['realms'])
    return {'exactRoots':90,'offlineCandidateRoots':len(all_ids),'mainSourceSuiteCandidates':len(ROOT_CANDIDATES),
            'separatePurePolicyRoots':sorted(SEPARATE_CANDIDATES),'candidateRoleCounts':dict(sorted(roles.items())),
            'candidateRealmCounts':dict(sorted(realms.items())),'uncoveredRoots':[r['id'] for r in rows if r['id'] not in all_ids],
            'runtimeRegistrationVerified':False,'activeMappingsClaimed':0,'authenticatedCombatVerified':False}
