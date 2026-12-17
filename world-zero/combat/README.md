# Articuno 1–3 | Hunter pilot
This opt-in separate format-48 datapack works with the World Zero overworld and platform gates, not the old world. Requires the platform's built state, durable realm score and `owz_entry_safe`. Add it via platform addon support, never replace the base terrain datapack. No Minecraft launch or EULA acceptance is required to compile.

- Enroll at Stillwing's **Trail Desk** (`/trigger owzc_input set 2`). The first credited **Moraine Watcher (training)** defeat grants level 2 and the supervised **Pidgey Bond** pilot. The Watcher is an explicitly temporary vanilla stray, not a claim of an integrated wild Cobblemon species or Pidgey capture. Ordinary melee works without borrowing a class kit.
- Use Quick Attack in the field (`/trigger owzc_input set 3`): 5 tick cue, sixteen 0.25-block swept samples, 1.2-block path; floor and standing footprint must stay legal. One physical hit per eligible Watcher swept with no arbitrary target count; ordinary player attribution and 160 tick cooldown. Damage baseline of 4 is provisional, not balanced.
- Three eligible personal defeats reach level 3. Close the report once at Trail Desk (`/trigger owzc_input set 4`); durable enrollment, level, bond and credit in the save. No repeatable ORIGINS token/loot and no unapproved economy changes. `/trigger owzc_input` displays the menu.
- Scope: one class, one family pilot, one Bond action, one outdoor foe, one bounded ledger. **Not implemented here:** Keen Eye, remaining Pidgey skills, full Bond negotiation/individual creature, profession/currency, PvP, other classes or 90 native creature kits. Other characters retain their own progress.
- An authored geometry JSON and explicit manifest seal the encounter to an approved clear spawn pad outside Stillwing. Validate exact composed blocks before building. Live-client acceptance requires independently walking the real map into the field, exercising cooldown and walls, testing kill attribution with two players, dying/rejoining, and confirming the terrain protection gate prevents cross-boundary combat. Do not claim Minecraft validation from generated commands.

```sh
python3 world-zero/combat/test_combat_pilot.py
python3 world-zero/combat/combat_pilot.py \
  --geometry path/to/actual-articuno-district.json \
  --manifest world-zero/combat/frostpine-training.json \
  --catalog path/to/design/stage-ii/catalog.json \
  --out ORIGINS-Articuno-Hunter-Pilot.zip
```

Manifest backend must explicitly select `vanilla_training` for a temporary, opt-in Watcher fixture. No fixture or specialty is enabled in the regular sanctuary launch. `cobblemon_experimental` additionally requires `--allow-native` and an explicit approved Articuno base species `swinub`, `sneasel` or `snorunt`. Native hook compiles a delayed `/spawnpokemon` command and exact unowned/uncatchable NBT guard. It does not guarantee natural aggression or wildlife encounter balance. Verify actual spawning, damage, ownership and XP with exact Cobblemon before enabling. The downloaded official 1.8.4 Fabric Jar was inspected: `SpawnPokemon` registers `spawnpokemon` via `PokemonPropertiesArgumentType`, `UncatchableProperty` exists, and species configs are bundled. This is compatibility evidence, not server/client execution.
