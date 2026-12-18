"""Read-only inventory sprite audit; no server, artwork mutation or inferred activation."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import re
from zipfile import ZipFile
from PIL import Image, ImageDraw, ImageFont

ASSET = re.compile(r"(?:^|/)(assets/[a-z0-9_.-]+/(?:models|textures|items)/[a-z0-9_./-]+[.](?:png|json))$")
MODEL = re.compile(r"assets/([^/]+)/models/(.+)[.]json$")
TEX = re.compile(r"assets/([^/]+)/textures/(.+)[.]png$")
STATE = re.compile(r"_(pull[0-3]|blocking|block|charged|firework)$")
# Kind here is editorial scope from source, not a grant.
NAMES = {
    "stillwing_hand_axe": ("Stillwing Hand Axe","Articuno starter tool","wooden_axe",423210,"articuno/build_starter_art.py"),
    "frostpine_timber": ("Frostpine Timber","Articuno grouped Q1–Q3 timber","stick",423211,"articuno/build_starter_art.py"),
    "stillwing_repair_kit": ("Stillwing Repair Kit","Articuno basic repair part","paper",423212,"articuno/build_starter_art.py"),
    "frostiron_ore": ("Frostiron Ore","Articuno Mining material","raw_iron",423213,"articuno/build_frostpine_art.py"),
    "moraine_pick": ("Moraine Pick","legacy Articuno Tier II pick proposal","stone_pickaxe",423215,"articuno/build_frostpine_art.py"),
    "windfeather_bow": ("Windfeather Bow","F003 ranged signature / scoped Hunter trial","bow",423202,"articuno/build_frostpine_art.py"),
    "stormkeeper_shears": ("Stormkeeper Shears","Zapdos starter tool","shears",423230,"regional/build_regional_art.py"),
    "stormfern_fiber": ("Stormfern Fiber","Zapdos grouped Q1–Q3 fiber","string",423231,"regional/build_regional_art.py"),
    "ashford_pick": ("Ashford Pick","Moltres starter tool","wooden_pickaxe",423232,"regional/build_regional_art.py"),
    "blackglass_copper": ("Blackglass Copper","Moltres grouped Q1–Q3 copper","raw_copper",423233,"regional/build_regional_art.py"),
    "meltwater_cake": ("Meltwater Trail Cake","Articuno Cook consumable","bread",423245,"regional/build_moraine_field_art.py"),
    "frostiron_brace": ("Frostiron Brace","Articuno Blacksmith part","iron_ingot",423240,"regional/build_frostiron_brace_art.py / build_moraine_field_art.py"),
    "cistern_fitting": ("Cistern Fitting","Moltres maintenance part","copper_ingot",423244,"art/cistern_fitting.py"),
    "cistern_buckler": ("Cistern Buckler","private Moltres equipment","shield",423279,"art/cistern_buckler.py"),
    "rift_ring": ("Rift Ring","dormant F007 starter-slot relic","amethyst_shard",427007,"regional/build_rift_ring_art.py"),
    "stonefist_gauntlets": ("Stonefist Gauntlets","F001 close-range signature","iron_ingot",423200,"art/stonefist_gauntlets.py"),
    "boulder_mace": ("Boulder Mace","F001 stagger weapon","iron_axe",423201,"art/boulder_mace.py"),
    "pebble_guard": ("Pebble Guard","F001 shield concept",None,None,"art/pebble_guard.py"),
    "harmony_ribbon": ("Harmony Ribbon","F010 support signature",None,None,"art/harmony_ribbon.py"),
    "rift_scepter": ("Rift Scepter","F007 Mage signature",None,None,"art/rift_scepter.py"),
    "lullaby_microphone": ("Lullaby Microphone","F002 Igglybuff Priest (923202 preview only)",None,None,"art/lullaby_microphone.py"),
    "topknot_pendant": ("Topknot Pendant","F002 Igglybuff Priest necklace",None,None,"art/topknot_pendant.py"),
    "nightglass_visor": ("Nightglass Visor","F013 perception signature",None,None,"art/nightglass_visor.py"),
    "wraithsilk_mantle": ("Wraithsilk Mantle","F012 Frillish Guardian garment",None,None,"art/wraithsilk_mantle.py"),
}
SIGNAL_NS = {"origins_waycraft","origins_milestone_art","origins_capstone_art"}
MATERIAL = {
 "stillwing_hand_axe":"frost slate, frostpine haft, waxed leather and copper brackets",
 "frostpine_timber":"frostpine wood / bark",
 "stillwing_repair_kit":"canvas, repair axe fittings",
 "frostiron_ore":"Frostiron mineral", "moraine_pick":"shale/iron head, wood and hide",
 "windfeather_bow":"wood, hide, string and alloy fittings",
 "stormkeeper_shears":"patinated alloy and wrapped grip",
 "stormfern_fiber":"Stormfern leaves and tied fiber",
 "ashford_pick":"wooden handle, dark ash and brass visual accents",
 "blackglass_copper":"copper-bearing ore and dark host rock",
 "meltwater_cake":"grain cake, pith ingredient in the independent private Cook candidate",
 "frostiron_brace":"Frostiron metal brace", "cistern_fitting":"marked folded copper",
 "cistern_buckler":"copper shield fitting, wood and leather",
 "rift_ring":"bronze ring and amethyst", "rift_scepter":"ash, bronze and purple prism",
 "lullaby_microphone":"plum leather, ivory capsule, rose enamel",
 "nightglass_visor":"dark visor frame and tinted lenses",
 "topknot_pendant":"pink enamel and brass setting",
 "harmony_ribbon":"metal resonance loop and satin",
 "wraithsilk_mantle":"membrane silk and tentacle-themed drape",
 "stonefist_gauntlets":"stone/layered gauntlet hardware",
 "boulder_mace":"stone striking head and bound haft",
}
MISSING_KNOWN = {
 ("iron_ingot",423214): ("Frostiron Ingot","world-zero/profession_chains.py"),
 ("paper",423241): ("Stormfern Wrap","world-zero/profession_chains.json"),
 ("paper",423242): ("Reedlock Poultice","world-zero/profession_chains.json"),
 ("copper_ingot",423243): ("Blackglass Rivet","world-zero/profession_chains.json"),
}
QUALITY = {"quality_i":423236,"quality_ii":423237,"quality_iii":423238}
ISSUE = re.compile(r"(?:\bgive (?:@s|@p) |\bwith )minecraft:([a-z0-9_]+)\[custom_model_data=(\d+)")
BUILTIN_FLAT={"item/generated","item/handheld","item/handheld_rod","builtin/generated"}


def stable(image):
    return sha256(str(image.size).encode()+b"\0"+image.tobytes()).hexdigest()


def resource(ref, ns="minecraft"):
    return ref if ":" in ref else ns+":"+ref


def decoded(spec, root):
    filename,*inner=spec["path"].split("::")
    path=root/filename
    if path.is_dir():
        return {str(x.relative_to(path)):x.read_bytes() for x in sorted(path.rglob("*"))
                if x.is_file() and x.suffix in (".png",".json")}
    raw=path.read_bytes()
    for next_path in inner:
        with ZipFile(BytesIO(raw)) as z: raw=z.read(next_path)
    with ZipFile(BytesIO(raw)) as z:
        return {x:z.read(x) for x in z.namelist() if x.endswith((".png",".json",".mcmeta"))}


def semantic(model, path, binding, legacy):
    ns, ref = (model or "draft:"+PurePosixPath(path).stem).split(":",1)
    end=ref.rsplit("/",1)[-1]
    name=re.sub(r"(?:_rpg)?_icon$|_sprite_32$","",end)
    state=STATE.search(name)
    variant=state[1] if state else "idle"
    key=STATE.sub("",name)
    cmd=binding.get("cmd") if binding else None
    carrier=binding.get("carrier") if binding else None
    meta={}
    if ns=="origins_rpg" and "/sprite/" in "/"+ref and end.isdigit():
        number=end
        old=legacy["items"].get(number,{})
        return "legacy/material/"+number,variant,{
            "name":old.get("name","Legacy material "+number),"role":old.get("kind"),
            "material_hint":old.get("shape"),"species":old.get("species"),
            "source":"legacy/tools/pixels.py + trades.py","carrier":"echo_shard","cmd":430000+int(number),
        }
    if ns=="origins_rpg" and cmd is not None and str(cmd) in legacy["gear"]:
        old=legacy["gear"][str(cmd)]
        return "legacy/equipment/"+old["id"],variant,{
            "name":old["name"],"carrier":carrier or old["base"],"cmd":cmd,"role":old["kind"],
            "species":old["species"],"profession":old["profession"],"source":"legacy/tools/models.py + equipment.tsv"}
    if key in NAMES:
        n,role,c,number,src=NAMES[key]
        meta={"name":n,"role":role,"carrier":carrier or c,"cmd":cmd or number,"source":"world-zero/"+src,
              "material_hint":MATERIAL.get(key)}
    elif ns in SIGNAL_NS:
        role="quality badge" if key.startswith("quality_") else "wayfinding/achievement visual"
        file={"origins_waycraft":"waycraft","origins_milestone_art":"milestone","origins_capstone_art":"capstone"}[ns]
        meta={"name":key.replace("_"," ").title(),"role":role,"carrier":carrier,"cmd":cmd or QUALITY.get(key),
              "source":f"world-zero/regional/build_{file}_art.py"}
    else:
        meta={"name":key.replace("_"," ").title(),"role":None,"carrier":carrier,"cmd":cmd,"source":None}
        key=ns+"/"+key
    return key,variant,meta


def examine(data,spec,legacy):
    # Strip optional export folder prefixes while preserving exact member locators.
    paths={ASSET.search(p)[1]:p for p in data if ASSET.search(p)}
    models={":".join(m.groups()):json.loads(data[p])
            for k,p in paths.items() if (m:=MODEL.fullmatch(k))}
    textures={":".join(m.groups()):p for k,p in paths.items() if (m:=TEX.fullmatch(k))}
    refs=defaultdict(set)
    bindings=defaultdict(list)
    for name,model in models.items():
        ns,ref=name.split(":")
        for key in model.get("textures",{}).values():
            if isinstance(key,str) and not key.startswith("#"): refs[resource(key,ns)].add(name)
        if ns=="minecraft" and ref.startswith("item/"):
            for entry in model.get("overrides",[]):
                predicates=entry["predicate"]
                code=predicates.get("custom_model_data")
                target=resource(entry["model"])
                if type(code) is int and target in models and not (
                    "/base/" in target or ":item/base_" in target or "fallback" in target or ":signature/vanilla_" in target):
                    bindings[target].append({"carrier":ref.split("/")[-1],"cmd":code,"predicate":predicates})
    icons=[]
    observations=[]
    covered=set()
    kind=spec["scope"]
    def icon(model,p,role,binding=None):
        with Image.open(BytesIO(data[p])) as src:
            im=src.convert("RGBA")
        if not im.getchannel("A").getbbox(): return
        k,var,metadata=semantic(model,p,binding,legacy)
        icons.append((k,var,metadata,im,{"pack":spec["id"],"member":p,"model":model,
                                      "role":role,"scope":kind,"binding":binding,"pixel_sha256":stable(im),
                                      "dimensions":list(im.size)}))
        covered.add(p)
    for model,body in models.items():
        ns,ref=model.split(":")
        if ns=="minecraft" or "/base/" in model or ":item/base_" in model or "fallback" in model or ":signature/vanilla_" in model:
            continue
        special=bindings.get(model) or [None]
        if body.get("elements") and ("item/" in ref or ref.startswith("signature/")):
            for row in special:
                k,var,meta=semantic(model,"",row,legacy)
                observations.append({"semantic_id":k,"variant":var,"identity":meta,"pack":spec["id"],"model":model,
                                     "scope":kind,"role":"3d_model","binding":row})
        parent=resource(body.get("parent",""))
        if parent.split(":",1)[1] not in BUILTIN_FLAT or body.get("elements"):
            continue
        for key,t in body.get("textures",{}).items():
            if not key.startswith("layer") or resource(t,ns) not in textures:
                continue
            p=textures[resource(t,ns)]
            for row in special:
                icon(model,p,"flat_bound" if row else "flat_unbound_model",row)
    for p in sorted(data):
        if not p.endswith(".png") or p in covered:continue
        mapped=ASSET.search(p)
        if not mapped:
            if re.search(r"_sprite_32[.]png$",p):
                icon(None,p,"loose_dedicated_sprite")
            continue
        match=TEX.fullmatch(mapped[1])
        if not match:continue
        ns,ref=match.groups()
        name=PurePosixPath(ref).name
        texid=f"{ns}:{ref}"
        if ref.startswith(("block/","trims/")):
            observations.append({"pack":spec["id"],"member":p,"role":"non_inventory_surface","scope":kind})
            continue
        if not refs[texid] and (name.endswith("_icon") or STATE.sub("",name) in NAMES or ref.startswith(("item/equip/","signature/"))):
            match_id=f"{ns}:{ref}"
            # Numeric equipment sprite identity is archived; derive known matching model if available.
            model_id=match_id
            bind=None
            if ref.startswith("item/equip/") and name.isdigit() and name in legacy["gear"]:
                old=legacy["gear"][name]
                model_id=f"{ns}:item/{old['id']}"
                bind={"carrier":old["base"],"cmd":int(name),"role":"same-item standalone 2D art"}
            if ref.startswith("item/equip/") and not name.isdigit():
                stem=STATE.sub("",name)
                matches=[(i,m) for i,m in legacy["gear"].items() if m["id"]==stem]
                if len(matches)==1:
                    i,old=matches[0]
                    model_id=f"{ns}:item/{name}"
                    bind={"carrier":old["base"],"cmd":int(i),"role":"same-item standalone state art"}
            icon(model_id,p,"loose_dedicated_sprite",bind)
        else:
            role="surface_used_by_model" if refs[texid] else "unclassified_texture"
            observations.append({"pack":spec["id"],"member":p,"role":role,"scope":kind,"models":sorted(refs[texid])})
    return icons, observations


def sheets(rows,out):
    for band, entries in rows.items():
        if not entries:continue
        for p in range(0,len(entries),96):
            part=entries[p:p+96]
            w,h=112,96; cols=8
            sheet=Image.new("RGB",(w*cols,44+h*((len(part)+cols-1)//cols)),(23,28,35));d=ImageDraw.Draw(sheet)
            f=ImageFont.load_default(size=11)
            d.text((12,12),f"ORIGINS BEFORE | {band} | {p+1}-{p+len(part)} of {len(entries)}",fill="#e8f2fa",font=f)
            for i,(key,variant,meta,img,_) in enumerate(part):
                x,y=i%cols*w,i//cols*h+43
                d.rectangle((x+2,y+2,x+w-3,y+h-3),fill="#2d3745",outline="#435060")
                d.rectangle((x+9,y+8,x+59,y+58),fill="#18202c")
                d.rectangle((x+68,y+22,x+100,y+54),fill="#18202c")
                large=img.resize((48,48),Image.Resampling.NEAREST);small=img.resize((16,16),Image.Resampling.NEAREST).resize((32,32),Image.Resampling.NEAREST)
                sheet.paste(large,(x+10,y+9),large);sheet.paste(small,(x+69,y+23),small)
                name=meta.get("name") or key
                d.text((x+5,y+63),name[:19],fill="#e9f2fb",font=f)
                d.text((x+5,y+77),f'{meta.get("cmd") or "unbound"} {variant}'[:19],fill="#a8bed3",font=f)
            sheet.save(out/f"Before-{band}-{p//96+1:02}.png")


def runtime_issuers(path):
    rows=defaultdict(set)
    with ZipFile(path) as outer:
        for name in outer.namelist():
            if "/datapacks/" not in name or not name.endswith(".zip"):continue
            with ZipFile(BytesIO(outer.read(name))) as inner:
                for f in inner.namelist():
                    if not f.endswith(".mcfunction"):continue
                    for line in inner.read(f).decode().splitlines():
                        for carrier,cmd in ISSUE.findall(line):
                            rows[(carrier,int(cmd))].add(PurePosixPath(name).name)
    return rows


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root",type=Path)
    cli.add_argument("packs",type=Path)
    cli.add_argument("legacy",type=Path)
    cli.add_argument("out",type=Path)
    cli.add_argument("--runtime-archive",type=Path)
    a=cli.parse_args()
    specs=json.loads(a.packs.read_bytes())
    legacy=json.loads(a.legacy.read_bytes())
    a.out.mkdir(parents=True,exist_ok=False)
    clusters={}
    observations=[]
    best={}
    review=defaultdict(list)
    for spec in specs:
        icons,other=examine(decoded(spec,a.root),spec,legacy)
        observations.extend(other)
        for key,var,meta,img,one in icons:
            bucket=clusters.setdefault((key,var),{"semantic_id":key,"variant":var,"identity_candidates":[],"pixels":{}})
            if meta not in bucket["identity_candidates"]:bucket["identity_candidates"].append(meta)
            digest=one["pixel_sha256"]
            bucket["pixels"].setdefault(digest,[]).append(one)
            score={"archived":0,"optional":1,"draft":2,"runtime_companion":3}[one["scope"]]
            rank=(score,one["role"]=="flat_bound",spec["id"].endswith("reviewed"))
            k=(key,var,digest)
            if k not in best or rank>best[k][0]:best[k]=(rank,(key,var,meta,img,one))
    for (_,_,_),(_,entry) in sorted(best.items()):
        key,var,_,_,one=entry
        band="archived" if key.startswith("legacy/") else ("wayfinding" if key not in NAMES else "current-and-private")
        review[band].append(entry)
    sheets(review,a.out)
    counts=Counter(x["role"] for c in clusters.values() for rows in c["pixels"].values() for x in rows)
    def is_art(k):
        return k in NAMES or k.startswith("legacy/")
    for (k,v), row in clusters.items():
        roles={o["role"] for group in row["pixels"].values() for o in group}
        scopes={o["scope"] for group in row["pixels"].values() for o in group}
        row["status"]=("archived_comparison" if k.startswith("legacy/") else
                       "non_inventory_wayfinding_or_unknown" if not is_art(k) else
                       "optional_flat_binding" if "flat_bound" in roles else
                       "optional_runtime_companion_unbound_png" if "runtime_companion" in scopes else
                       "optional_or_draft_flat_art_not_bound")
    issue=[]
    identified=defaultdict(set)
    for c in clusters.values():
        if c["semantic_id"].startswith("legacy/"):continue
        for md in c["identity_candidates"]:
            if md.get("carrier") and type(md.get("cmd")) is int:
                identified[(md["carrier"],md["cmd"])].add(c["semantic_id"])
    if a.runtime_archive:
        for (carrier,cmd), producers in sorted(runtime_issuers(a.runtime_archive).items(),key=lambda row:row[0][1]):
            known=MISSING_KNOWN.get((carrier,cmd))
            issue.append({"carrier":carrier,"cmd":cmd,"producer_packs":sorted(producers),
                         "known_material":known[0] if known else None,
                         "identity_source":known[1] if known else None,
                         "art_slots":sorted(identified[(carrier,cmd)]),
                         "clear_mapping_found":bool(identified[(carrier,cmd)])})
    report={"schema":"origins/inventory-sprite-coverage/1","packs":specs,
        "scope":"local tracked World Zero generators and retained export references; no live server or installed-pack claim",
        "count_semantic_sprite_states":len(clusters),"count_distinct_rgba_global":len({k[-1] for k in best}),
        "count_semantic_sprite_pixel_variants":len(best),"count_sprite_occurrences":dict(counts),
        "count_legacy_sprite_states":sum(k.startswith("legacy/") for k,_ in clusters),
        "count_nonlegacy_sprite_states":sum(not k.startswith("legacy/") for k,_ in clusters),
                "count_status":dict(Counter(c["status"] for c in clusters.values())),
        "count_inventory_art_3d_only_semantic_states":len({(x["semantic_id"],x["variant"]) for x in observations
            if x["role"]=="3d_model" and is_art(x["semantic_id"])}-set(clusters)),
        "count_wayfinding_and_unclassified_sprite_states":sum(not is_art(k) for k,_ in clusters),
        "count_current_or_private_inventory_sprite_states":sum(k in NAMES for k,_ in clusters),
        "count_runtime_issuance_literal_cmds_subset":len(issue),
        "count_runtime_issuance_literal_cmds_without_matching_audited_art":sum(not r["clear_mapping_found"] for r in issue),
                "runtime_issuers":issue,
        "known_private_item_without_cmd":[{"name":"River Pith Q1","carrier":"wheat","cmd":None,
            "source":"world-zero/continental/shore_pith_trial.py",
            "bound_custom_art_found":False,"do_not_assign_cmd_by_inference":True}],
        "default_live_resource_pack_observed":False,"default_live_count":None,
        "entries":[i for _,i in sorted(clusters.items())],"non_sprite_observations":observations}
    (a.out/"Inventory-Sprite-Audit.json").write_text(json.dumps(report,ensure_ascii=False,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k.startswith("count")},indent=2))

if __name__=="__main__":main()
