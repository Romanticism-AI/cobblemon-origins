# ORIGINS World Zero: import to Minecraft Java 1.21.1

This exporter consumes authored JSON from the new World Zero prototype. It does not read the old world or use the historical terrain generator, registry, spawns, quest data or models. Its output is a data pack, not a save or a complete MMO server. No release is certified without a real Java 1.21.1 client run.

## Compile

```sh
python3 world-zero/export_minecraft.py /path/to/authored-geometry.json --output-dir build/world-zero-java
python3 -m unittest discover -s world-zero/tests -p 'test_export_minecraft.py' -v
```

The exporter writes `ORIGINS-World-Zero-1.21.1.zip` and a report with the spawn, site labels and counts. Its source format is:

```json
{
  "width": 3,
  "depth": 2,
  "base_y": 60,
  "terrain": [
    [[64, "grass_block", null], [64, "grass_block", null], [62, "sand", 63]],
    [[64, "grass_block", null], [64, "grass_block", null], [62, "sand", 63]]
  ],
  "blocks": [[0, 65, 0, "tuff"]],
  "spawn": [1, 0],
  "spawn_y": 65,
  "sites": {"entrance": {"name": "Entrada", "x": 1, "z": 0, "kind": "trail"}}
}
```

Rows use Z, columns X. Every column fills stone from `base_y` to below the surface; grass, mycelium, podzol and dirt paths get up to two soil blocks. Water is inclusive, above the surface only. Sparse overlay coordinates are absolute; the last edit to a block wins and `air` is a real authored carve. Vanilla block IDs are emitted with properties. `reeds` is translated to `minecraft:sugar_cane`. The optional `return_deck` is excluded by default; explicitly pass `--include-return-deck` to generate that alternate pack. Sites take optional `radius` (default 6); each has an arrival message and reserved function hook, not a completed quest or dungeon.

## First import on a dedicated test server

1. Prepare a separate 1.21.1 Java instance with Java 21. Fabric and Cobblemon can be installed for the test target, but the importer itself has no mod-dependent block/material or command. Reserve a fresh save named `world-zero`; never point this at an existing or migrated production save.
2. Before its first world creation, put the pack at `world-zero/datapacks/ORIGINS-World-Zero-1.21.1.zip`. Set the following on that instance:

   ```properties
   level-name=world-zero
   level-type=origins_zero:void
   initial-enabled-packs=vanilla,file/ORIGINS-World-Zero-1.21.1.zip
   ```

3. Start the test instance and check that the pack is enabled. From the operator console before any players enter, run `function origins_zero:admin/build`.
4. Check `scoreboard players get #build owz_state`: 0 means not built or rejected; 1 means in progress; 2 means complete; 3 means emitted terrain failed post-import sampling. The importer only mutates the declared rectangle. It loads the required chunks temporarily, rejects corner samples at base, surface and head height in every chunk before placing anything, processes one chunk per tick in each pass, samples representative dry surfaces, then releases those chunks and sets the new spawn. A passing sample is not proof of complete terrain or traversability. The sampled safeguard is **not** a substitute for using a new void save.
5. Connect a normal client in Adventure mode and use `/trigger owz_enter` for the preview guide. Inspect the actual route, vertical collision, entrance readability, climbing, submerged passages, lighting and fluids with default textures at player eye height.

No build runs simply because the pack is enabled. There is no dependency on WorldEdit, a previous save, or any Java mod for placing the slice. A game save produced after import is still a dedicated test artifact; the exporter does not certify runtime load compatibility, map quality, mob encounters, PvP, economy, multiplayer playability or any unseen areas. The final validation is real server log plus client traversal of the authored slice.

References: [Mojang 1.21 pack format 48](https://www.minecraft.net/en-us/article/minecraft-java-edition-1-21); world preset `data/origins_zero/worldgen/world_preset/void.json` generated in the pack.
