"""Verify exact four native population footprints in the composed late-map candidate, not approval."""
from argparse import ArgumentParser
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json
from audit_counterpart_habitats import AIR, chunk_payload, parse_chunk

ARCHIVE = "bdadaf55ef4df4ccda0394f892fd7f2b82d9dbc2249dd99318164fbd741c1a6c"
REGIONS = {
    "F059": "e8b9614f9714a8f75a8277af67d76d8c9942c3bff6c72a2141bb69b24bd7c5fd",
    "F028": "3eb6d0b893e9ef471bb2fe505443f0c9c82207d1cfe90e433303e8002259fa7f",
    "F078": "aa06fe18b298504d4aabd978ddf9fe9c0747ad04aa2626afff55b34810c95d85",
    "F008": "70e8ee0834e7dd4ee1f49b6f2093bb2ea8853a681d53cc0abcb03bf12b122ae9",
}

def audit(archive):
    if sha256(archive.read_bytes()).hexdigest() != ARCHIVE:
        raise ValueError("wrong composed late-map archive")
    source = Path(__file__).resolve().parents[1] / "qa/evidence"
    rows = []
    with ZipFile(archive) as z:
        if len(z.namelist()) != len(set(z.namelist())):
            raise ValueError("duplicate archive member")
        @lru_cache(maxsize=8)
        def region(rx, rz):
            return z.read(f"region/r.{rx}.{rz}.mca")
        @lru_cache(maxsize=16)
        def chunk(cx, cz):
            return parse_chunk(chunk_payload(region(cx//32, cz//32), cx, cz), cx, cz)
        def actual(x,y,z0):
            return chunk(x//16,z0//16).get((x%16,y,z0%16),AIR)
        for family, name, key, pins in (
            ("F059","Rushwater","signedRushwaterExactHabitat","exactPins"),
            ("F028","Frostpine","geometry",None),
            ("F078","Ember","geometry","pins"),
            ("F008","Icewash","geometry","pins"),
        ):
            d=json.loads((source/f"{name}-Signed-Population-Offline.json").read_text())[key]
            if pins:
                treads=d[pins]
            else:
                x,y,z0=d["bed"]
                treads=[[*d["stand"],"andesite"]]+[[i,y,j,"andesite"] for i in range(x-1,x+2) for j in range(z0-1,z0+2)]
            if len(treads)!=10:
                raise ValueError("original ten signed treads required")
            treads=treads+d.get("retreat",[])
            x,_,z0=treads[0][:3]
            digest=sha256(region(x//512,z0//512)).hexdigest()
            if digest != REGIONS[family]:
                raise ValueError("wrong composed local region")
            queries={}
            def expect(x,y,z0,want):
                previous=queries.setdefault((x,y,z0),want)
                if previous!=want or actual(x,y,z0)!=want:
                    raise ValueError(f"{family}: changed native cell {(x,y,z0)}")
            for x,y,z0,material in treads:
                for h in range(-1,3):
                    expect(x,y+h,z0,"minecraft:"+material if h==-1 else AIR)
            for ray in d.get("sightRay",[]):
                expect(*ray,AIR)
            if "cover" in d:
                expect(*d["cover"][:3],"minecraft:"+d["cover"][3])
            # All required native landing-neighborhood chunks physically exist.
            bed=d.get("bed",[-1009,87,630])
            x,_,z0=bed
            landing=[(cx,cz) for cx in range((x-8)//16,(x+8)//16+1) for cz in range((z0-8)//16,(z0+8)//16+1)]
            for pair in landing:
                chunk(*pair)
            rows.append({"family":family,"localRegion":digest,"nativeTreads":len(treads),
                "uniqueCheckedCells":len(queries),"rayChecks":len(d.get("sightRay",[])),
                "coverChecks":int("cover" in d),"landingChunks":len(landing),
                "cellWitnessSha256":sha256(json.dumps(sorted(queries.items()),separators=(",",":")).encode()).hexdigest()})
    return {"archiveSha256":ARCHIVE,"sites":rows,"starlyIncluded":False,
            "nativeDeploymentApproved":False,"routesOrLiveSightInferred":False}
if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--archive",type=Path,required=True)
    print(json.dumps(audit(p.parse_args().archive),indent=2))
