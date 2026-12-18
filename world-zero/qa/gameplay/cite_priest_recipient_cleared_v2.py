"""Project one pinned exact private Priest V2 receipt to public-safe evidence."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

RAW = "611b650b3feb302d6983f30460775be78befbf4678789305d8d17b4b6c1121c4"
BASE = "865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6"
PACK = "4f04c2833c6abde5fe1e2f54a11950e8e09a079c6487b5ba3615b8358da14d38"


def require(condition):
    if not condition:
        raise ValueError("unrecognized exact Priest recipient-cleared V2 evidence")


def cite(source):
    require(sha256(source).hexdigest() == RAW)
    doc = json.loads(source)
    require(doc["schema"] == "origins/vanilla-bot-gameplay/1" and doc["sourceZipSha256"] == BASE
            and doc["scope"] == "priest-l4-recipient-cleared-v2-only"
            and doc["runtime"] == "vanilla-java-1.21.1" and doc["transport"] == "loopback-disposable-offline"
            and doc["microsoftAuthenticated"] is False and doc["cobblemonLoaded"] is False
            and doc["passes"] is True and doc["cleanStop"] is True and "error" not in doc)
    [stop] = doc["shutdownDiagnostics"]
    require(stop["code"] == 0 and stop["allDimensionsSaved"] is True
            and stop["stopRequested"] is True and stop["deadlineElapsed"] is False)
    require(doc["protocolDiagnostics"]["unexpectedPartialReads"] == 0)
    final = doc["checks"]["priestRecipientClearedV2"]
    progress = doc["checks"]["priestRecipientClearedProgress"]
    require(final["packSha256"] == PACK and final["earnedLevel"] == 4 and final["branch"] == "A"
            and final["firstMoraineSurvey"] is True and final["nativeRecoveryTicks"] == 199
            and final["fullService"]["paidService"] is True and final["fullService"]["treesHarvested"] == 3
            and final["soleEpochGuardAttested"] is False and final["authenticatedClient"] is False)
    require(all(final[key] is True for key in ("sameProfileRejoined", "nativeClearedConsentDenied",
                "zeroDeniedCooldownAndScratch", "freshOptInHealed", "observerUnchanged", "ledgersUnchanged")))
    require(progress["priorVoluntaryConsent"] == {"ticks": 598, "snapshotMatchesLeave": True,
                "paidServiceVerified": True, "firstMoraineSurvey": True, "earnedLevel": 4, "branch": "A"})
    require(progress["nativeRejoinObserved"] == {"sameProfile": True, "sameCourtStance": True,
                "afterConsent": None, "leaveGameIncrement": 1, "priorEnrollmentSnapshotUnchanged": True})
    require(progress["denial"] == {"noHealOrResistance": True, "absentConsent": True,
                "zeroCooldownAndScratch": True})
    require(progress["freshOptIn"] == {"healed": True, "resistance": True, "observerUnchanged": True})
    # Output stays allowlisted: no actor identities, raw logs, coordinates,
    # position commands or permission to use the fixture outside this scope.
    return {
        "schema": "origins/public-native-evidence/1",
        "scope": "Priest Lv4 aid after native recipient consent clears on reconnect",
        "sourceZipSha256": BASE, "candidateSha256": PACK, "privateReceiptSha256": RAW,
        "runtime": "Vanilla Java 1.21.1", "transport": "disposable loopback bot fixture",
        "microsoftAuthenticated": False, "cobblemonLoaded": False, "soleEpochGuardAttested": False,
        "defaultActivation": False, "commercialReleaseAttested": False, "routeTraversalAttested": False,
        "fixtureOperatorWaypointsAndOrdinaryFallSetup": True,
        "paidServiceAndSurveyEarnedLevel": 4, "branch": "A", "priorConsentTicks": 598,
        "sameNativeProfileRejoined": True, "nativeLeaveCountIncrement": 1,
        "priorEnrollmentSnapshotUnchanged": True, "nativeConsentAbsentAfterRejoin": True,
        "denialNoHealResistanceCooldownOrPrivateScratch": True,
        "freshOptInRestoredNativeHealAndResistance": True, "nativeRecoveryTicksObserved": 199,
        "observerAndProgressionUnchanged": True, "allDimensionsSaved": True,
        "unexpectedPacketReads": 0, "cleanStop": True, "passes": True,
    }


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = json.dumps(cite(args.receipt.read_bytes()), indent=2, sort_keys=True) + "\n"
    with args.output.open("x") as output:
        output.write(result)
