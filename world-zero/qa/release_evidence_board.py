"""Generate a scoped release evidence board; not a release or promotion gate."""
from argparse import ArgumentParser
from hashlib import file_digest, sha256
from pathlib import Path
from types import MappingProxyType
import json

REVIEWED_SIX = "55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453"
HOSTED = "865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6"
PINS = MappingProxyType({
    "terrain-geometry": MappingProxyType({
        "receipt": "ec908ec9f9b3750768a5bf74887411ec7e7e93904fd88b8235f689bb38acd3db",
        "terrain": "379b0f35761fc92763a9fd98a094c8759ba29c0dee1056cd92b2fc7e268eb13d",
    }),
    "vanilla-traversal": MappingProxyType({
        "receipt": "36f26c116459cc53153b75dcdfe7e15f52e9a41790e61d7a2719700f8bcc19a5",
        "source": REVIEWED_SIX,
        "terrain": "c8b93c5202f5ff5a49c4664ebb572edc689207584079854a6c00b37fb973498d",
    }),
    "vanilla-combat": MappingProxyType({
        "receipt": "52b9c18a041e2f5488698892694e84e226ef6eb1c5b70b16c9ef6862340a70b4",
        "source": HOSTED,
        "pack": "4f5d7bf86260366d0a5cf799e5478bbba193fb65c46c68a13fc3c782d417674d",
    }),
    "vanilla-profession": MappingProxyType({
        "receipt": "24fe2ce31227171d0e4a55c5f1ca89bfbf9241c6d2695d007dd4c3185d07b197",
        "source": HOSTED,
        "wet": "a73dbeac51acbd04810eda49860e1a80cc31a76b2fec14563864d053630721aa",
        "pack": "46d063a3f889951b1a2a01eef34773ba441fc2ab37a7525b1baaa12d81c24b18",
    }),
    "fabric-boot": MappingProxyType({
        "receipt": "eb00b9008d1c5429bb6aac8911e09e31b16ac3d291b73062ac5d14aee61930e2",
        "source": REVIEWED_SIX,
    }),
})
UNVERIFIED = MappingProxyType({
    "authenticated-fabric-battle": "No attested authenticated player battle in the selected evidence.",
    "visual-client-signoff": "No real graphical client quality or user signoff in the selected evidence.",
    "release-signoff": "No approval or full-alpha readiness decision can be generated from scoped receipts.",
})


def need(condition, why):
    if not condition:
        raise ValueError(why)


def same(have, expected, key):
    need(type(have) is type(expected) and have == expected, "unverified or mixed " + key)


def object_pairs(pairs):
    out = {}
    for key, value in pairs:
        need(key not in out, "duplicate JSON key " + key)
        out[key] = value
    return out


def strict_json(data):
    def refuse(token):
        raise ValueError("non-finite JSON value " + token)
    return json.loads(data, object_pairs_hook=object_pairs, parse_constant=refuse)


def read_receipt(file, digest):
    need(file.is_file() and not file.is_symlink() and file.stat().st_size <= 256_000,
         "missing or oversized regular receipt")
    raw = file.read_bytes()
    need(sha256(raw).hexdigest() == digest, "unreviewed receipt digest")
    return strict_json(raw)


def check_artifact(file, digest):
    need(file.is_file() and not file.is_symlink(), "missing regular artifact")
    with file.open("rb") as inp:
        need(file_digest(inp, "sha256").hexdigest() == digest, "unreviewed artifact digest")


def verify_vanilla(receipt, scope, source):
    for key, expected in {
        "schema": "origins/vanilla-bot-gameplay/1",
        "sourceZipSha256": source,
        "scope": scope,
        "runtime": "vanilla-java-1.21.1",
        "transport": "loopback-disposable-offline",
        "microsoftAuthenticated": False,
        "cobblemonLoaded": False,
        "passes": True,
        "cleanStop": True,
    }.items():
        same(receipt.get(key), expected, key)


def observe(stage, data):
    """Secondary semantic checks on the already digest-pinned receipt."""
    if stage == "terrain-geometry":
        same(data["archive"], PINS[stage]["terrain"], "geometry artifact")
        same(data["base"], "fd095768747ab27f5d3d03ed908acb0aee3e1be496d3d274ee9541fe72aadf9a",
             "geometry source")
        same(data["runtimeIncluded"], False, "runtimeIncluded")
        same(data["gameplayVerified"], False, "gameplayVerified")
        same(data["unchangedRegions"], 41, "unchangedRegions")
        return "Seven Fields archive geometry only", {
            "unchanged_regions": data["unchangedRegions"], "saved_columns": data["savedColumns"],
            "chunks": data["chunks"],
        }
    if stage == "vanilla-traversal":
        verify_vanilla(data, "cistern-split-spillway-only", REVIEWED_SIX)
        same(data["terrainCandidateZipSha256"], PINS[stage]["terrain"], "traversal terrain")
        same(data["changedRegion"], "region/r.-2.1.mca", "traversal region")
        row = data["checks"]["splitSpillway"]
        same(row["forcedCorrections"], 0, "forcedCorrections")
        same(row["entryGatesDisarmed"], True, "entryGatesDisarmed")
        pairs = tuple(row[side]["walkedEdges"] for side in ("outward", "returned"))
        same(pairs, (27, 27), "two witnessed walk distances")
        return "Split Spillway round trip; operator setup before walking", {
            "outbound_edges": pairs[0], "return_edges": pairs[1], "forced_corrections": 0,
        }
    if stage == "vanilla-combat":
        verify_vanilla(data, "talent-triad-only", HOSTED)
        row = data["checks"]["talentTriad"]
        same(row["nativeClassIds"], [1, 3, 4], "Triad roles")
        same(row["samePowerDifferentScope"], True, "cross-class impact")
        same(row["separateGates"], True, "private Triad gates")
        for key in ("hunterNearDenied", "mageFarDenied"):
            same(row[key]["healthBefore"], row[key]["healthAfter"], "cross-range denial")
        return "Frostpine Triad in plain Vanilla; not a Pokémon battle", {
            "tested_class_paths": len(row["nativeClassIds"]), "cross_range_denials": 2,
            "base_warrior_guard_ticks": row["baseGuard"]["duration"],
            "branch_warrior_guard_ticks": row["bracedGuard"]["duration"],
        }
    if stage == "vanilla-profession":
        verify_vanilla(data, "shore-cook-practice-only", HOSTED)
        row = data["checks"]["shorePith"]
        same(row["cakesIssued"], 4, "Cake count")
        same(row["authenticPithSpent"], 8, "Pith count")
        same(row["fullAndEmptyPracticePreserved"], True, "refused transactions")
        same(row["practicePersistedOnReconnect"], True, "reconnect")
        return "Private Shore Cook; authentic Pith, not a Fishing catch", {
            "cakes_issued": row["cakesIssued"], "pith_spent": row["authenticPithSpent"],
        }
    if stage == "fabric-boot":
        same(data["sourceZipSha256"], REVIEWED_SIX, "Fabric source")
        same(data["schema"], "origins/private-six-fields-fabric-sealed/1", "Fabric sealed schema")
        same(data["runtime"],
             "Minecraft 1.21.1 / Fabric Loader 0.20.1 / Fabric API 0.116.19+1.21.1 / Cobblemon 1.8.4",
             "Fabric version")
        for field in ("authenticatedLoginVerified","gameplayVerified","wildActions","publicDeployment"):
            same(data[field], False, field)
        same(data["joinedPlayers"], 0, "joinedPlayers")
        same(len(data["rounds"]), 1, "sealed rounds")
        for row in data["rounds"]:
            same(row["cleanExit"], True, "clean Fabric exit")
            same(row["allDimensionsSaved"], True, "clean Fabric save")
            same(row["enrolledClients"], 0, "Fabric clients")
        return "Sealed Fabric/Cobblemon boot only; no registered gameplay claim", {
            "clean_rounds": len(data["rounds"]), "joined_players": data["joinedPlayers"],
        }
    raise ValueError("unknown evidence stage")


def generate(inputs, directory, required=None):
    if isinstance(required,str) and required in UNVERIFIED:
        raise ValueError("required stage is unverified: " + str(required))
    need(required is None or required in PINS, "unknown required stage")
    need(isinstance(inputs,dict) and set(inputs) == set(PINS), "missing/unknown stage or supplied signoff")
    rows = {}
    for stage, pins in PINS.items():
        local = inputs[stage]
        need(isinstance(local,dict) and set(local) == set(pins), "missing or unknown artifact: " + stage)
        paths = {}
        for key, value in local.items():
            need(isinstance(value,str) and bool(value), "invalid artifact path")
            file = Path(value)
            need(not file.is_absolute() and ".." not in file.parts, "only relative input paths allowed")
            paths[key] = directory / file
        receipt = read_receipt(paths["receipt"], pins["receipt"])
        label, counts = observe(stage, receipt)
        for key, digest in pins.items():
            if key != "receipt":
                check_artifact(paths[key], digest)
        rows[stage] = {"status":"verified_scoped","label":label,"witness_counts":counts,"sha256":dict(pins)}
    rows.update({stage:{"status":"unverified","reason":note} for stage,note in UNVERIFIED.items()})
    return {"schema":"origins/scoped-release-evidence-board/1","evidence":rows,
            "counts":{"scoped_checks":len(PINS),"unverified_checks":len(UNVERIFIED)},
            "release_approved":False,"release_readiness":"not_attested"}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--require-stage")
    a = parser.parse_args()
    try:
        if a.inputs.stat().st_size > 24_000:
            raise ValueError("oversized input manifest")
        result = generate(strict_json(a.inputs.read_bytes()), a.inputs.parent, a.require_stage)
        with a.output.open("x",encoding="utf-8") as out:
            json.dump(result,out,sort_keys=True,indent=2)
            out.write("\n")
    except (ValueError, TypeError, KeyError, OSError) as e:
        parser.exit(1,f"release board refused: {e}\n")


if __name__ == "__main__":
    main()
