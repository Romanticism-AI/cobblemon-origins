"""Fail closed if a historical fast job leaves no actual scoped Vanilla evidence."""
import json
import sys
from pathlib import Path

SOURCE = "865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6"
SCOPES = {
    "hunter": "level-ten-talents-only",
    "frostpine": "frostpine-foraging-walk-only",
    "workshops": "mixed-workshop-only",
    "archive": "archive-walk-to-zapdos-border-only",
    "border-parity": "archive-border-parity-only",
    "meltwater": "frostpine-wet-marker-only",
    "sanctuaries": "all-sanctuary-obstructions-only",
    "priest-l4": "priest-l4-aid-talent-only",
    "alchemist": "advanced-alchemist-only",
    "natural-bite": "frostpine-wet-bite-only",
}


def require(actual, expected, claim):
    if actual != expected or type(actual) is not type(expected):
        raise ValueError(f"{claim}: expected {expected!r}, got {actual!r}")


def flags(record, keys):
    for key in keys.split():
        require(record[key], True, key)


def values(record, expected):
    for key, value in expected.items():
        require(record[key], value, key)


def walk_edges(record, outward, returned):
    require(record["forcedCorrections"], 0, "forced corrections")
    require(record["profileAfter"], record["profileBefore"], "unchanged profile")
    for leg, num in (("outward", outward), ("returned", returned)):
        require(record[leg]["walkedEdges"], num, f"{leg} edges")
        require(record[leg]["serverMarkers"][-1], num, f"{leg} endpoint witness")


def verify(case, doc):
    values(doc, {
        "schema": "origins/vanilla-bot-gameplay/1", "sourceZipSha256": SOURCE,
        "scope": SCOPES[case], "runtime": "vanilla-java-1.21.1",
        "transport": "loopback-disposable-offline", "microsoftAuthenticated": False,
        "cobblemonLoaded": False, "passes": True, "cleanStop": True,
    })
    require(doc["protocolDiagnostics"]["unexpectedPartialReads"], 0, "unexpected reads")
    shutdown = doc["shutdownDiagnostics"]
    if not shutdown:
        raise ValueError("missing native process shutdown")
    for boot in shutdown:
        values(boot, {"stopRequested": True, "code": 0, "signal": None,
                      "deadlineElapsed": False, "allDimensionsSaved": True})
    c = doc["checks"]
    if case == "hunter":
        h = c["levelTenTalent"]
        values(h, {"role": "Hunter", "level": 10, "xp": 45, "branch": "B",
                   "pointsBefore": 8, "pointsAfter": 7, "level2BranchPreserved": "A"})
        flags(h, "replacementDenied replayNoAdditionalCost throughPlayerTrigger persistedOnReconnect")
        require(c["professionTalent"]["paidService"], True, "earned practice")
        require(c["iceglassOptics"]["realMoraineSurveyMilestones"], 3, "real survey milestones")
    elif case == "frostpine":
        f = c["frostpineForagingWalk"]
        walk_edges(f, 169, 169)
        values(f, {"setupTeleport": None, "noOperatorPlacement": True,
                   "returnedWithAuthenticTimber": 1, "woodenAxeUsesRemaining": 9})
        values(f["outlook"], {"positiveNativeHits": 3, "authenticTimber": 1})
    elif case == "workshops":
        for realm in ("zapdos", "moltres"):
            w = c[realm + "MixedWorkshop"]
            require(w["paidService"], True, realm + " earned service")
            values(w["mastery"], {"qualifiedQ2": True, "lowGradeRejected": True,
                                  "gradedInputsBefore": [1, 1, 2], "gradedInputsAfter": [1, 0, 1],
                                  "q2Outputs": 1, "localPracticeDelta": 1, "unrelatedPracticeDelta": 0,
                                  "classXpDelta": 0, "craftWearDelta": 0, "materialInjected": False})
    elif case == "archive":
        walk_edges(c["archiveBorderHike"], 394, 394)
    elif case == "border-parity":
        r = c["archiveBorderParity"]
        require(set(r), {"articuno", "zapdos", "moltres"}, "realm set")
        for move in r.values():
            flags(move, "twoWayDryCrossing ordinaryForwardControl noJump")
            require(move["forcedCorrections"], 0, "forced corrections")
            require(move["profileAfter"], move["profileBefore"], "unchanged profile")
            for leg in ("outward", "returned"):
                flags(move[leg], "serverConfirmedBoundaryBothSides")
                require(len(move[leg]["boundaryWitness"]), 2, "distinct boundary sides")
                require(move[leg]["serverGrounding"], "native-foot-tile-and-OnGround", "exact native grounded border")
    elif case == "meltwater":
        wet, m = c["frostpineMeltwater"], c["frostpineSurfaceMarker"]
        require(len(wet["exactSourceCells"]), 5, "five source-water cells")
        require(wet["dryApproach"]["forcedMoves"], 0, "dry approach corrections")
        flags(wet, "baselineDryVerified offPlacementDenied exactRimFloorAndHeadroomPreserved")
        values(m["cuePacket"], {"name": "bubble_column_up", "count": 2})
        require(len(m["cuePacket"]["origins"]), 2, "two actual bubble origins")
        require(m["realMainHandRodHint"], 1, "rod-only hint")
        flags(m, "paperHintDenied zapdosRodCueAndHintDenied defaultOffSilence disarmedSilence "
                 "exactWaterVerifiedBeforeDuringAndAfter noBobberItemsOrXp")

    elif case == "sanctuaries":
        visits = c["allSanctuaryObstructions"]
        require(len(visits), 3, "all three distinct sanctuary recoveries")
        for v, (realm, role, home) in zip(visits, [
            (1, 3, "Stillwing Sanctuary"), (2, 2, "Stormlee Sanctuary"),
            (3, 4, "Emberwell Sanctuary"),
        ], strict=True):
            values(v, {"realm": realm, "role": role, "home": home, "additionalDeaths": 0})
            flags(v, "controlledObstruction nativeDeath safeArchiveFallback retainedDeathMarker "
                     "originalBindingPreserved blocksRestored automaticHomeReturn markerClearedAfterReturn "
                     "protectionExpiredNaturally persistedOnRejoin")
    elif case == "alchemist":
        report = c["advancedAlchemist"]
        values(report, {"realNaturalRegrowthHarvests": 21, "fiberGrade": 3, "outputByGrade": [2, 1, 1],
                        "completedAlchemistOrders": 4, "completedArtisanOrders": 10,
                        "remainingShearsUses": 6, "materialsInjected": False})
        flags(report, "repairReserve classLedgerUnchangedAfterService persistedOnReconnect")
    elif case == "priest-l4":
        pr = c["priestAidTalent"]
        values(pr, {"packSha256": "4f04c2833c6abde5fe1e2f54a11950e8e09a079c6487b5ba3615b8358da14d38",
                    "earnedLevel": 4, "initialPoints": 3, "spentPerActor": 1,
                    "branches": ["A", "B"], "fixtureCapacityUnchanged": 3, "authenticatedClient": False})
        flags(pr, "firstMoraineSurveyForBoth noConsentRejected ambiguityRejected positiveBranchAResistance "
                  "branchAResistanceExpired branchBNoResistance branchBCooldownRepeatRejected observerUnchanged "
                  "ledgersUnchangedByAid sameRecipientAndObserverAcrossSequentialPriests "
                  "operatorWaypointsAndOrdinaryFallSetup")
        earned = pr["fullServiceForBoth"]
        require(len(earned), 2, "two actors earned their own first service")
        for actor in earned:
            values(actor, {"treesHarvested": 3, "timberEarned": 3, "timberUnspent": 1,
                           "paidService": True, "level": 3, "xp": 3, "remainingTalentPoints": 2,
                           "operatorWaypointPlacement": True, "realWalkingVerified": False})
        for key, low, high in (("baseTicks", 180, 200), ("aTicks", 180, 200), ("bTicks", 130, 150)):
            value = pr[key]
            require(type(value) is int and low <= value <= high, True, key + " native recovery sample")
        require(pr["aTicks"] - pr["bTicks"] >= 30, True, "distinct positive A/B recovery evidence")
    elif case == "natural-bite":
        wet, b = c["frostpineMeltwater"], c["frostpineNaturalBite"]
        require(len(wet["exactSourceCells"]), 5, "exact wet cells")
        require(tuple(b["sourceCell"]) in {tuple(r) for r in wet["exactSourceCells"]}, True,
                "ordinary bobber rests in the exact pocket")
        require(b["wetOwner"]["playerEntityId"], b["wetOwner"]["spawnPacketOwnerEntityId"], "native owner identity")
        flags(b["wetOwner"], "originCommandWitness")
        flags(b, "naturalBiteObserved independentBiteWitness")
        values(b, {"biteTransitionSequence": [True, False], "itemOrXpPayout": False,
                   "itemOrXpEntityPackets": 0, "interceptionInstalled": False, "suppressionVerified": False})
        require(b["elapsedTicksFromCastToBite"] > 0 and b["elapsedGameTicksBiteWindow"] > 0
                and b["elapsedGameTicksExpiryToReel"] >= 1, True, "natural bite and observed expiration")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in SCOPES:
        raise SystemExit("usage: verify_fast_receipt.py CASE FILE")
    case, file = sys.argv[1:]
    try:
        verify(case, json.loads(Path(file).read_text()))
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        raise SystemExit(f"UNVERIFIED {case}: {exc}") from exc
    print(f"Verified actual {SCOPES[case]} receipt on pinned historical Vanilla fixture.")
