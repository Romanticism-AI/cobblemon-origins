# ORIGINS: Field Signs for the canonical hunt pockets

This private, dormant datapack **adds a scout action, not a spawn or aggression system**. An issued Adventure character of the local realm can read a ground clue and check whether the area's species is roaming within 12 blocks of that sign. It doesn't point at an individual or imply a clear line of sight; absence means no eligible native entity detected at that moment, not an empty spawn table. It never alters animals, starts battles or issues rewards or XP.

| Pocket | Site feet coordinates | Reading |
|---|---|---|
| Frostpine Hollow | `-1294 105 -455`, `-1276 105 -440` | Snow beds and low ledges; look for Swinub and avoid crowding them. |
| Rushwater Flats | `925 70 571`, `942 70 576` | Dry ledges and the bend; look for territorial Spearow from the bank. |
| Ashford Ember Scrape | `-1004 87 619`, `-1012 86 623` | Shaded rock benches; look for Numel without blocking the retreat. |

Read with `/trigger owfs_read` within about one block of a sign, with a six-second in-game cooldown. Clues differ at the two stands; the read reports actual local presence only if the pinned Cobblemon root NBT identifies an eligible live specimen. No owner, trainer, fainted entity or specimen in a battle counts. The text describes approved behavior design; this pack does not change native Pokémon AI. Tools, loot, registry spawns and combat are out of scope.

## Private package and regression path

Build from evaluated canonical inputs:

```sh
python world-zero/wildlife/canonical_field_signs.py \
  --catalog "$B/catalog.json" --routes "$B/continent/Continental-Routes.json" \
  --hunts "$B/hunts" --out "$B/ORIGINS-Field-Signs-OFF.zip" \
  --parser-fixture "$B/Field-Signs-PARSER-DO-NOT-INSTALL.zip"
ORIGINS_CANONICAL_ROOT="$B" python world-zero/wildlife/test_canonical_field_signs.py
```

The stock parser fixture substitutes only three Cobblemon type selectors with an existing vanilla type and strips auto-run tags. It validates commands, not native behavior, and is **not** a deployable substitute. Install only the native experiment into an isolated Fabric instance that already contains the canonical map and birth/arrival pack. The operator may arm the feature via `origins_field_signs:operator/arm` only once that canonical gate is ready. Coordinates, exact support blocks and clearance are rechecked. Reload or disarm clears queued requests. To prove the live trail, have admitted clients from each realm check a matching sign with and without a native nearby specimen, then verify no owned, fighting or fainted specimen counts. No authenticated client was used to build this package.

### Retreat directions
Reading a sign also gives terrain-checked checkpoints: Frostpine mouth or rear
seam, Rushwater entrance or second bank, or Ember Scrape's internal regroup
ledge. The ledge is not an exit. Each route is solved over actual pinned dry
sparse voxels with one-block steps and clear headroom; changing an endpoint's
proof is rejected. At read time every support and clearance witness must still
match, and every route chunk must already be loaded, otherwise directions are
withheld. Follow the listed X Y Z checkpoints in order. These are terrain
directions, not safety guarantees or native AI controls.

### Realm entitlement and population boundary

Signs acknowledge the shared canonical tool-issuance marker, the matching
realm-specific tool marker and a recorded local gathering rank of at least one.
Previously, checking only Articuno's marker barred legitimately issued Zapdos
and Moltres characters from their own stands. The correction does not alter
tool issuance, arming, terrain witnesses, retreat checks, or species selection.
An Articuno-issued marker cannot substitute for the local Zapdos or Moltres
marker, even on the corresponding stand.

| Habitat | Native species identity | What this private pack provides |
|---|---|---|
| Frostpine Hollow | Swinub | OFF observation gate. The separately built one-shot Swinub pilot is not bundled. |
| Rushwater Flats | Spearow | OFF observation gate, exact terrain and ecological audit only; no native encounter authorization. |
| Ashford Ember Scrape | Numel | OFF observation gate, exact terrain and ecological audit only; no native encounter authorization. |

The other registry entries are design/roster evidence, not automatically
placed populations. No species is spawned by this pack, and native presence
still needs a real qualifying entity at runtime. A clean build does not
establish admitted client interaction or a combat test.

### Optional Field Intel preview

Build with `--enhanced-private-preview --out ORIGINS-Field-Intel-OFF.zip` and
select it **instead of**, not alongside, the canonical Field Signs pack in the
disposable Fabric test. They intentionally share the same registration and
operator switch. The default build remains byte-compatible. At a sign, this
edition gives territory-aware approach advice and distinguishes a free
specimen from a nearby already engaged wild specimen or no sighting. When
both exist the free sighting wins. Owned, trainer-marked, and dying specimens
are excluded from both reports. This is guidance from the existing habitat
design, not an AI change, battle invitation, or safe-route promise.

The enhanced preview labels the three habitat design bands as **Lv 3
Frostpine Hollow** and **Lv 2 Rushwater Flats / Ashford Ember Scrape**. These
are scouting recommendations from the existing pinned habitat designs, not
a player's admission check or a claim about the level of any detected
Pokémon. The read prompts are clickable on the exact grounded stand
and use the same ordinary `/trigger owfs_read set 1` as a typed reading.
A command queued at one stand cannot read a different stand: the current
terrain witness and prior sign must both match. Each tick clears request
scores for every holder, including disconnected players, and reenables
only eligible living adventurers at an exact sign for the next tick.
With all route witnesses loaded and unchanged, the reading gives the first
dry compass step and its coordinates before the checkpoint list. The first
step does not place markers or change terrain.
