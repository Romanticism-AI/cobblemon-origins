"""Exact OFF nine-dungeon Alpha proof inventory. No authority, actor spawn or settlement."""
from argparse import ArgumentParser
from hashlib import sha256
import importlib.util
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
ROSTER=ROOT/'wildlife/native/guardian_roster_qa/build.py'
SEAT_SOURCE='qa/gameplay/articuno_guardian_seats.py'
SEAT_SOURCE_SHA='bccf9e30edbdb647820ad19d94d4d2a3b73ce21ffda25562f6dae65749c6fba6'
WHITEOUT_RECEIPT='qa/gameplay/evidence/Whiteout-Proposed-Sneasel-Native-V2.json'
WHITEOUT_SHA='c68319e42a775882eb8af18f25e81b215c87119b945bb44186616790eff49e4c'
REEDGLASS_SOURCE='wildlife/native/FabricGuardianMod.java'
REEDGLASS_SHA='12f56d8ce2b46bc8b99beeb94c9377653719dd8d69ff8b67f98d7ec581e9a2a0'
WHITEOUT_LIFECYCLE='wildlife/native/whiteout_lifecycle/WhiteoutLifecycle.java'
WHITEOUT_LIFECYCLE_SHA='8728820cb4955b637514fe8e3edcd2535967d964f6891ca5db0887e6fd9ae3f7'
ROOMS={'moraine','iceglass','whiteout','reedglass','fulgar','thunderhead','cinderline','blackglass','ashencrown'}
SEATS={
    'iceglass':([-1437,125,-1874],'f76dc9935ac19bedb93bf3e623df817c372cd3d220773ab3a6287ceb944c1998'),
    'whiteout':([-611,162,-2253],'2051b551996baf0ee87fa8fa7c26d954d881358adf935fe12f7a48a4e00db82d'),
}
PREV='proposed_quest_unlock_only_after_native_level_and_clear_proof'
EXPECT=(
    'trusted_authenticated_current_adventure_player_per_enrolled_contributor',
    'same_reviewed_world_instance_pack_loaded_support_and_exact_guardian_seat',
    'distinct_registered_original_entity_and_pokemon_uuid_with_approved_exact_species_and_form',
    'frozen_nonce_group_and_exact_minimum_distinct_roster_bound_before_native_battle_start',
    'actual_signed_room_controls_level_and_prior_native_clear_separate_from_score_or_teleport',
    'native_start_and_terminal_victory_same_battle_and_original_specimen_fainted_plus_eligible_contribution',
    'separate_authorized_reward_policy_native_inventory_restart_and_duplicate_delivery_rejection',
)
REJECT=(
    'not_native_authentication_or_profile_replaced_disconnected_dead_or_stale',
    'wrong_room_world_species_form_entity_uuid_booking_or_duplicate_player',
    'closed_gate_or_range_unloaded_blocks_stale_score_synthetic_fixture_or_force_grant',
    'no_player_npc_only_vanilla_bot_zero_client_spawn_boot_parser_visual_or_unknown_receipt',
    'capture_forfeit_flee_stopped_or_no_verified_native_faint_contribution',
    'replayed_battle_reward_egg_or_faction_credit_unapproved_or_unattributed',
)


def fail(ok, reason):
    if not ok:
        raise ValueError(reason)


def exact(path,digest):
    fail(path.is_file() and not path.is_symlink(),f'missing ordinary input: {path.name}')
    data=path.read_bytes()
    fail(sha256(data).hexdigest()==digest,f'wrong exact input: {path.name}')
    return data


def load_roster():
    spec=importlib.util.spec_from_file_location('guardian_stock_roster',ROSTER)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validate_evidence(dungeon,kind,path=None):
    """Return a reviewed evidence classification only; never consume trusted live state or grant credit."""
    denial={'battleQualified':False,'authenticatedPlayerQualified':False,'rewardQualified':False}
    if not isinstance(dungeon,str) or dungeon not in ROOMS:
        return dict(denial,status='UNKNOWN_DUNGEON')
    if not isinstance(kind,str):
        return dict(denial,status='UNKNOWN_EVIDENCE')
    if kind!='stock_no_player_spawn':
        known={'npc_only','vanilla_bot','zero_client_boot','parser','visual','signed_terrain',
               'local_policy_test','native_battle','authenticated_receipt','reward_receipt'}
        return dict(denial,status='NO_TRUSTED_NATIVE_BATTLE_RECEIPT' if kind in known else 'UNKNOWN_EVIDENCE')
    if dungeon!='whiteout' or path is None:
        return dict(denial,status='NO_EXACT_REVIEWED_STOCK_SPAWN')
    try:
        r=json.loads(exact(path,WHITEOUT_SHA))
    except (OSError,ValueError):
        return dict(denial,status='UNREVIEWED_STOCK_SPAWN')
    proof=r['result']
    if not (r['species']=='cobblemon:sneasel' and r['seat']==SEATS[dungeon][1]
            and r['guardian']==SEATS[dungeon][0] and r['specimenIsApproved'] is False
            and r['zeroPlayers'] is True and r['authenticatedLogin'] is False
            and r['battle'] is False and r['reward'] is False and r['cleanStop'] is True
            and proof['nativeOwnerFieldsAbsent'] is True and proof['uncatchable'] is True
            and proof['battling'] is False and proof['exactSpecimens']==1 and proof['cleanupVerified'] is True
            and proof['outputItems']==proof['outputXPOrbs']==0):
        return dict(denial,status='UNREVIEWED_STOCK_SPAWN')
    return dict(denial,status='EXACT_NO_PLAYER_STOCK_SPAWN_AND_CLEANUP_ONLY',sha256=WHITEOUT_SHA)


def rows(doc, placements, stock, white):
    fail(doc['activation'] is False and set(placements)==set(stock)==ROOMS
         and len(doc['dungeons'])==9 and {d['id'] for d in doc['dungeons']}==ROOMS,
         'not the exact OFF nine-dungeon scope')
    result=[]
    by_id={d['id']:d for d in doc['dungeons']}
    for d in doc['dungeons']:
        key=d['id']; p=placements[key]; s=stock[key]
        fail(d['activation'] is False and p['publicActivation'] is False and p['reviewedGeometry'] is True
             and d['rewardPolicy'] is None and d['guardian']['status']=='proposed' and s['status']=='proposed',
             'review is not actor or reward authority')
        fail(key==s['id'] and d['name']==s['name'] and d['guardian']['family']==s['family']
             and d['level']==s['level'] and s['species']=='cobblemon:'+d['guardian']['species'].lower(),
             'stock mapping differs from authored proposal')
        for coords in (d['entry'],p['anchors']['start']):
            fail(isinstance(coords,list) and len(coords)==3 and all(type(v) is int for v in coords),
                 'missing exact entrance coordinates')
        a=d['admission']
        fail(a['minimumLevel']==d['level'] and a['power']=='verified_character_level'
             and a['scope']=='frozen_roster' and a['partyMinimum']==(2 if d['level']==10 else 1)
             and a['previousMilestonePolicy']==(PREV if a['previousMilestone'] else 'not_required')
             and d['egg'] is (d['level']==10),'unexpected intended admission requirements')
        auth='UNVERIFIED_NO_AUTHENTICATED_BATTLE_RECEIPT'
        seat=None
        if key in SEATS:
            xyz,pin=SEATS[key]
            fail(s['guardianFeet'] is None,'alternate audited seat must not override native canonical coordinates')
            seat={'coordinates':xyz,'kind':'ADDENDUM_GEOMETRY_PROPOSAL','seatProofSha256':pin}
        elif s['guardianFeet'] is not None:
            fail(p['anchors'].get('guardian')==s['guardianFeet'],'guardian geometry differs from stock inventory')
            seat={'coordinates':s['guardianFeet'],'kind':'AUTHORED_CANONICAL_ANCHOR','seatProofSha256':p['proofSha256']}
        suffix=[]
        if a['previousMilestone']:
            prior=by_id.get(a['previousMilestone'])
            fail(prior is not None and prior['realm']==d['realm']
                 and prior['level']=={6:3,10:6}.get(d['level']),'not an authored same-realm prerequisite')
            suffix+=['live_prior_native_clear_for_each_contributor']
        if d['egg']:
            suffix+=['separate_egg_ritual_with_unblocked_return_not_implied_by_victory']
        evidence=dict(white) if key=='whiteout' else {'status':'NO_EXACT_REVIEWED_STOCK_SPAWN'}
        result.append({
            'id':key,'name':d['name'],'realm':d['realm'],'level':d['level'],
            'entrance':{'authoredRealmLocal':d['entry'],'assembledOverworldBlockAnchor':p['anchors']['start'],
                        'geometryProofSha256':p['proofSha256']},
            'guardianSeat':seat,'stockProposal':{'status':'PROPOSED_ONLY','species':s['species'],'family':s['family'],
                                                'nativeAssetSha256':s['speciesAssetSHA256']},
            'approvedEncounterCandidate':None,'actorBindingStatus':'AUTHORIZED_LIVE_ACTOR_NOT_ESTABLISHED',
            'stockSpawnEvidence':evidence,'nativeAuthStatus':auth,
            'observerCode':('OPT_IN_CANONICAL_LATE_SOLO_NO_NATIVE_RECEIPT' if key=='reedglass' else
                            'UNREGISTERED_TWO_PLAYER_READINESS_ONLY' if key=='whiteout' else None),
            'authorizedRewardPolicy':None,'liveRewardProviderVerified':False,'nativeBattleVerified':False,
            'frozenRosterMinimum':a['partyMinimum'],'requiresPriorNativeMilestone':a['previousMilestone'],
            'eggSeparate':d['egg'],'extraAcceptPredicates':suffix})
    return result


def inspect(jar):
    roster=load_roster()
    raw_stock=roster.roster(ROOT,jar)
    doc=None; placements={}
    for path,pin in roster.PINS.items():
        data=json.loads(exact(ROOT/path,pin))
        if path=='encounters/milestones.json':
            doc=data
        else:
            fail(not (set(placements)&set(data['rooms'])),'duplicate physical room')
            placements.update(data['rooms'])
    sources={SEAT_SOURCE:SEAT_SOURCE_SHA,REEDGLASS_SOURCE:REEDGLASS_SHA,WHITEOUT_LIFECYCLE:WHITEOUT_LIFECYCLE_SHA}
    for source,pin in sources.items():
        exact(ROOT/source,pin)
    white=validate_evidence('whiteout','stock_no_player_spawn',ROOT/WHITEOUT_RECEIPT)
    fail(white['status']=='EXACT_NO_PLAYER_STOCK_SPAWN_AND_CLEANUP_ONLY','no exact historic Whiteout stock scope')
    return {'schema':'origins/alpha-battle-inventory-off/1','activation':False,
            'nativeRuntimeLaunchedByThisAudit':False,'sources':{**roster.PINS,**sources,WHITEOUT_RECEIPT:WHITEOUT_SHA},
            'cobblemonSha256':raw_stock['cobblemon'],'currentAuthorizedNativeBattleReceipts':0,
            'acceptRequiresAll':list(EXPECT),'explicitRejectCases':list(REJECT),
            'rehearsalMissingApprovedCandidates':sorted(ROOMS),
            'dungeons':rows(doc,placements,{s['id']:s for s in raw_stock['dungeons']},white)}


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('cobblemon_jar',type=Path)
    args=parser.parse_args()
    print(json.dumps(inspect(args.cobblemon_jar),indent=2,sort_keys=True))
