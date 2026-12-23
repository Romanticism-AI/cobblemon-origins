# ORIGINS Unified Visual V1 — actual optional resource pack (OFF)

This is a **standard 1.21.1 pack-format 34 resource ZIP**, not just a contact sheet or overlay. It starts from the exact previous complete376 optional resource SHA, whose complete153-drop and complete223-equipment assets are independently verified byte-identical ancestors. The old pack, prior art, index and all seven stock carrier-selector files are untouched. No new CustomModelData identifier or fallback; 376 existing visual routes, 381 existing reservation pairs. It is not interchangeable with an independently signed previous full visual profile, because the new resource archive has a new SHA. No automatic mount, title or worn equip authorization.

## Visual decisions

- 31 of 34 previous held drop sprites are selected for this candidate; exact enhanced native16 alternatives. Night Pollen (new looks like a leaf/crystalline twig), Keystone Nodule (new looks like a ring), Tension Fiber (new loses slender strands) retain originals.
- Six flat signature inventory changes: Quarry Knuckles, Pulsebound Wraps, Mitosis Lens, Hewn Shelter, Surveyor's Jaw and final full-height hand-keyed Mantid Sickles V4. Mantid stays a flat pair (no invented dual-wield or pair display selector).
- F004 Pidgey Windfeather Bow now uses the detailed real static idle Java cuboids/atlas and stock item transforms on its existing neutral-carrier selector. No draw state, attack or animated behavior inferred. F047 Magnemite Bipolar Fork uses the actual curved dual-pole focus geometry and atlas. Both prior flat reference icons kept for exact visual lineage. F013 archival Nightwatch title remains entirely unassigned.
- Five narrow stock GUI/fixed pose changes across Boulder Mace, Topknot Pendant, Mindcrest Staff and Riverhull Shield. Original same native model geometry and atlas, all other poses exact; existing shield blocking sibling untouched.
- F027 Flockfork Sight, F028 Trackplate Greaves and F075 Pursuit Horn prior art retained after comparing alternatives. All 126 basic and all wear/trim assets preserved. Four unresolved names (`Decoy Balloon`, `Crownfin Sword`, `Resonant Bell`, `Wraithsilk Mantle`) remain without allocated model; existing five reserved visual holds remain without selector. No fallback alias.

This is independent visual judgment, not final user art acceptance. All previous separately reviewed models and selected packs remain unchanged. The original optional trim-data archive remains separate and exact: the resource pack contains the unchanged wear visuals but cannot register arbitrary new trim patterns or issue titles.

## Rebuild and verify

`build.py SOURCE_ARTIFACT_ROOT NEW_OUTPUT_DIR` checks exact pinned archived paths/SHAs in `PINS`; regenerate the predecessor ZIPs via their respective original builders. Do not substitute unpinned lookalikes. The output contains actual assets/models/textures and pack metadata, updated successor inventory receipts, and explicit OFF manifest. The original basic source proof remains byte-exact. All changed paths are listed, six rejected alternatives documented and 936 existing asset bytes preserved, 44 updated existing paths and one new atlas. Build is reproducible. `ORIGINS_UNIFIED_ART_INPUTS=SOURCE_ARTIFACT_ROOT python -B -m unittest discover -s . -v` checks deterministic archive, exact old source preservation, held scope, seven unchanged selectors and rejected alternative retention.

```
python -B verify_native.py SOURCE_ARTIFACT_ROOT PACK CLIENT SERVER LIBS \
  EXACT_COMPLETE_TRIM_DATA EXACT_BASIC_VISUAL_STACK_INDEX EXACT_SIGNATURE_PILOT_WEAR OUTPUT_DIR
python -B board.py SOURCE_ARTIFACT_ROOT OUTPUT_DIR
```

The actual released Mojang parser checks 43 signature 3D / 54 flat, 1165 signature cuboids, unchanged 126 basic models, 18 tint-isolated leather flat icons, 5 raised signature shields, 7 stock carrier models, 10,668 exact cross-carrier and fallback checks, 153 exact ImageIO drop pixels and six actual packed native model/stock transform matrices. Geometry has 111 idle/raised models, 14,256 explicit normalized UV faces and 97 atlas textures. Exact worn source remains unchanged; actual stock atlas/registry proof reruns 94 palette permutations/192,512 pixels, 38 title-free validated ItemStack codec probes twice and 76 trim paths. Altered selector, illegal 30° model rotation, altered source pixel all rejected by actual native parser audit. This is an offline official-codec test and exact stock transform, not an actual client screenshot, rendered equipment on player or production mount.

`Native-Proof.json` binds exact complete new ZIP SHA. The top-level pack construction manifest says external native verification is required; the accompanying external `Manifest.json` records PASS after actual verification. `Drops-Review.png`, `Signature-Review.png`, `Pose-Review.png`, `Summary.json` and `Readme.txt` are the concise visual decision evidence. They show actual packed pixels; 3D studio frames originate from the exact independently reviewed Java model/stock matrices, not screenshots from a live player.
