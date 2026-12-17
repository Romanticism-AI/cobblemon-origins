# Moraine Field Art

Two original 32px inventory sprites for actual recipe output identities. Frostiron Brace uses iron_ingot / 423240, with a cold elbow shape and inset brass pins. Meltwater Trail Cake uses bread / 423245, with a toasted surface and folded trail wrapper. The cook recipe is optional/private; the art does not grant anything or enable that recipe. These are generated flat inventory models, not new 3D equipment.

The current Moraine reward command grants 20 XP and no item. This art patch does not invent a loot identifier, create dungeon loot, or touch encounter logic. Frostpine Hollow's marker labels the authored hunt location and suggested level; it does not mean spawning passed client testing. No sign added in Meltwater Bank: no confidently readable existing wall mount at the tested approach, and no reason to insert an arbitrary post.

Use from the repo root with Python + Pillow:

    python3 world-zero/regional/build_moraine_field_art.py       --underlay /path/to/full-existing-ORIGINS-pack.zip       --authored-shelterwood /path/to/Shelterwood-Basin.json

The builder reads profession_chains.json by default and rejects drift in the two keys/names/bases/CMDs. Use the Combined resource pack instead of the validated prior underlay, or use the overlay over packs that do not override the two native model paths. All prior files except the iron_ingot and bread model selectors remain byte-identical; existing selector thresholds, neighboring IDs and vanilla behavior are tested. A known exact ID collision is rejected. Unrelated items, material quality, and item use remain untouched.

## Optional native signs

The sign datapack is generated only if given exact authored Shelterwood geometry. It contains three spruce wall signs: Frostpine Hollow, Moraine Intake, and an inward-facing Way Out for the return. Every sign has a measured clear eye trace, a solid mount, and avoids the route footprint/resource approaches/hunt cells. The verification report records the exact geometry SHA-256. This is an optional manual private-world action (dimension checks, expected adjacent block, keep mode); no load/tick hooks, no automatic placement. After importing the matching authored map into a disposable test copy, a world tester may invoke function origins_moraine_signs:place once with the area loaded. Do not run it in a shifted composition without regenerating matching placement coordinates. Resource assets alone do not place signs.

Offline validation does not certify real client sign text, appearance, gameplay tiers, hunt spawns or runtime installation. No server launch or EULA action used.
