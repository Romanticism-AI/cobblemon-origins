"""Summarize only native cooperative receipts tied to the approved source archive."""
from argparse import ArgumentParser
import json
from pathlib import Path

from reviewed_rehearsal import PIN_FILE

# Filename on the owned runner, expected focused scope, required evidence key.
CASES={
  'reedglass-gangboard':('Reedglass: pasarela, bloqueo y retirada','reedglass-gangboard-only','reedglassGangboard'),
  'stormcut':('Stormcut: escalada y retirada sin bloqueo','stormcut-handline-only','stormcutHandline'),
  'frostpine-foraging':('Frostpine: primera tala y regreso a pie','frostpine-foraging-walk-only','frostpineForagingWalk'),
  'mixed-workshop':('Zapdos y Moltres: pedido con grados mezclados','mixed-workshop-only','mixedWorkshop'),
  'gathering-wear':('Extracción: el fallo no desgasta herramientas','gathering-wear-only','deferredGatheringWear'),
  'gathering-practice':('Tier I: práctica persistente sin desbloquear rangos','gathering-practice-only','gatheringPractice'),
  'stormfern-lease':('Stormfern: caducidad y extracción exclusiva','stormfern-lease-only','stormfernLease'),
  'fulgar':('Fulgar: dos jugadores, rótulos y retirada','fulgar-grounding-only','fulgarGrounding'),
  'gantry':('Cinder Survey Gantry: ida y vuelta tras preparar el punto','gantry-native-only','gantryWalk'),
  'archive-zapdos-hike':('Folded Slate: recorrido al límite y regreso','archive-walk-to-zapdos-border-only','archiveBorderHike'),
  'archive-borders':('Threshold Archive: las tres fronteras a pie','archive-border-parity-only','archiveBorderParity'),
  'folded-slate':('Folded Slate: cruce natural en ambos sentidos','folded-slate-border-only','foldedSlateBorder'),
  'stillwing-workbench':('Stillwing: capacidad, pago y reparación','stillwing-workbench-only','stillwingWorkbench'),
  'whiteout':('Whiteout: dos lectores y acuerdo con plazo','whiteout-local-articuno-survey-no-dungeon-authority','whiteoutPair'),
  'cinderline':('Cinderline: dos pistas y salidas distintas','cinderline-lost-survey-only','cinderlineLostReturn'),
  'blackglass':('Blackglass: dos caras y una reserva','blackglass-alias-only','blackglassAliasContention'),
  'meltwater':('Meltwater: agua, dos cañas y dueño de la boya','frostpine-wet-rod-only','frostpineRodBaseline'),
  'bite':('Meltwater: picada natural y recogida vacía','frostpine-wet-bite-only','frostpineNaturalBite'),
  'meltwater-marker':('Meltwater: burbujas y aviso en la orilla','frostpine-wet-marker-only','frostpineSurfaceMarker'),
  'priest-aid':('Priest: curación voluntaria','priest-ally-aid-only','priestAllyAid'),
  'rogue-sidestep':('Rogue: pasos laterales y obstrucciones','rogue-sidestep-only','rogueSidestep'),
  'priest-cleanse':('Priest: limpia Slowness con consentimiento','priest-cleanse-only','priestCleanse'),
  'hunter-talents':('Hunter: daño y recuperación distintos','hunter-aim-talents-only','hunterAimTalents'),
  'mage-burst':('Mage: daño, alcance, visión y recarga','mage-burst-only','mageBurst'),
  'guard-talents':('Warrior: diferencias de las ramas A/B','front-guard-talents-only','frontGuardTalents'),
  'profile-restart':('Hogar, clase y talento tras reinicio','profile-restart-only','cleanProfileRestart'),
}


def safe_json(path):
    try:
        return json.loads(path.read_text())
    except (ValueError,OSError):
        return {}


def all_true(row, items):
    return all(row.get(item) is True for item in items)


def same_profile(row):
    before,after=row.get('profileBefore'),row.get('profileAfter')
    return (isinstance(before,list) and len(before)==5 and
            all(type(n) is int for n in before) and before==after)


def credible(check,row):
    """Additional native outcome constraints for the precise private lanes."""
    if check=='gantryWalk':
        legs=row['legs']
        return (row.get('setupTeleportSettled') is True and 1<=row.get('setupAcknowledgements')<=3
                and row.get('teleportsDuringWalk')==0 and len(legs)==2
                and all(leg['crossedFloorColumns']==wanted and leg['targetConfirmedByServer'] is True
                    for leg,wanted in zip(legs,(list(range(-988,-982)),list(range(-983,-989,-1))))))
    if check=='archiveBorderHike':
        return (row.get('fullArchiveToSanctuaryVerified') is False and row.get('forcedCorrections')==0
                and same_profile(row) and all(
                    row[t]['walkedEdges']==394 and row[t]['walkedCells']==395
                    and row[t]['jumps']==jumps and row[t]['serverMarkers'][-1]==394
                    for t,jumps in (('outward',6),('returned',7))))
    if check=='archiveBorderParity':
        return (set(row)=={'articuno','zapdos','moltres'} and all(
            row[r].get('fullArchiveSanctuaryJourneyVerified') is False and row[r].get('forcedCorrections')==0
            and all_true(row[r],('ordinaryForwardControl','twoWayDryCrossing','noJump')) and same_profile(row[r])
            and all(row[r][d]['distance']==n and len(row[r][d]['groundedColumns'])==n+1
                    and row[r][d]['serverConfirmedBoundaryBothSides'] is True for d in ('outward','returned'))
            for r,n in (('articuno',4),('zapdos',30),('moltres',9))))
    if check=='frostpineForagingWalk':
        return (row.get('noOperatorPlacement') is True and row.get('setupTeleport') is None
                and row.get('forcedCorrections')==0 and same_profile(row)
                and row['outlook']['positiveNativeHits']==3 and row['outlook']['authenticTimber']==1
                and row['returnedWithAuthenticTimber']==1 and row['woodenAxeUsesRemaining']==9
                and all(row[way]['walkedCells']==170 and row[way]['walkedEdges']==169
                        and row[way]['serverMarkers'][-1]==169 for way in ('outward','returned')))
    if check=='mixedWorkshop':
        fields=('localPracticeDelta','unrelatedPracticeDelta','classXpDelta','craftWearDelta')
        return all(row[realm]['paidService'] is True
                   and all_true(row[realm]['mastery'],('qualifiedQ2','lowGradeRejected'))
                   and row[realm]['mastery']['gradedInputsBefore']==[1,1,2]
                   and row[realm]['mastery']['gradedInputsAfter']==[1,0,1]
                   and row[realm]['mastery']['q2Outputs']==1
                   and [row[realm]['mastery'][k] for k in fields]==[1,0,0,0]
                   and row[realm]['mastery']['materialInjected'] is False
                   for realm in ('zapdos','moltres'))
    if check=='deferredGatheringWear':
        frost,fern=row['frostpine'],row['stormfern']
        return (all_true(row,('privateCandidate','offOnLoad'))
                and frost['fullInventory']['rejectedByServer'] is True
                and frost['fullInventory']['blockedTimber']==0 and frost['fullInventory']['nodeUnspent'] is True
                and frost['partialAndFullSlotDenialWear']==0 and frost['paidWearPerSuccessfulTimber']==3
                and frost['nativeLeaseExpiryWear']==0 and frost['expiredClaimYield']==0
                and fern['abandonedReservations']==5 and fern['abandonedAcceptedCuts']==10
                and fern['abandoningWorkerWearSpent']==0 and fern['successfulWorkerWearSpent']==3
                and fern['freshWorkerRealHits']==3 and fern['exclusiveActualFiber']==1
                and len(fern['actualExpiryTicks'])==5 and fern['actualExpiryTicks']==sorted(set(fern['actualExpiryTicks']))
                and all_true(fern,('blockedSecondNoWear','noExtensionFromBlockedHit','naturalExpiryNoExtraWear',
                                   'abandonedCutsAndQualityReset','actualDepletionAfterCompletion','noClockInjection')))
    if check=='gatheringPractice':
        p=row['professions']
        return (row.get('privateCandidate') is True and row.get('unlocksTiers') is False
                and row.get('approvedCurve') is False and set(p)=={'Lumberjack','Herbalist','Miner'}
                and p['Lumberjack']['actualHarvestWithPracticeOff']==1 and all(
                    p[k]['successfulHarvests']==attempts and p[k]['practice']==marks
                    and p[k]['persistedOnReconnect'] is True and p[k]['gameplay']['paidService'] is True
                    and p[k]['gameplay']['level']==3 and p[k]['gameplay']['xp']==3
                    for k,attempts,marks in (('Lumberjack',3,2),('Herbalist',3,3),('Miner',4,4))))
    if check=='stormfernLease':
        return (row.get('firstWorkerRealHits')==2 and row.get('freshWorkerRealHits')==3
                and row.get('exclusiveActualFiber')==1 and row.get('abandonedLeaseUntil')>row.get('observedAt')>=0
                and all_true(row,('blockedSecondNoWear','noExtensionFromBlockedHit','naturalExpiryNoExtraWear',
                                  'abandonedCutsAndQualityReset','actualDepletionAfterCompletion',
                                  'classXpAndWorkshopRankUnchanged','noClockInjection')))
    if check=='priestCleanse':
        return (row.get('role')=='Priest' and row.get('realm')=='Articuno' and row.get('level')==1
                and row.get('bondTested') is False and all_true(row,('noVolunteerRejected','wrongDebuffRejectedAndPreserved',
                    'consentingSelfRejected','ambiguousRejected','distinctPriestAllySlownessCleared',
                    'withdrawnAllyNotCleared','cooldownRejected','expiryByNativeTicks','oneShotConsentConsumed',
                    'observedNativeNbt','playerHealthUnchanged','noXpAwarded','disarmed')))
    if check=='hunterAimTalents':
        v=row['damageAndCooldown']
        damage=lambda k:v[k]['before']-v[k]['after']
        return (row.get('cobblemonCombatVerified') is False and row.get('alphaBalanceApproved') is False
                and all_true(row,('privateCandidate','officialCharacterPointsEarned','unchangedProgression','disarmed'))
                and all(3.8<=damage(n)<=4.001 for n in ('off','measured')) and 4.8<=damage('pierced')<=5.001
                and 165<=v['pierced']['cooldownNearStart']<=180 and 135<=v['measured']['cooldownNearStart']<=150
                and 165<=v['missCooldown']<=180 and v['earlyRepeatDenied'] is True)
    if check=='reedglassGangboard':
        m,e=row['mechanics'],row['normalEscape']
        return (m.get('forcedMoves')==0 and m.get('guardianOrRewardUsed') is False and
                all_true(m,('bothEarnedLevel3','originallyOffAndAir','occupancyBlocked','vacancySwitched',
                   'reloadRestoredOffAndDeferredOccupied','automaticVacantRetraction','fiveOriginalAirCellsRestored'))
                and len(row['earned'])==2 and all(a['paidService'] is True and a['level']==3 and a['xp']==3 for a in row['earned'])
                and e.get('teleportsOrCorrections')==0 and e.get('returnJumps')==4
                and all_true(e,('separateDryGallery','olderRoadSeamReached','returnedToRelief','roomAuthorityUnchanged')))
    if check=='mageBurst':
        marks=row['dummyHealth']
        return (row.get('role')=='Mage' and row.get('level')==1 and row.get('stageIIBondVerified') is False
                and all_true(row,('roleAdoptedThroughPlayerMenu','exactBakedLane','blockerOutsideGeometryWitnesses',
                                  'blockerRemoved','earlyRepeatDenied','expiryByServerTicks','playerHealthUnchanged','disarmed'))
                and all(marks[k]==20 for k in ('initial','wrongClass','outOfRange','obstructed','ordinary'))
                and 17.04<=marks['first']<=17.08 and marks['first']==marks['immediate']
                and 14.09<=marks['second']<=14.15)
    if check=='stormcutHandline':
        return (row.get('physicalCorrections')==0 and row['ascent']['verticalRise']==2
                and row['ascent']['realRungContact'] is True and row['descent']['realRungContact'] is True
                and row['leave']['changedOriginalCells']==0
                and all_true(row,('earnedLevel6','initiallyOff','wrongStanceDenied','invalidShapeNoWrites',
                                  'nativeLadderPhysics','deferredRetractionWhileOccupied','retractedWhileClear',
                                  'noProgressNoReward','negativeProbeRestored','dungeonGateUntouched')))
    if check=='stillwingWorkbench':
        return (row.get('treesHarvested')==3 and row.get('timberEarned')==3 and row.get('timberUnspent')==1
                and row.get('paidService') is True and row.get('level')==3 and row.get('xp')==3
                and all_true(row['workbench'],('fullOutputPreservedThreeTimbers','slotReleaseDoesNotReplay',
                    'retryConsumesExactlyTwo','onlyFreeSlotReceivedModel423212','shortStockReplayDenied',
                    'workbenchClassLedgerUnchanged','plainOffhandDenied')))
    return True


def decision(receipt,archive_hash,scope,check):
    if not receipt:
        return 'NO EJECUTADO'
    if (not isinstance(receipt,dict) or receipt.get('schema')!='origins/vanilla-bot-gameplay/1'
            or receipt.get('sourceZipSha256')!=archive_hash or receipt.get('scope')!=scope
            or receipt.get('microsoftAuthenticated') is not False
            or receipt.get('cobblemonLoaded') is not False):
        return 'RECIBO EXCLUIDO'
    if receipt.get('passes') is False:
        return 'FAIL'
    checks=receipt.get('checks')
    if receipt.get('passes') is not True or receipt.get('cleanStop') is not True or not isinstance(checks,dict):
        return 'RECIBO INCOMPLETO'
    if check=='mixedWorkshop':
        row={realm:checks.get(realm+'MixedWorkshop') for realm in ('zapdos','moltres')}
        if not all(isinstance(v,dict) and v for v in row.values()):
            return 'RECIBO INCOMPLETO'
    else:
        row=checks.get(check)
        if not isinstance(row,dict) or not row:
            return 'RECIBO INCOMPLETO'
    try:
        valid=credible(check,row)
    except (KeyError,TypeError,IndexError,AttributeError):
        valid=False
    return 'PASS' if valid else 'RESULTADO INSUFICIENTE'


def report(approved,work,cases,*,results=None):
    rows=['## ORIGINS · pruebas cooperativas exactas','', '| Escenario | Resultado |','|---|---|']
    review=safe_json(approved)
    plans=json.loads(PIN_FILE.read_text())
    edition=review.get('reviewed') if isinstance(review,dict) else None
    sha=review.get('archive_sha256') if isinstance(review,dict) else None
    matched=(edition in plans and plans[edition]['archive_sha256']==sha)
    for case in cases:
        label,scope,key=CASES[case]
        event=safe_json(work/f'origins-coop-{case}-proof.json') if matched else None
        status=decision(event,sha,scope,key)
        if results is not None:
            results[case]=status
        rows.append(f'| {label} | {status} |')
    rows+=['',
           f'Fuente de esta ejecución: `{sha}`.' if matched else
           'Ninguna de las copias revisadas coincidió o llegó a prepararse.',
           'Solo clientes de protocolo en Vanilla aislado. Ni autenticación Microsoft, ni combate Cobblemon, ni calidad gráfica están certificados por estos resultados.']
    return '\n'.join(rows)+'\n'


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('fixture_receipt',type=Path)
    p.add_argument('outcomes',type=Path)
    p.add_argument('--require-pass',action='store_true',help='red if any requested case did not actually pass')
    p.add_argument('cases',choices=CASES,nargs='+')
    a=p.parse_args()
    observed={}
    print(report(a.fixture_receipt,a.outcomes,a.cases,results=observed),end='')
    if a.require_pass and any(status!='PASS' for status in observed.values()):
        raise SystemExit('At least one required private scenario lacks exact passing evidence.')
