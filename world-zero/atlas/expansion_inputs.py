"""Exact geometry-only overlays for the three-region Field Atlas edition."""
from gzip import decompress
import io
import json
from zipfile import ZipFile

from realm_footprint import owners

FIELDS = (
    ("articuno", "Rimefold Basin", "High mineral trail and lower lee return",
     "9c0edd0cc75534ac9d37682d8f50d740fb839939706a4e647f2f8fcf57800c8f",
     "region/r.-4.-2.mca", "Rimefold-Basin-Proof.json", "oldRegion", "newRegion", 11048, 46869),
    ("zapdos", "Splitreed Backwater", "Dry clay rill through the flood splay and basalt-bank return",
     "275706f612aeaf04b0a8506fb156722c606f6c76dcc0ee56d341dba43aa4c6df",
     "region/r.1.1.mca", "Splitreed-Backwater-Proof.json", "source_region_sha256",
     "candidate_region_sha256", 9636, 57851),
    ("moltres", "Kilnward Fumarole Basin", "Low dry vent trail and high basalt levee",
     "bfbccb13f94b0ab462b0e1385d962322d8c306263d9c450fb7b67bcf5f0cf731",
     "region/r.-3.4.mca", "Kilnward-Fumarole-Proof.json", "sourceRegion", "candidateRegion", 8653, 43885),
)
SLATEWAKE = "7825d02f4e05dd8466178c13f4b245d2b66dd435d766af5621553c3679d8bc0e"
MASK = "6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(paths, mask, read_pin, sha, slatewake=None):
    require(len(paths) == len(FIELDS), "Need exactly three expansion inputs")
    owner, reserve = owners(decompress(read_pin(mask, MASK)))
    overlays, fields = {}, []
    for path, spec in zip(paths, FIELDS):
        realm, name, note, pin, region, proof, old, new, columns, blocks = spec
        with ZipFile(io.BytesIO(read_pin(path, pin))) as z:
            require(z.namelist() == [region, proof], "Unexpected artifact member: " + name)
            raw = z.read(region)
            doc = json.loads(z.read(proof))
        require(sha(raw) == doc[new], "Unexpected candidate region: " + name)
        overlays[region] = (raw, doc[old], blocks)
        if realm == "zapdos":
            paths = [r["foot_profile"] for r in doc["native_feet_stats"]]
            feet = [924, 71, 703]
        else:
            ties_a, ties_b, first, second = doc["paths"]
            paths = [ties_a[:-1] + first + ties_b[-2::-1],
                     ties_b[:-1] + second[::-1] + ties_a[-2::-1]]
            feet = first[len(first)//2]
        require(all(len(row) >= 3 and all(type(v) is int for v in row[:3])
                    for trail in paths for row in trail), "Invalid signed route: " + name)
        fields.append({"name": name, "category": "terrain candidate", "realm": realm,
                       "feet": feet, "paths": [[r[:3] for r in t] for t in paths],
                       "note": note, "newColumns": columns, "archive": pin})
    if slatewake:
        region = FIELDS[0][4]
        with ZipFile(io.BytesIO(read_pin(slatewake, SLATEWAKE))) as z:
            require(z.namelist() == [region, "Slatewake-Basin-Proof.json"], "Unexpected Slatewake artifact")
            raw = z.read(region)
            doc = json.loads(z.read("Slatewake-Basin-Proof.json"))
        rimefold, base, blocks = overlays[region]
        require(doc["sourceZip"] == FIELDS[0][3] and doc["sourceRegion"] == sha(rimefold)
                and doc["candidateRegion"] == sha(raw) and doc["oldColumnsChanged"] == 0,
                "Slatewake must extend the exact original Rimefold region")
        overlays[region] = (raw, base, blocks+doc["newBlocks"])
        a, b, low, high = doc["paths"]
        trails = [a[:-1]+low+b[-2::-1], b[:-1]+high[::-1]+a[-2::-1]]
        require([len(t)-1 for t in trails] == [463, 635], "Unexpected Slatewake trail lengths")
        fields.append({"name":"Slatewake Basin", "category":"terrain candidate", "realm":"articuno",
                       "feet":doc["surveyWatch"]["doorways"][1], "paths":trails,
                       "note":"Low meltwater shore and the ridge through Driftglass Watch",
                       "newColumns":doc["newColumns"], "archive":SLATEWAKE})
    return overlays, fields, owner, reserve


def counts(columns, masks, reserve):
    totals = {name: 0 for name in reserve}
    totals["neutral"] = 0
    for x, z in columns:
        owner = "neutral"
        for name, rows in masks.get((x//16, z//16), {}).items():
            if rows[z%16] & (1 << (x%16)):
                owner = name
                break
        totals[owner] += 1
    require(all(0 < totals[r] <= n for r, n in reserve.items()), "Invalid measured footprint")
    return totals
