"""Render a short GitHub Actions summary from the two owned test receipts."""
import argparse
import hashlib
import json
from pathlib import Path
import re


def receipt(path, schema):
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError):
        return {}
    if isinstance(data, dict) and data.get('schema') == schema:
        return data
    return {}


def bind_receipts(vanilla, fabric, archive):
    """A partial run can be reported, but never attribute a result to another ZIP."""
    if archive is None:
        return vanilla, fabric, (), None
    try:
        with archive.open('rb') as source:
            expected = hashlib.file_digest(source, 'sha256').hexdigest()
    except OSError:
        return {}, {}, ('No está disponible el ZIP de esta ejecución.',), None
    findings = []
    trusted = []
    for label, data in (('Vanilla', vanilla), ('Fabric', fabric)):
        if not data:
            trusted.append({})
            continue
        if data.get('sourceZipSha256') != expected:
            findings.append(f'{label}: el recibo no corresponde al ZIP de esta ejecución.')
            trusted.append({})
            continue
        scope = (
            {'runtime': 'vanilla-java-1.21.1', 'transport': 'loopback-disposable-offline',
             'microsoftAuthenticated': False, 'cobblemonLoaded': False}
            if label == 'Vanilla' else
            {'zero_players': True, 'canonical_gates_off': True,
             'authentication_verified': False, 'native_battle_verified': False,
             'clear_verified': False, 'debrief_verified': False}
        )
        if any(data.get(k) != value or type(data.get(k)) is not type(value) for k, value in scope.items()):
            findings.append(f'{label}: el recibo no respeta el alcance de este ensayo.')
            trusted.append({})
            continue
        if data.get('passes') is True:
            required = ('cleanStop',) if label == 'Vanilla' else (
                'fabric_listener_registered', 'no_binding_or_receipts')
            if any(data.get(k) is not True for k in required):
                findings.append(f'{label}: falta evidencia obligatoria para declarar PASS.')
                trusted.append({})
                continue
        trusted.append(data)
    return *trusted, tuple(findings), expected



def result(valid, flag):
    if flag is True:
        return 'PASS'
    if flag is False:
        return 'FAIL'
    return 'Sin recibo válido' if not valid else 'No comprobado'


def summary(vanilla, fabric):
    rows = []
    keys = vanilla.get('checks', {})
    if not isinstance(keys, dict):
        keys = {}
    for key, label, flag in [
        ('Stillwing Sanctuary', 'Articuno: hogar, reaparición y reconexión', 'persistedOnReconnect'),
        ('Stormlee Sanctuary', 'Zapdos: hogar, reaparición y reconexión', 'persistedOnReconnect'),
        ('Emberwell Sanctuary', 'Moltres: hogar, reaparición y reconexión', 'persistedOnReconnect'),
        ('professionTalent', 'Stillwing: extracción, reparación y talento', 'paidService'),
        ('stormfernMastery', 'Stormlee: fibra y fabricación', 'insufficientStockDenied'),
        ('blackglassMastery', 'Emberwell: cobre y fabricación de calidades mixtas', 'mixedGradeFitting'),
        ('frostpineContention', 'Frostpine: dos clientes y regeneración del recurso', 'secondHarvestExclusive'),
        ('iceglassOptics', 'Iceglass: observación y alineación de las lentes', None),
        ('moraineDescent', 'Moraine Intake: descenso desde la ruta y galería', None),
        ('stormleeFirstHuntWalk', 'Stormlee: tramo a pie al Levee Desk, sin salto ni XP', None),
        ('reedglassDatum', 'Reedglass: baliza en línea de visión desde dos puntos del camino', None),
        ('rushwaterFloodscar', 'Rushwater: marca visible desde tres posiciones nativas', None),
        ('stormleeRainshoe', 'Stormlee: altar original conservado y borde de la bajada visible', None),
        ('stillwingWindlip', 'Stillwing: altar original y borde visible de la salida oeste', None),
        ('emberwellFirecrest', 'Emberwell: cabeza y dos alas visibles desde llegada y patio', None),
        ('gantryWalk', 'Cinder Survey Gantry: caminata de ida y vuelta', None),
        ('cinderlineWalk', 'Cinderline Quarry: acceso y vuelta desde Survey Cut', None),
    ]:
        case = keys.get(key)
        passed = None
        if isinstance(case, dict):
            if flag == 'persistedOnReconnect':
                fall = case.get('fallRespawn')
                if isinstance(fall, dict) and flag in case:
                    passed = (case.get(flag) is True and fall.get('vanillaDeath') is True
                              and fall.get('returnedHome') is True
                              and fall.get('protectionExpiredNaturally') is True)
            elif flag:
                passed = case.get(flag)
            elif key == 'iceglassOptics':
                passed = case.get('realIceglassOpticsStage') == 2
            elif key == 'moraineDescent':
                witness = case.get('groundedColumns')
                columns = dict(pair for pair in witness
                               if isinstance(pair, list) and len(pair) == 2
                               and type(pair[0]) is int) if isinstance(witness, list) else {}
                expected = set(range(-1105, -1074))
                passed = (case.get('confirmedByServer') is True
                          and case.get('teleportsOrCorrectionsDuringWalk') == 0
                          and case.get('horizontalSpan') == 30 and case.get('verticalDescent') == 2
                          and case.get('expectedColumnCount') == 31
                          and columns.get(-1105) == 84 and columns.get(-1084) == 83
                          and columns.get(-1075) == 82
                          and expected.difference(columns) <= {-1085, -1083})
            elif key == 'stormleeFirstHuntWalk':
                passed = (case.get('homeToDesk') is True and case.get('initialCheckpointVerified') is True
                          and case.get('advancedExactlyOneCheckpoint') is True and case.get('nextStageVisible') is True
                          and case.get('grantXp') is False and case.get('teleportsDuringWalk') == 0)
            elif key == 'reedglassDatum':
                witnesses = case.get('witnesses')
                if isinstance(witnesses, dict):
                    passed = (case.get('lamp') == [1551, 72, 670]
                              and all(isinstance(witnesses.get(point), dict)
                                      and witnesses[point].get('firstHitLamp') is True
                                      and witnesses[point].get('lookAwayRejected') is True
                                      for point in ('upperFreightRoad', 'sluiceContact')))
            elif key == 'rushwaterFloodscar':
                witnesses = case.get('witnesses')
                passed = (case.get('tie') == [923, 72, 615, 'white_terracotta']
                          and case.get('snag') == [922, 74, 615, 'stripped_spruce_log']
                          and isinstance(witnesses, list)
                          and len(witnesses) == 3
                          and all(isinstance(row, dict) and row.get('firstHitTie') is True
                                  and row.get('lookAwayRejected') is True for row in witnesses))
            elif key == 'stormleeRainshoe':
                rows_seen = case.get('views')
                seen = {row.get('from'): row.get('exactTargetsSeen') for row in rows_seen
                        if isinstance(row, dict)} if isinstance(rows_seen, list) else {}
                passed = (case.get('originalAltarBlocksObserved') == 4
                          and seen == {'courtApproach':1, 'gate':1})
            elif key == 'stillwingWindlip':
                rows_seen = case.get('views')
                seen = {row.get('from'): row.get('exactTargetsSeen') for row in rows_seen
                        if isinstance(row, dict)} if isinstance(rows_seen, list) else {}
                passed = (case.get('originalAltarVisible') is True
                          and seen == {'arrival':3, 'westArch':1, 'westShoulder':2})
            elif key == 'emberwellFirecrest':
                witnesses = case.get('witnesses')
                views = {row.get('from'): row.get('firstHitParts') for row in witnesses
                         if isinstance(row, dict)} if isinstance(witnesses, list) else {}
                passed = (case.get('nativeArrivalFirstView') is True
                          and all(views.get(point) == ['head', 'leftQuill', 'rightQuill']
                                  for point in ('arrivalPad', 'forecourt')))
            elif key == 'cinderlineWalk':
                passed = (case.get('teleportsOrCorrectionsDuringWalk') == 0
                          and case.get('horizontalSpan', 0) >= 30 and len(case.get('legs', [])) == 2
                          and all(leg.get('confirmedByServer') is True for leg in case['legs']))
            else:
                passed = case.get('teleportsDuringWalk') == 0 and len(case.get('legs', [])) == 2
        rows.append((label, result(bool(vanilla), passed)))
    roster_passed = []
    for home in ('Stillwing Sanctuary','Stormlee Sanctuary','Emberwell Sanctuary'):
        case = keys.get(home)
        roster = case.get('roster') if isinstance(case, dict) else None
        if isinstance(roster, dict):
            roster_passed.append(roster.get('offered') == ['Warrior','Rogue','Hunter','Mage','Priest']
                                 and roster.get('guardianDirectTriggerDenied') is True
                                 and roster.get('progressionUnchanged') is True)
    rows.append(('Tres santuarios: cinco clases; el ID reservado no afecta el perfil',
                 result(bool(vanilla), all(roster_passed) if len(roster_passed) == 3 else None)))
    reed = keys.get('reedglassDryReturn')
    reed_passed = None
    if isinstance(reed, dict):
        hall, slope, cues = reed.get('hall'), reed.get('slope'), reed.get('witnesses')
        reed_passed = (
            all(reed.get(flag) is True for flag in ('separateDryGallery', 'olderRoadSeamReached',
                                                   'returnedToRelief', 'roomAuthorityUnchanged'))
            and reed.get('verifiedRoadDrop') == 4 and reed.get('returnJumps') == 4
            and reed.get('teleportsOrCorrections') == 0
            and type(reed.get('horizontalSpanPlanned')) in (float, int) and reed['horizontalSpanPlanned'] >= 79
            and isinstance(hall, list) and len(hall) == 16
            and isinstance(slope, list) and len(slope) == 10
            and isinstance(cues, dict) and all(isinstance(cues.get(k), dict) and
                cues[k].get('firstHit') is True and cues[k].get('lookAwayRejected') is True
                for k in ('reliefReturnLamp', 'southernGalleryLamp', 'floodDatumOutside')))
    rows.append(('Reedglass: galería seca, salida al camino antiguo y vuelta',
                 result(bool(vanilla), reed_passed)))
    quarry = keys.get('cinderlineWalk')
    high = quarry.get('highReturn') if isinstance(quarry, dict) else None
    high_passed = None
    if isinstance(high, dict):
        quarries = ('surveyGauge', 'cyanCeilingTrace', 'returnLantern')
        cues = high.get('cues')
        legs = high.get('legs')
        high_passed = (all(high.get(flag) is True for flag in ('distinctHighExit', 'reachedOlderExteriorRoad',
                                                               'returnedToSurvey'))
                       and high.get('spanEachWay') == 62 and high.get('ascentOutward') == 3
                       and high.get('outwardOrdinaryJumps') == 3 and high.get('returnOrdinaryJumps') == 0
                       and high.get('teleportsOrCorrections') == 0 and isinstance(legs, list) and len(legs) == 12
                       and isinstance(cues, dict) and all(isinstance(cues.get(k), dict)
                           and cues[k].get('firstHit') is True and cues[k].get('lookAwayRejected') is True
                           for k in quarries))
    rows.append(('Cinderline: salida alta independiente, tres pistas y vuelta a Survey Cut',
                 result(bool(vanilla), high_passed)))
    moraine_return = keys.get('moraineEastReturn')
    moraine_return_passed = None
    if isinstance(moraine_return, dict):
        legs = moraine_return.get('legs')
        moraine_return_passed = (
            all(moraine_return.get(flag) is True for flag in ('distinctReturnExit', 'reachedOlderExteriorBank',
                                                              'settlingHouseRoundTrip'))
            and moraine_return.get('spanEachWay') == 124 and moraine_return.get('teleportsOrCorrections') == 0
            and moraine_return.get('oneBlockDrop') == 1 and moraine_return.get('outboundJumps') == 0
            and moraine_return.get('returnJumps') == 1 and isinstance(legs, list) and len(legs) == 8
            and all(isinstance(leg, dict) and leg.get('reverse') is (i >= 4) and leg.get('jumped') is (i == 7)
                    for i, leg in enumerate(legs)))
    rows.append(('Moraine: salida separada por East Inspection Return y regreso',
                 result(bool(vanilla), moraine_return_passed)))
    whiteout = keys.get('whiteoutRoostWalk')
    whiteout_passed = None
    if isinstance(whiteout, dict):
        witnesses = whiteout.get('witnesses')
        cues = whiteout.get('cursor')
        markers = ('LOWER_LEE_LINTEL', 'LEE_COURT', 'OLDER_ENTRY_JOIN', 'PRIMARY_MOUTH', 'GLACIER_REGISTER',
                   'LENS_GALLERY', 'CROWN_PERCH', 'SOUTH_TURN', 'LEE_RETURN_SPINE', 'RETURN_MOUTH',
                   'OLDER_RETURN_JOIN', 'LOWER_LEE_LINTEL_ON_RETURN')
        whiteout_passed = (all(whiteout.get(flag) is True for flag in ('walkedAllThreeRooms', 'usedSeparateReturnMouth',
                            'roomAuthorityStayedOff', 'noLevelXpOrExpeditionProgress'))
                           and whiteout.get('midWalkCorrections') == 0
                           and type(whiteout.get('roofedReturnGroundColumns')) is int
                           and whiteout['roofedReturnGroundColumns'] > 100
                           and isinstance(witnesses, dict) and all(isinstance(witnesses.get(k), dict)
                               and witnesses[k].get('groundedOnServer') is True for k in markers)
                           and isinstance(cues, dict) and all(isinstance(cues.get(k), dict)
                               and cues[k].get('firstHit') is True and cues[k].get('lookAwayRejected') is True
                               for k in ('lowerLeeLintel', 'crownPerchRoof', 'returnMouthRoof')))
    rows.append(('Whiteout Roost: Crown Perch y vuelta por la galería sur techada', result(bool(vanilla), whiteout_passed)))
    hoist = keys.get('blackglassHoistWalk')
    hoist_passed = None
    if isinstance(hoist, dict):
        witnesses = hoist.get('witnesses')
        cue = hoist.get('sight')
        segments = hoist.get('segments')
        markers = ('ORIGINAL_WEST_APPROACH', 'OLDER_WEST_ROAD_JOIN', 'DISTINCT_WEST_MOUTH',
                   'ROOFED_ANCHOR_GALLERY', 'EAST_RETURN_GALLERY', 'DISTINCT_EAST_MOUTH',
                   'OLDER_EAST_ROAD_JOIN', 'ORIGINAL_EAST_ROAD')
        hoist_passed = (all(hoist.get(flag) is True for flag in ('separateEastMouth', 'reachedOlderEastRoad',
                        'roomAuthorityStayedOff', 'noLevelXpOrExpeditionProgress'))
                        and hoist.get('teleportsOrCorrectionsDuringWalk') == 0
                        and isinstance(witnesses, dict) and all(isinstance(witnesses.get(k), dict)
                           and witnesses[k].get('groundedOnServer') is True for k in markers)
                        and isinstance(cue, dict) and cue.get('firstHit') is True
                        and cue.get('lookAwayRejected') is True
                        and isinstance(segments, list) and sum(isinstance(row, dict) and row.get('normalJump') is True
                                                               for row in segments) == 1)
    rows.append(('Blackglass Hoist: Anchor Gallery y regreso por boca oriental independiente',
                 result(bool(vanilla), hoist_passed)))
    bearing_passed = None
    if isinstance(hoist, dict) and isinstance(hoist.get('bearingCues'), dict):
        cues = hoist['bearingCues']
        west = cues.get('WEST_BEARING_CLAMP')
        forward = west.get('forwardCone') if isinstance(west, dict) else None
        bearing_passed = (hoist_passed is True and hoist.get('same115BlockRoute') is True
                          and hoist.get('originalWellsObserved') is True
                          and all(isinstance(cues.get(k), dict) and cues[k].get('firstHitCopper') is True
                                  and cues[k].get('lookAwayRejected') is True
                                  for k in ('WEST_BEARING_CLAMP','EAST_BEARING_CLAMP'))
                          and isinstance(forward, dict) and forward.get('ordinaryNorthFacing') is True
                          and forward.get('forwardConeFirstHitCopper') is True
                          and forward.get('notOnLevelCrosshair') is True)
    rows.append(('Blackglass Hoist: abrazaderas del soporte y luz preservada (candidato privado)',
                 result(bool(vanilla), bearing_passed)))
    trail = keys.get('stormleeFirstHuntWalk')
    gate = trail.get('southGate') if isinstance(trail, dict) else None
    gate_passed = None
    if isinstance(gate, dict):
        gate_passed = (all(gate.get(flag) is True for flag in ('deskToGate', 'advancedExactlyOneCheckpoint',
                       'freightRoadPromptVisible', 'returnedUpSameRamp'))
                       and gate.get('rampSpan') == 19 and gate.get('verticalDescent') == 3
                       and gate.get('descentGroundHeights') == [79, 78, 77, 76]
                       and gate.get('traversedRampColumns') == 20 and gate.get('returnJumpCount') == 3
                       and gate.get('grantXp') is False and gate.get('teleportsDuringWalk') == 0)
    rows.append(('Stormlee: South Court Gate, descenso y regreso por la misma rampa',
                 result(bool(vanilla), gate_passed)))
    freight = gate.get('freightRoad') if isinstance(gate, dict) else None
    freight_passed = None
    if isinstance(freight, dict):
        freight_passed = (freight.get('gateToFreight') is True and freight.get('returnedToGate') is True
                          and freight.get('rampSpan') == 16 and freight.get('columnsCrossed') == 17
                          and freight.get('stageBefore') == 3 and freight.get('stageAfter') == 4
                          and freight.get('outboundJumpCount') == 3 and freight.get('returnJumpCount') == 1
                          and freight.get('grantXp') is False and freight.get('teleportsOrCorrections') == 0)
    rows.append(('Stormlee: South Court Gate a Freight Road y regreso',
                 result(bool(vanilla), freight_passed)))
    upper = freight.get('upperFreight') if isinstance(freight, dict) else None
    upper_passed = None
    if isinstance(upper, dict):
        legs = upper.get('checkedCurveLegs')
        upper_passed = (upper.get('freightToUpperBend') is True and upper.get('returnedToFreight') is True
                        and upper.get('stageAfter') == 5 and upper.get('nextPrompt') == 'Lower Freight Bend'
                        and type(upper.get('outwardSpan')) in (int, float) and upper['outwardSpan'] > 140
                        and isinstance(legs, list) and len(legs) == 8
                        and all(isinstance(leg, dict) and leg.get('reverse') is (i >= 4)
                                and leg.get('jumped') is (i >= 4) for i, leg in enumerate(legs))
                        and upper.get('grantXp') is False and upper.get('teleportsOrCorrections') == 0)
    rows.append(('Stormlee: Upper Freight Bend y regreso por cuatro tramos del camino',
                 result(bool(vanilla), upper_passed)))
    lower = upper.get('lowerFreight') if isinstance(upper, dict) else None
    lower_passed = None
    if isinstance(lower, dict):
        stops = lower.get('checkpoints')
        segments = lower.get('segments')
        names = ('Lower Freight Bend', 'Rushwater Junction', 'Rushwater Roadside', 'Rushwater Entrance')
        lower_passed = (trail.get('allEightStopsVerified') is True and trail.get('returnedToStormlee') is True
                        and lower.get('finishedAtStage') == 9 and lower.get('returnedToUpperBend') is True
                        and lower.get('grantXp') is False and lower.get('teleportsOrCorrections') == 0
                        and isinstance(stops, list) and len(stops) == len(names)
                        and all(isinstance(row, dict) and row.get('label') == name
                                and row.get('stageBefore') == i + 5 and row.get('stageAfter') == i + 6
                                for i, (row, name) in enumerate(zip(stops, names)))
                        and isinstance(segments, list) and len(segments) == 24
                        and all(isinstance(segment, dict) and segment.get('reverse') is (i >= 12)
                                for i, segment in enumerate(segments)))
    rows.append(('Stormlee: ocho paradas del First Hunt Trail y vuelta sin teletransporte',
                 result(bool(vanilla), lower_passed)))
    turn = keys.get('rushwaterFloodscar')
    scar = turn.get('chalkScar') if isinstance(turn, dict) else None
    chalk_checked = None
    if isinstance(scar, dict):
        witnesses = scar.get('witnesses')
        chalk_checked = (scar.get('calcite') == [928, 71, 586, 'calcite']
                         and isinstance(witnesses, list) and len(witnesses) == 2
                         and all(isinstance(row, dict) and row.get('firstHitCalcite') is True
                                 and row.get('lookAwayRejected') is True for row in witnesses))
    rows.append(('Rushwater: Chalk Scar visible en el desvío de recolección',
                 result(bool(vanilla), chalk_checked)))
    iceglass = keys.get('iceglassOptics')
    expedition = iceglass.get('expedition') if isinstance(iceglass, dict) else None
    expedition_passed = None
    if isinstance(expedition, dict):
        expedition_passed = (expedition.get('level') == 10 and expedition.get('xp') == 45
                             and expedition.get('unspentTalentPoints') == 8
                             and expedition.get('reorderedStationDenied') is True
                             and expedition.get('completedRevisitDenied') is True)
    rows.append(('Articuno: nivel 10 por reconocimientos en orden, sin victoria de combate',
                 result(bool(vanilla), expedition_passed)))
    obstruction = keys.get('obstructedRespawn')
    obstruction_passed = None
    if isinstance(obstruction, dict):
        flags = ['nativeDeath', 'safeArchiveFallback', 'retainedDeathMarker',
                 'originalBindingPreserved', 'blocksRestored', 'automaticHomeReturn',
                 'markerClearedAfterReturn', 'protectionExpiredNaturally']
        obstruction_passed = (all(obstruction.get(flag) is True for flag in flags)
                              and obstruction.get('additionalDeaths') == 0)
    rows.append(('Stormlee: plataforma bloqueada, espera y regreso seguro',
                 result(bool(vanilla), obstruction_passed)))
    blackglass = keys.get('blackglassMastery')
    if isinstance(blackglass, dict):
        rows.append(('Blackglass: inventario lleno no consume ingredientes',
                     result(bool(vanilla), blackglass.get('fullInventoryPreservesIngredients'))))
        repair_flags = ('earlyRepairDenied', 'naturallyWornPickRepaired', 'replayedRepairDenied')
        repair = (all(blackglass.get(key) is True for key in repair_flags)
                  if all(key in blackglass for key in repair_flags) else None)
        rows.append(('Blackglass: reparación ganada y no duplicable', result(bool(vanilla), repair)))
    workshop = keys.get('stormfernMastery')
    reserve = workshop.get('unsafePoulticeDenied') if isinstance(workshop, dict) else None
    rows.append(('Stormlee: conserva la última reparación antes de preparar Poultice',
                 result(bool(vanilla), reserve)))
    stale = workshop.get('staleClosedOrderDiscarded') if isinstance(workshop, dict) else None
    rows.append(('Stormlee: cierre de taller descarta pedidos sin cobrar',
                 result(bool(vanilla), stale)))
    profession = keys.get('professionTalent')
    capacity = profession.get('fullInventory') if isinstance(profession, dict) else None
    capacity_passed = None
    if isinstance(capacity, dict):
        capacity_passed = (capacity.get('rejectedByServer') is True
                           and capacity.get('nodeUnspent') is True
                           and capacity.get('blockedWear') == 0 and capacity.get('blockedTimber') == 0
                           and capacity.get('retryTimber') == 1 and capacity.get('retryWear') == 1)
    rows.append(('Frostpine: inventario lleno, sin cobro; reintento entrega una vez',
                 result(bool(vanilla), capacity_passed)))
    vhash = vanilla.get('sourceZipSha256', '')
    fhash = fabric.get('sourceZipSha256', '')
    match = isinstance(vhash, str) and re.fullmatch('[a-f0-9]{64}', vhash) and vhash == fhash
    diag = vanilla.get('protocolDiagnostics')
    diag_pass = (diag.get('unexpectedPartialReads') == 0
                 if isinstance(diag, dict) and type(diag.get('unexpectedPartialReads')) is int else None)
    rows.append(('Transporte Vanilla: sin pérdidas fuera del recetario no cubierto',
                 result(bool(vanilla), diag_pass)))
    rows.append(('Recetario Vanilla nativo', 'No comprobado'))
    restart = keys.get('cleanProfileRestart')
    restart_passed = None
    if isinstance(restart, dict):
        before = restart.get('before')
        after = restart.get('after')
        digest = restart.get('sameSavedFilesReadOnly')
        flags = ('sameUuid', 'returnedToOriginalStillwingHome', 'lockedTalentDeniedAfterRestart',
                 'menuReadEarnedLevel2BranchA', 'replayAndClassReselectDenied', 'profileUnchangedAfterMenuAndReplay')
        restart_passed = (all(restart.get(k) is True for k in ('firstCleanStop', 'distinctProcesses', 'secondCleanStop'))
                          and isinstance(digest, dict) and set(digest) == {'player.dat','level.dat','scoreboard.dat'}
                          and all(isinstance(v, str) and re.fullmatch('[a-f0-9]{64}',v) for v in digest.values())
                          and isinstance(before, dict) and isinstance(after, dict)
                          and isinstance(before.get('earnedService'), dict) and before['earnedService'].get('paidService') is True
                          and isinstance(before.get('profile'), dict)
                          and before['profile'].get('owzp_lv') == 3 and before['profile'].get('owzp_t2') == 1
                          and before['profile'] == after.get('profileReadOfflineBeforeRearm')
                          and before.get('health') == after.get('healthOff') == after.get('healthAfterRearm') == 20
                          and all(after.get(k) is True for k in flags))
    rows.append(('Reinicio real: hogar, clase, nivel ganado y talento de Stillwing', result(bool(vanilla), restart_passed)))
    shoulder = keys.get('iceglassShoulderWalk')
    shoulder_passed = None
    if isinstance(shoulder, dict):
        checkpoints = shoulder.get('receipts')
        cues = shoulder.get('cues')
        expected = ('HANGINGWATER_WAYPOINT', 'ORDINARY_DESCENT', 'OLD_FRONT', 'NEW_FRONT', 'PRISM_LANDING',
                    'GROUNDING_SHELF', 'RETRACE_FRONT', 'RETRACE_OLD_FRONT', 'OLD_RETURN', 'RETURN_SOCKET')
        shoulder_passed = (all(shoulder.get(k) is True for k in ('walkedFromOriginalWaypoint',
                           'visitedPrismAndOriginalOptics', 'reachedOldReturnAndSocket', 'noJumpOrParkour',
                           'unchangedProgressionAndAuthority'))
                           and shoulder.get('midWalkCorrections') == 0 and shoulder.get('horizontalBlocks') == 56
                           and isinstance(checkpoints, dict) and set(checkpoints) == set(expected)
                           and all(isinstance(v, dict) and v.get('serverGrounded') is True for v in checkpoints.values())
                           and isinstance(cues, dict) and all(isinstance(cues.get(name), dict)
                               and cues[name].get('firstHit') is True and cues[name].get('lookAwayRejected') is True
                               for name in ('calvingFace', 'originalGroundingFacet')))
    rows.append(('Iceglass Relay: hombro glaciar y contacto de salida sin saltos (candidato privado)',
                 result(bool(vanilla), shoulder_passed)))
    ashen = keys.get('ashenCrownCollapseWalk')
    ashen_passed = None
    if isinstance(ashen, dict):
        poses = ashen.get('stands')
        rays = ashen.get('cues')
        expected = ('ORIGINAL_WAYPOINT', 'CREST_SPALL', 'OLDER_FRONT_ROAD', 'FRONT_MOUTH',
                    'CROWN_SURVEY', 'PROTECTED_RIM_JUNCTION', 'RIM_RETURN_MOUTH', 'OLDER_RIM_ROAD',
                    'ORIGINAL_WAYPOINT_AGAIN')
        ashen_passed = (all(ashen.get(k) is True for k in ('walkedOriginalFrontThroughCrownSurvey',
                        'returnedThroughIndependentRim', 'returnedToInitialRoad', 'gatesAndProgressUnchanged'))
                        and ashen.get('midWalkCorrections') == 0 and ashen.get('horizontalBlocks') == 174
                        and ashen.get('normalOneBlockJumps') == 8
                        and isinstance(poses, dict) and set(poses) == set(expected)
                        and all(isinstance(v, dict) and v.get('serverGrounded') is True for v in poses.values())
                        and isinstance(rays, dict) and all(isinstance(rays.get(k), dict)
                            and rays[k].get('firstHit') is True and rays[k].get('lookAwayRejected') is True
                            for k in ('crestSpall','entryHinge')))
    rows.append(('Ashen Crown: frente, Crown Survey y vuelta por el borde separado (candidato privado)',
                 result(bool(vanilla), ashen_passed)))
    terrain_pair = keys.get('reviewedTerrainPair')
    pair_passed = None
    if isinstance(terrain_pair, dict):
        pair_passed = (terrain_pair.get('bothWalksInOnePrivateFixture') is True
                       and terrain_pair.get('realms') == ['Articuno','Moltres']
                       and terrain_pair.get('galespineIncluded') is False
                       and terrain_pair.get('defaultGatesOrProgressChanged') is False
                       and shoulder_passed is True and ashen_passed is True)
    rows.append(('Iceglass y Ashen Crown: ambas rutas en una sola copia privada', result(bool(vanilla), pair_passed)))
    full_scope = vanilla.get('scope') == 'full-vanilla-core'
    historical_full = ('scope' not in vanilla and (vanilla.get('passes') is False or
                       all(k in keys for k in ('Stillwing Sanctuary','Stormlee Sanctuary',
                                              'Emberwell Sanctuary','frostpineContention'))))
    full_suite = vanilla.get('passes') if full_scope or historical_full else None
    rows.append(('Ensayo Vanilla de principio a fin', result(bool(vanilla), full_suite)))
    rows.append(('Listener de Reedglass en Fabric; cero jugadores', result(bool(fabric), fabric.get('passes'))))
    rows.append(('Ambos ensayos usaron el mismo ZIP de origen', 'PASS' if match else 'No comprobado'))
    rows += [('Autenticación Microsoft y batalla real de Cobblemon', 'No comprobado'),
             ('Bond completo, reparto de botín y victoria de mazmorra', 'No comprobado')]
    return ('## ORIGINS: evidencia automática de juego\n\n'
            '| Comprobación | Estado |\n|---|---|\n'
            + ''.join(f'| {label} | {state} |\n' for label, state in rows)
            + '\nVanilla usa bots sin cuenta, aislados en loopback. Fabric conserva autenticación '
              'y no simula una sesión. Estos resultados no certifican toda la alfa.\n')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('vanilla', type=Path)
    p.add_argument('fabric', type=Path)
    p.add_argument('--archive', type=Path, help='Bind both receipts to the actual input ZIP in CI')
    a = p.parse_args()
    vanilla, fabric, findings, digest = bind_receipts(
        receipt(a.vanilla, 'origins/vanilla-bot-gameplay/1'),
        receipt(a.fabric, 'origins/headless-reedglass-no-client/1'), a.archive)
    print(summary(vanilla, fabric))
    if digest is not None:
        print(f'ZIP de esta ejecución (SHA-256): `{digest}`')
    for finding in findings:
        print(f'- Evidencia excluida: {finding}')
    if findings and (vanilla or fabric or digest is not None):
        raise SystemExit(1)
