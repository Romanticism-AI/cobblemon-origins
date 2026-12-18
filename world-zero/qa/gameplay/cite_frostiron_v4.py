"""Project the exact successful Frostiron V4 receipt to an allowlisted citation."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

RAW = "d45f85932fc5d6e1981e21eefe5c5564c9e71b6cc1610dc91d6dcc7fe28a1124"
BASE = "865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6"
PACK = "ea7d4a59dacced590b1986d425e0877d08bfbfe56d500026d87378c6be6cbeb4"
DENIALS = ("replayDenied", "wrongVenueDenied", "reserveDenied", "shortGradeDenied",
           "ordinaryMaintenancePrioritized", "healthyDenied")
COUNTS = {"earnedOresBeforeRecovery": 6, "ordinarySmeltsBeforeRecovery": 3,
          "ordinaryOneWorldToss": 3, "authenticQ2Spent": 2,
          "remainingVerifiedTimber": 2, "newOwnedOres": 2}
REJOIN = ("persistentPaidOwner", "persistentAxeReserve", "persistentNewOre", "gatesOff")


def require(condition):
    if not condition:
        raise ValueError("missing or mismatched exact Frostiron V4 native evidence")


def cite(raw):
    require(sha256(raw).hexdigest() == RAW)
    doc = json.loads(raw)
    require(doc["schema"] == "origins/vanilla-bot-gameplay/1" and
            doc["sourceZipSha256"] == BASE and doc["scope"] == "frostiron-recovery-only" and
            doc["runtime"] == "vanilla-java-1.21.1" and
            doc["transport"] == "loopback-disposable-offline" and
            doc["passes"] is True and doc["cleanStop"] is True and
            doc["microsoftAuthenticated"] is False and doc["cobblemonLoaded"] is False)
    [stop] = doc["shutdownDiagnostics"]
    require(stop["stopRequested"] is True and stop["code"] == 0 and
            stop["allDimensionsSaved"] is True and stop["deadlineElapsed"] is False)
    require(doc["protocolDiagnostics"]["unexpectedPartialReads"] == 0)
    recovery = doc["checks"]["frostironRecovery"]
    require(all(recovery[key] == value for key, value in COUNTS.items()) and
            recovery["recoveryWear"] == [0, 6, 3, 0])
    require(all(recovery[key] is True for key in
                (*DENIALS, "unchangedProgression", "noStarterStockInjection",
                 "explicitOperatorWaypointSetup")))
    require(all(recovery["rejoin"][key] is True for key in REJOIN))
    before, after = (recovery[key] for key in ("exactEscrowBefore", "exactEscrowAfter"))
    require(before == after and before["units"] == COUNTS["ordinaryOneWorldToss"] and
            bool(before["entityUuid"]) and all(before[key] is True for key in
                ("passiveWitnessNoPickup", "claimantOutsidePickup", "notDestroyedOrSold")))
    return {
        "schema": "origins/public-native-evidence/1", "scope": "Hangingwater Frostiron V4 emergency recovery",
        "sourceZipSha256": BASE, "candidateSha256": PACK, "privateReceiptSha256": RAW,
        "runtime": "Vanilla Java 1.21.1", "transport": "disposable loopback bot fixture",
        "microsoftAuthenticated": False, "cobblemonLoaded": False, "defaultActivation": False,
        "commercialReleaseAttested": False, "hardCrashAtomicityAttested": False,
        "routeTraversalAttested": False, "operatorFixtureWaypointsUsed": True,
        "stockInjected": False, "counts": {key: recovery[key] for key in COUNTS},
        "worldStackRetainedWithoutPickup": True, "recoveryWear": recovery["recoveryWear"],
        "witnessedDenials": {key: recovery[key] for key in DENIALS},
        "rejoin": {key: recovery["rejoin"][key] for key in REJOIN},
        "unchangedProgression": True, "allDimensionsSaved": True, "unexpectedPacketReads": 0,
        "cleanStop": True, "passes": True,
    }


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = json.dumps(cite(args.receipt.read_bytes()), sort_keys=True, indent=2) + "\n"
    with args.output.open("x") as output:
        output.write(result)
