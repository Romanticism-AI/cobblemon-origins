"""Collect the exact current ORIGINS sprite review without mounting a pack."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from PIL import Image
from inventory_material_sprites import safe_add

# Keep artifact identity separate from item identity and spell out every expected state.
BATCHES={
 "harvest":("5d9036350661d8307e426cce17235ffaffae3256146f891c1fe14011f44853ed",{
    "frostpine_timber":"origins_stillwing/textures/item/frostpine_timber.png",
    "stormfern_fiber":"origins_regional/textures/item/stormfern_fiber.png",
    "blackglass_copper":"origins_regional/textures/item/blackglass_copper.png"}),
 "starter_tools":("737a96f3f2a7cb1d1502a77ace89b72417d605e751941ece1ad242549ddce474",{
    k:f"Sprites32/{k}.png" for k in ("stillwing_hand_axe","stormkeeper_shears","ashford_pick")}),
 "workshop_gear":("04692b829fa5319ce3360149f552584ea6ad02ff533601e653001c2af50e87d2",{
    k:f"Sprites32/{k}.png" for k in ("stillwing_repair_kit","moraine_pick","cistern_buckler")}),
 "issued_materials":("b314a1e868bb13d4ad3dd004154dde9fc39a758f2b24153d5a4cdc3bae79b394",{
    k:f"origins_issued_materials/textures/item/{k}.png" for k in
    ("frostiron_ingot","stormfern_wrap","reedlock_poultice","blackglass_rivet")}),
 "workshop_items":("5f39255d37147e5bb2d5b30fd5804b0fe238f10373bb73018bd440e42a970eee",{
    k:f"origins_workshop_redraw/textures/item/{k}.png" for k in
    ("cistern_fitting","frostiron_brace","frostiron_ore","meltwater_cake")}),
 "first_signatures":("02424362f14661aab7eaea4241c39d29d9e706d08cd0f985b9d892dbb47a42f9",{
    "stonefist_gauntlets":"origins_rpg/textures/signature/stonefist_gauntlets_rpg_icon.png",
    "pebble_guard":"origins_geodude/textures/item/pebble_guard_icon.png",
    **{f"windfeather_{k}":f"origins_frostpine/textures/item/windfeather_bow{s}.png"
       for k,s in (("idle",""),("pull0","_pull0"),("pull1","_pull1"),("pull2","_pull2"))}}),
 "support_signatures":("a6243a25ab7dd720bd6d855e98480cfbf90d31feae8008eb2e1162bdfa543a69",{
    "harmony_ribbon":"origins_harmony_ribbon/textures/item/harmony_ribbon_icon.png",
    "lullaby_microphone":"origins_lullaby/textures/item/lullaby_microphone_icon.png",
    "nightglass_visor":"nightglass_visor_sprite_32.png",
    "wraithsilk_mantle":"wraithsilk_mantle_sprite_32.png"}),
 "carry_signatures":("7ff5e5b635220d732c9b9fa6ad6d9fd520e88c2b508728a0fbcf2ea728bb24a6",{
    "rift_ring":"origins_rift_gear/textures/item/rift_ring_icon.png",
    "rift_scepter":"origins_rift_scepter/textures/item/rift_scepter_icon.png",
    "topknot_pendant":"origins_topknot/textures/item/topknot_pendant_icon.png",
    "boulder_mace":"boulder_mace_sprite_32.png"}),
}
DUAL={
 "starter_tools":lambda k:f"Silhouettes16/{k}.png",
 "workshop_gear":lambda k:f"Sprites16/{k}.png",
 "issued_materials":lambda k:f"editable/{k}_32.png",
 "workshop_items":lambda k:f"editable/{k}_32.png",
}
NEW_WITHOUT_FLAT={"pebble_guard","frostiron_ingot","stormfern_wrap","reedlock_poultice","blackglass_rivet"}


def splits(values):
    pairs=[]
    for v in values:
        if "=" not in v:
            raise ValueError("Use group=absolute-path")
        key,path=v.split("=",1)
        pairs.append((key,Path(path)))
    if len({k for k,_ in pairs})!=len(pairs):
        raise ValueError("Duplicate art group")
    return dict(pairs)


def pixel(raw):
    with Image.open(BytesIO(raw)) as x:
        if x.format!="PNG" or x.mode!="RGBA" or x.size not in {(16,16),(32,32)}:
            raise ValueError("Expected real alpha inventory PNG")
        image=x.copy()
    if image.getchannel("A").getextrema()!=(0,255):
        raise ValueError("Expected a transparent cutout")
    return image


def assemble(archives,sheets,out):
    if set(archives)!=set(BATCHES) or set(sheets)!=set(BATCHES):
        raise ValueError("Need every current-art archive and review sheet exactly once")
    icons={}
    manifest={}
    images={}
    for group,(pin,entries) in BATCHES.items():
        data=archives[group].read_bytes()
        if sha256(data).hexdigest()!=pin:
            raise ValueError(f"Unreviewed source archive: {group}")
        with ZipFile(BytesIO(data)) as z:
            if len(set(z.namelist()))!=len(z.namelist()):
                raise ValueError(f"Duplicate archive members: {group}")
            for key,src in entries.items():
                if key in manifest:
                    raise ValueError(f"Duplicate semantic sprite state: {key}")
                candidates=[src,"assets/"+src]
                member=next((n for n in candidates if n in z.namelist()),None)
                if member is None:
                    raise ValueError(f"Expected exact source member: {src}")
                raw=z.read(member)
                versions={pixel(raw).width:raw}
                if group in DUAL:
                    other=z.read(DUAL[group](key))
                    other_scale=pixel(other).width
                    if other_scale in versions:
                        raise ValueError(f"Expected the other native scale: {key}")
                    versions[other_scale]=other
                for size,body in versions.items():
                    icons[f"Sprites/{key}/{size}px.png"]=body
                manifest[key]={"group":group,"replaces_previous_flat_art":key not in NEW_WITHOUT_FLAT,
                    "provided_native_sizes":sorted(versions),"asset_source_sha256":pin}
        sheet=sheets[group].read_bytes()
        with Image.open(BytesIO(sheet)) as pic:
            if pic.format!="PNG" or pic.width>2400 or pic.height>2000:raise ValueError("Unexpected comparison sheet")
        images[f"Laminas/{group}.png"]=sheet
    if len(manifest)!=31 or sum(x["replaces_previous_flat_art"] for x in manifest.values())!=26:
        raise ValueError("Incomplete current-state census")
    summary={"schema":"origins/review-bundle-inventory/1","current_review_candidates":31,
             "previous_current_private_states_redrawn":26,"new_without_prior_flat":5,
             "archived_states_not_claimed_redrawn":299,"resource_pack_mountable":False,
             "game_or_visual_verified":False,"sprites":manifest}
    readme=("ORIGINS · Revisión de sprites de inventario\n\n"
            "31 propuestas: 26 estados del conjunto actual o privado ya inventariado, más cinco sin arte plano previo. "
            "Los 299 estados archivados siguen fuera de esta tanda.\n"
            "Sprites contiene los PNG sin alterar, con la escala nativa disponible para cada uno. Laminas "
            "muestra comparaciones a 16 y 32 píxeles; los planos en blanco no se presentan como arte antiguo.\n"
            "No se instala como resource pack. No contiene modelos, rutas activas ni cambios de jugabilidad. "
            "La verificación en el cliente real y la decisión sobre los estados archivados siguen separadas.\n").encode()
    with ZipFile(out,"x") as z:
        for path,raw in sorted((icons|images).items()):
            safe_add(z,path,raw)
        safe_add(z,"README-es.txt",readme)
        safe_add(z,"Sprite-Review-Index.json",json.dumps(summary,indent=2,sort_keys=True).encode()+b"\n")


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    p.add_argument("--batch",action="append",required=True)
    p.add_argument("--sheet",action="append",required=True)
    a=p.parse_args()
    assemble(splits(a.batch),splits(a.sheet),a.output)
