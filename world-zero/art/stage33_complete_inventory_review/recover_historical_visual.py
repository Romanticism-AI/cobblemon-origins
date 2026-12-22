"""Reconstruct original exact 376 resource / 11-trim DATA review after disposable workspace loss.
Does not alter old pins, approve art, mount a pack, or activate anything."""
import argparse,hashlib,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2]
ART=ROOT/"art";EQ=ROOT/"equipment";EVIDENCE=ROOT/"qa/evidence"
KIT=[["regional-tier1-gear-concepts","045fbdaf"],["regional-tier1-auxiliary-gear","47d840c2"],["regional-tier1-role-weapon-concepts","b9d7806b"],["regional-tier2-role-weapon-concepts","8f4d222b"],["regional-tier2-accessory-concepts","97627058"],["regional-tier2-armor-concepts","4aed582d"],["regional-tier3-armor-concepts","16baf537"],["regional-tier3-accessory-concepts","76b0133c"],["regional-tier3-role-weapon-concepts","cad22a46"]]
GEOM=[["regional-tier1-weapon-models","Regional-Tier1-Weapon-Geometry-Offline.json"],["regional-tier3-bow-models","Regional-Tier3-Bow-Geometry-Offline.json"],["regional-tier3-rogue-models","Regional-Tier3-Rogue-Geometry-Offline.json"],["regional-tier2-bow-models","Regional-Tier2-Bow-Geometry-Offline.json"],["regional-tier2-rogue-models","Regional-Tier2-Rogue-Geometry-Offline.json"],["regional-tier1-hunter-rogue-models","Regional-Tier1-Hunter-Rogue-Geometry-Offline.json"],["regional-priest-models","Regional-Priest-Geometry-Offline.json"],["regional-mage-models","Regional-Mage-Geometry-Offline.json"],["regional-warrior-models","Regional-Warrior-Geometry-Offline.json"],["regional-shield-models","Regional-Shield-Geometry-Offline.json"]]
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def check(p,h):
    actual=sha(p)
    if actual!=h:raise ValueError(f"{p.name}: expected {h}, got {actual}")
    print(f"PASS {p.name} {actual}",flush=True)
def run(script,*args):
    subprocess.run([sys.executable,"-B",str(script),*map(str,args)],check=True)
def main():
    p=argparse.ArgumentParser();p.add_argument("client",type=pathlib.Path);p.add_argument("out",type=pathlib.Path);p.add_argument("--catalog",type=pathlib.Path);a=p.parse_args()
    a.client=a.client.resolve();a.out=a.out.resolve();a.out.mkdir();index=EQ/"stage33_basic_native_index.json";sig=EQ/"stage33_signature_native_carriers.json";kits=[];geometry=[]
    pins={r["identity"]:r for r in json.loads(index.read_bytes())["rows"]};assert len(pins)==126
    # Match exact full pins from durable all-native exporter, not the short diagnostic strings.
    import ast
    astroot=ast.parse((ART/"regional-all-native-preview/export.py").read_text())
    expected={}
    for n in astroot.body:
        if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ("KIT","GEOM_SHA"):
            expected[n.targets[0].id]=ast.literal_eval(n.value)
    for i,(name,prefix) in enumerate(KIT):
        out=a.out/f"kit-{i:02}.zip";run(ART/name/"build_review.py",a.client,index,out,a.out/f"kit-{i:02}-board.png")
        check(out,expected["KIT"][i]);kits.append(out)
    for i,(name,evidence) in enumerate(GEOM):
        folder=a.out/f"geometry-{i:02}";out=a.out/f"geometry-{i:02}.zip";run(ART/name/"build.py",index,folder)
        e=json.loads((EVIDENCE/evidence).read_bytes())
        for ident,row in e["models"].items():
            slug=ident.split("/")[-1]
            for fname,h in row["files"].items():check(folder/slug/fname,h)
        # Historic review key ordering from exact evidence, not vary-by-filesystem Path.iterdir ordering.
        base={k:e[k] for k in ("schema","geometrySHA256","basicNativeIndexSHA256","models","mounted","nativeClientVerified","customModelDataAssigned")}
        raw=(json.dumps(base,indent=2)+"\n").encode()
        with zipfile.ZipFile(out,"x")as z:
            for f in sorted(folder.rglob("*")):
                if not f.is_file():continue
                rel=str(f.relative_to(folder));v=raw if rel=="Review-Only.json" else f.read_bytes()
                zi=zipfile.ZipInfo(rel,(2020,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;z.writestr(zi,v)
        check(out,expected["GEOM_SHA"][i]);geometry.append(out)
    item=a.out/"all126-orig.zip";run(ART/"regional-all-native-preview/export.py",a.client,item,"--kits",*kits,"--geometry",*geometry);check(item,"9a149e1fed7c559694de9423e35350cf8e39eedff5d71739daa3b438858fad3c")
    wear=a.out/"wear-basic-orig.zip";run(ART/"regional-wearable-trim-review/build_review.py",a.client,index,wear,a.out/"wear-basic-board.png");check(wear,"be38ea678a412c08cd105bdea0cc569c57c58ade98fc5ecc99cf8782be01eea4")
    visual=a.out/"basic-v2";run(EQ/"build_stage33_basic_visual_stack_index.py",index,item,wear,a.client,visual)
    basic=visual/"ORIGINS-All126-Untinted-Armor-Items-OFF.zip";res=visual/"ORIGINS-Wearable-Resources-OFF.zip";data=visual/"ORIGINS-Wearable-Data-OFF.zip"
    check(res,"c836abe3109029455fef7456f993102927879ce8e58e605f8a37e2b15a206991");check(data,"2d6d3a18a11e72f668b741191c9820fc6a50866343b69ebc7dbc2351eac72fad");check(visual/"stage33_basic_visual_stack_index.json","601f5b636d2ca7e01432b31f5675c71e67d5096d90da38ed42140e6e0ca86e7e")
    pilot=a.out/"signature-pilot.zip";run(ART/"signature-pilot-wear-review/build.py",a.client,sig,pilot,a.out/"signature-pilot-board.png");check(pilot,"2261fdd85142944a86c70bdad3aa649113f8ff0f557adfbcce20a3418c27de0a")
    if a.catalog is None:
        print("Basic and pilot wearable components recovered; exact historical Stage II catalogue still required for complete 376.",flush=True);return
    catalog=a.catalog.resolve();check(catalog,"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2")
    sources=a.out/"signature-sources";run(ART/"stage33_signature_pack_review/collect.py",catalog,sources)
    sigpack=a.out/"combined223.zip";run(ART/"stage33_signature_native_carrier_review/build.py",sig,a.client,sources,sigpack,"--basic",basic);check(sigpack,"c2d4b3b356d9426ac056c9bf602fb4efd957bbe3cb5f5fb55b5a45acf92dc4f9")
    drop=a.out/"historical153.zip";run(ART/"stage33_complete_inventory_review/reconstruct_drop.py",catalog,a.client,drop);check(drop,"b4afca28bcf134899ea2d2b514e3281b1e3fbe66b5826b0b3e234a24e140e137")
    full=a.out/"ORIGINS-Complete376-Resource-OFF.zip";paired=a.out/"ORIGINS-Complete11-Trim-Data-OFF.zip";run(ART/"stage33_complete_inventory_review/merge.py",sigpack,drop,full,"--wear-resource",res,"--wear-data",data,"--wear-pilot",pilot,"--data-out",paired)
    check(full,"6fae181869f66c2297e415d234a1daa55531c0671a1d715b50e48469d3b6fd30");check(paired,"211ad7d0309997b54c09cc9b4aac9ff2c1976ccc2744fbf9c0e5ccb1aae729e1")
if __name__=="__main__":main()
