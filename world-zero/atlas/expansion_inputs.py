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
GUSTBREAK = "60f38273fcc9d7d8a76c3ae754f650634a8063b69fc21ca2b768488bc378d7d1"
GUSTBREAK_REGION = "7b8c0e5a19a17929f087ffee0e38fb4bf10ac44a06a2ddd0fcb4367d0b3963f9"
GUSTBREAK_BEFORE = "4bd9323913eafc0b062cb7ab232bde3386571e61cdd21c1759ace7048d72362a"
OUTWASH = "72b819f9e4a274559aef514a3a07af9ca3bebb96217d6b075b01703e2bc9684d"
OUTWASH_BEFORE = "2f2f31ef1864fe90c290a56e0a03af61a9947613b5f1d43d12372566e99f0126"
OUTWASH_AFTER = "7e961589b186d4d9999cd3df71fbccd8b188f32734f0524e8145a79e438bb44f"
LEEGRASS = "1223536f3ff033cbe6f3b4cd509b615680cd8ab7242bc5a68aa87c132e668a38"
LEEGRASS_BEFORE = "bc8a1b4439dc84ca9daab6dcf3a13f16051bb0f229bb8252a8b7dfeb9c5cfb68"
LEEGRASS_AFTER = "6f06b0b85a416151e74441c602765621a6782168db459ad493959773c0efc9a9"
KETTLECUT = "b7bf709e22f0323e7d03a7f8aed18362f05cc45f17beea6330d7e1831b60992f"
KETTLECUT_BEFORE = "beea43b5c825021ae99fc33ee442170150b6e71b1b919b0ffdac224a787b9b8d"
KETTLECUT_AFTER = "3b63b434bbc971efdc632f921177fb8ed46dc02b8b0cc443f3cad1e7ca90efbe"
SLAGVEIL = "6156819c23d83212155da9653a96649bf76ac8ed785b82f8297fbe9129daf34f"
SLAGVEIL_BASE = "2c0826cc3acdbebb8b9313bec5d7fa79443935b4ee85d18fe5bbdc567747a4c2"
SLAGVEIL_BEFORE = "273dbf8ab5e35e676043e44a483eb0adbf2602a478c42c4fab113aa4136a9c02"
SLAGVEIL_AFTER = "23a68370f082c8b1739b2a4ea0e2b77330ab2b39d013e2c364194aac58fde49b"
RAINWAKE = "54ed363b7de42e0a3f402229bce608292a0ba8225a6b45e22f3846a47e6cb2cc"
RAINWAKE_BASE = "dcc93f931673ec3a8b7ffc962b7d5f084faa3ffcd5d0b6fdd1073594037496f7"
RAINWAKE_BEFORE = "d70e7bf66621eed1e12b3a590981d69a451d2b9f4fecec4bc01060fb7786acfc"
RAINWAKE_AFTER = "03670914fa08d6925c96308a75b5b24e889712522c2a664e5aec5a91cf0c332d"
WINNOW = "e6e02ae3d3131e2945f4090d758869129864cb9e9a1935d4347fd7b923bf553b"
WINNOW_BEFORE = "a30e67e6f2a0fbdfdd0eacfd3d59fdaab36e2801ce9148e6aa84cdbb9b507b26"
WINNOW_AFTER = "6c87c59c07cba03d37febba0b3e7c5104bac99472c3bccb768ba11d068d08154"
FIREDRAIN = "3d9863328fb0aa4b98232b4b413224c65b169c84c623c6a92e241e083b5506dc"
FIREDRAIN_BEFORE = "7e961589b186d4d9999cd3df71fbccd8b188f32734f0524e8145a79e438bb44f"
FIREDRAIN_AFTER = "1dc9ff2bbfe4da269e682a779cf8e3837d71388bda016cf64ec31adbc8b4569c"
FIREDRAIN_BASE = "2ec22758b8b70df80a54c7b7806f9c91698282fa7b2c17ae6da9ac13c97ec25d"
MASK = "6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(paths, mask, read_pin, sha, slatewake=None, gustbreak=None, outwash=None, leegrass=None, kettlecut=None, slagveil=None, rainwake=None, firedrain=None, winnow=None):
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
    if gustbreak:
        region = "region/r.4.-2.mca"
        with ZipFile(io.BytesIO(read_pin(gustbreak, GUSTBREAK))) as z:
            require(z.namelist() == ["Gustbreak-Moor-Proof.json",region], "Unexpected Gustbreak artifact")
            raw = z.read(region)
            doc = json.loads(z.read("Gustbreak-Moor-Proof.json"))
        require(doc["sourceRegion"] == GUSTBREAK_BEFORE and doc["candidateRegion"] == GUSTBREAK_REGION
                and sha(raw) == GUSTBREAK_REGION and doc["oldColumnsChanged"] == 0
                and doc["separateSplitreed"] == FIELDS[1][3] and region not in overlays,
                "Gustbreak must keep its own original region, separate from Splitreed")
        overlays[region] = (raw, GUSTBREAK_BEFORE, doc["newBlocks"])
        a,b,upper,lower = doc["routePoints"]
        trails = [a[:-1]+upper+b[-2::-1], b[:-1]+lower[::-1]+a[-2::-1]]
        require([len(t)-1 for t in trails] == [505, 407], "Unexpected Gustbreak trail lengths")
        fields.append({"name":"Gustbreak Moor", "category":"terrain candidate", "realm":"zapdos",
                       "feet":doc["splitGaugeEyeStance"], "paths":trails,
                       "note":"High basalt wind ribs and low dry tuff cleft; Split Gauge",
                       "newColumns":doc["newColumns"], "archive":GUSTBREAK})
    if outwash:
        region="region/r.-2.1.mca"
        with ZipFile(io.BytesIO(read_pin(outwash,OUTWASH))) as z:
            require(z.namelist()==[region,"Cistern-Outwash-Proof.json"],"Unexpected Outwash artifact")
            raw=z.read(region)
            doc=json.loads(z.read("Cistern-Outwash-Proof.json"))
        require(doc["sourceRegion"]==OUTWASH_BEFORE and doc["candidateRegion"]==OUTWASH_AFTER
                and sha(raw)==OUTWASH_AFTER and doc["existingColumnsChanged"]==0 and region not in overlays,
                "Cistern Outwash must preserve the original Emberwell region")
        overlays[region]=(raw,OUTWASH_BEFORE,doc["newBlocks"])
        a,b,low,rim=doc["trails"]
        trails=[a[:-1]+low+b[-2::-1],b[:-1]+rim[::-1]+a[-2::-1]]
        require([len(t)-1 for t in trails]==[299,503],"Unexpected Cistern Outwash trail lengths")
        fields.append({"name":"Cistern Outwash","category":"terrain candidate","realm":"moltres",
                       "feet":[-866,87,757],"paths":trails,"newColumns":doc["columnsAdded"],"archive":OUTWASH,
                       "note":"Dry overflow basin and high basalt rim around Split Weir"})
    if leegrass:
        region="region/r.1.0.mca"
        with ZipFile(io.BytesIO(read_pin(leegrass,LEEGRASS))) as z:
            require(z.namelist()==[region,"Leegrass-Common-Proof.json"],"Unexpected Leegrass artifact")
            raw=z.read(region)
            doc=json.loads(z.read("Leegrass-Common-Proof.json"))
        require(doc["sourceRegion"]==LEEGRASS_BEFORE and doc["candidateRegion"]==LEEGRASS_AFTER
                and sha(raw)==LEEGRASS_AFTER and doc["originalColumnsChanged"]==0
                and doc["replacesRushwater"] is False and region not in overlays,
                "Leegrass must preserve the original Stormlee region and not replace Rushwater")
        overlays[region]=(raw,LEEGRASS_BEFORE,doc["newBlocks"])
        a,b,low,high=doc["trialRoutes"]
        require([len(t)-1 for t in (a,b,low,high)]==[21,23,147,227] and
                a[-1]==low[0]==high[0] and b[-1]==low[-1]==high[-1],
                "Unexpected Leegrass ties and trail lengths")
        trails=[a[:-1]+low+b[-2::-1], b[:-1]+high[::-1]+a[-2::-1]]
        fields.append({"name":"Leegrass Common","category":"terrain candidate","realm":"zapdos",
                       "feet":doc["landmarkFeet"],"paths":trails,
                       "newColumns":doc["savedNewColumns"],"archive":LEEGRASS,
                       "note":"Earlier Stormlee branch: sheltered moss trail or windswept ridge beside Lee Loom. No active hunt shown."})
    if kettlecut:
        region="region/r.-4.-3.mca"
        with ZipFile(io.BytesIO(read_pin(kettlecut,KETTLECUT))) as z:
            require(z.namelist()==[region,"Kettlecut-Reach-Proof.json"],"Unexpected Kettlecut artifact")
            raw=z.read(region)
            doc=json.loads(z.read("Kettlecut-Reach-Proof.json"))
        require(doc["sourceRegion"]==KETTLECUT_BEFORE and doc["candidateRegion"]==KETTLECUT_AFTER
                and sha(raw)==KETTLECUT_AFTER and doc["previousOccupiedColumnsChanged"]==0
                and doc["oldProgressionPreserved"] and region not in overlays
                and sha(overlays[doc["neverReplacesRegion"]][0]) == doc["compatibleSeparateSlatewakeRegion"],
                "Kettlecut must preserve the older Hangingwater path and exact Slatewake")
        overlays[region]=(raw,KETTLECUT_BEFORE,sum(doc["dryMaterials"].values()))
        a,b,low,high=doc["trails"]
        h1,h2=doc["oldConnectorRoutes"]
        require([len(t)-1 for t in (a,b,low,high,h1,h2)]==[26,21,219,287,22,19] and
                a[-1]==low[0]==high[0] and b[-1]==low[-1]==high[-1] and
                h1[-1]==a[0] and h2[-1]==b[0], "Unexpected Kettlecut trail and old connections")
        tails=h2[:-1]+b
        lead=h1[:-1]+a
        trails=[lead[:-1]+low+tails[-2::-1],tails[:-1]+high[::-1]+lead[-2::-1]]
        fields.append({"name":"Kettlecut Reach","category":"terrain candidate","realm":"articuno",
                       "feet":doc["restorationRelic"]["drySpurFromLowerTrail"][-1],"paths":trails,
                       "newColumns":doc["newColumns"],"archive":KETTLECUT,
                       "note":"Optional glacial channel and snowy calcite rim between Moraine Intake and Iceglass Relay. Runoff Gauge on the low route."})
    if slagveil:
        region="region/r.-2.4.mca"
        with ZipFile(io.BytesIO(read_pin(slagveil,SLAGVEIL))) as z:
            require(z.namelist()==[region,"Slagveil-Ravine-Proof.json"],"Unexpected Slagveil artifact")
            raw=z.read(region)
            doc=json.loads(z.read("Slagveil-Ravine-Proof.json"))
        require(doc["source"]==SLAGVEIL_BASE and doc["sourceRegion"]==SLAGVEIL_BEFORE
                and doc["candidateRegion"]==SLAGVEIL_AFTER and sha(raw)==SLAGVEIL_AFTER
                and not doc["runtimeEdited"] and doc["priorColumnsChanged"]==0 and region not in overlays,
                "Slagveil must preserve exact Cistern, Kilnward and older routes")
        overlays[region]=(raw,SLAGVEIL_BEFORE,doc["nativeAddedBlocks"])
        a,b,low,high=doc["trails"]
        require([len(t)-1 for t in (a,b,low,high)]==[62,57,151,349] and
                a[-1]==low[0]==high[0] and b[-1]==low[-1]==high[-1],
                "Unexpected Slagveil trail ties")
        trails=[a[:-1]+low+b[-2::-1],b[:-1]+high[::-1]+a[-2::-1]]
        fields.append({"name":"Slagveil Ravine","category":"terrain candidate","realm":"moltres",
                       "feet":doc["sightlines"]["low prospect"]["feet"],"paths":trails,
                       "newColumns":doc["authoredColumns"],"archive":SLAGVEIL,
                       "note":"Late Moltres side trail near Blackglass–Ashen Crown. Sheltered prospect in the ash bed or the longer exposed obsidian rim."})
    if rainwake:
        region="region/r.4.-1.mca"
        with ZipFile(io.BytesIO(read_pin(rainwake,RAINWAKE))) as z:
            require(z.namelist()==[region,"Rainwake-Scarp-Proof.json"],"Unexpected Rainwake artifact")
            raw=z.read(region)
            doc=json.loads(z.read("Rainwake-Scarp-Proof.json"))
        neighbors=doc["untouchedNeighborRegions"]
        require(doc["sourceArchive"]==RAINWAKE_BASE and doc["sourceRegion"]==RAINWAKE_BEFORE
                and doc["candidateRegion"]==RAINWAKE_AFTER and sha(raw)==RAINWAKE_AFTER
                and not doc["runtimeEdited"] and doc["oldColumnsChanged"]==0 and region not in overlays
                and len(neighbors)==3 and all(r in overlays and sha(overlays[r][0])==k for r,k in neighbors.items()),
                "Rainwake must retain all three earlier Zapdos originals")
        overlays[region]=(raw,RAINWAKE_BEFORE,doc["newBlocks"])
        a,b,low,high=doc["trails"]
        require([len(t)-1 for t in (a,b,low,high)]==[28,32,140,262] and
                a[-1]==low[0]==high[0] and b[-1]==low[-1]==high[-1],
                "Unexpected Rainwake trail lengths or old toes")
        trails=[a[:-1]+low+b[-2::-1],b[:-1]+high[::-1]+a[-2::-1]]
        fields.append({"name":"Rainwake Scarp","category":"terrain candidate","realm":"zapdos",
                       "feet":doc["eyeWitnesses"]["rim gauge"]["feet"],"paths":trails,
                       "newColumns":doc["columnsAdded"],"archive":RAINWAKE,
                       "note":"Late Zapdos branch between Fulgar Runworks and Thunderhead Array: sheltered moss swale or exposed ring of basalt above Rainwake Gauge."})
    if firedrain:
        region="region/r.-2.1.mca"
        with ZipFile(io.BytesIO(read_pin(firedrain,FIREDRAIN))) as z:
            require(z.namelist()==[region,"Firedrain-Saddle-Proof.json"],
                    "Unexpected rooted Firedrain members")
            raw=z.read(region)
            doc=json.loads(z.read("Firedrain-Saddle-Proof.json"))
        original,base,counts=overlays[region]
        require(doc["source"]==FIREDRAIN_BASE and sha(original)==FIREDRAIN_BEFORE
                and doc["sourceRegion"]==FIREDRAIN_BEFORE and sha(raw)==FIREDRAIN_AFTER
                and doc["candidateRegion"]==FIREDRAIN_AFTER and
                doc["oldOccupiedColumnsChanged"]==0 and not doc["worldRuntimeOrNodesAdded"] and
                not doc["deploy"], "Firedrain must be an addition to the original Outwash")
        a,b,low,high=doc["treads"]
        require(doc["newColumns"]==2861 and doc["newBlocks"]==52275 and
                [len(t)-1 for t in (a,b,low,high)]==[22,7,79,145] and
                a[-1]==low[0]==high[0] and b[-1]==low[-1]==high[-1] and
                doc["oldContacts"]==[a[0],b[0]] and
                doc["existingRoadSteps"]==[12,18,58] and doc["circuitEdges"]==[138,204],
                "Firedrain links and old Ashford road witness changed")
        overlays[region]=(raw,base,counts+doc["newBlocks"])
        trails=[a[:-1]+low+b[-2::-1],b[:-1]+high[::-1]+a[-2::-1]]
        fields.append({"name":"Firedrain Saddle","category":"terrain candidate","realm":"moltres",
                       "feet":doc["cameras"]["welded-ash-lee"]["feet"],"paths":trails,
                       "newColumns":2861,"archive":FIREDRAIN,"retainsRegion":FIREDRAIN_BEFORE,
                       "note":"Ashford detour: rooted basalt on a high fractured rim over a dry ash wash. Both lines reach old road ties. Including 30 unplotted old road steps, the full routes are 138 and 204 steps."})
    if winnow:
        region="region/r.-3.-2.mca"
        with ZipFile(io.BytesIO(read_pin(winnow,WINNOW))) as z:
            require(z.namelist()==[region,"Winnow-Hollow-Proof.json"],"Unexpected Winnow archive")
            raw=z.read(region)
            doc=json.loads(z.read("Winnow-Hollow-Proof.json"))
        require(doc["source"]==FIREDRAIN_BASE and doc["sourceRegion"]==WINNOW_BEFORE and
                doc["candidateRegion"]==WINNOW_AFTER and sha(raw)==WINNOW_AFTER and region not in overlays and
                doc["oldOccupiedColumnsChanged"]==0 and not doc["worldRuntimeOrNodesAdded"] and
                not doc["deploy"],"Unexpected Winnow replacement/progression change")
        a,b,low,high=doc["treads"]
        require(doc["newColumns"]==3620 and doc["newBlocks"]==69254 and
                [len(t)-1 for t in (a,b,low,high)]==[15,17,90,168] and
                a[-1]==low[0]==high[0] and b[-1]==low[-1]==high[-1] and
                doc["oldContacts"]==[a[0],b[0]] and doc["existingRoadSteps"]==[36,35,31] and
                doc["circuitEdges"]==[193,271],"Winnow old contacts or lengths differ")
        overlays[region]=(raw,WINNOW_BEFORE,doc["newBlocks"])
        trails=[a[:-1]+low+b[-2::-1],b[:-1]+high[::-1]+a[-2::-1]]
        fields.append({"name":"Winnow Hollow","category":"terrain candidate","realm":"articuno",
                       "feet":doc["cameras"]["shadow-of-the-berm"]["feet"],"paths":trails,
                       "newColumns":3620,"archive":WINNOW,
                       "note":"Moraine side recess with a rooted melt-scour shelter and snowy high shoulder. Local paths exclude 71 old road connector steps; the full low/high alternatives are 193 and 271 steps."})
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
