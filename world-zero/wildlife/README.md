# Native wildlife · private experimental compiler

This package does not include an enabled cohort or an enabled damage rule. Both flags reset to zero when packs reload. Never add the produced experiment automatically to a release. One pack/territory at a time; it shares namespace `origins_wild`. Do not layer it with another Frostpine experimental combat fixture or the same namespace.

| Realm | Source pad (local feet coordinates) | Candidate / response | Status |
|---|---|---|---|
| Articuno | Frostpine Hollow [119,76,307] | Pidgey passive; alternate Geodude defensive fixture | Compiled against composed Shelterwood ground, default OFF |
| Zapdos | Reedfan Bank [235,73,301] | Spearow aggressive territory, proposal | Local only, no world scope or activation |
| Moltres | Cinder Bench [91,51,216] | Numel defensive, proposal | Local only, no world scope or activation |

Stage II registry dB6e4a exact source: Pidgey and Geodude have accepted Bond directions; Spearow and Numel are registered base species with agent-reviewed design, not user-approved numeric enemy kits. This package does **not** update any Bond identity or expose a Pokémon move. For example, the [official Spearow species entry](https://sg.portal-pokemon.com/pokedex/0021/) supports territorial behavior, not the exact scripting implementation.

- **Passive:** no warning/damage function. **Defensive:** the attack advancement checks the actually damaged victim was within four blocks, then records local player provocation only if exactly one local managed specimen can be paired. A distant hit cannot arm a different nearby specimen, and dead players cannot arm a warning. **Aggressive:** a nearby opted-in eligible actor can be warned before any pressure without provoking. The last two use a personal 40-tick warning window, range and unobstructed path; only a separately armed experimental flag can enable the 1 HP collision-safe pressure pulse. Misses, moved-away targets, entry protection, invalid dimensions, logout gaps and independent fight changes clear personal warning. Nothing targets another player from the acting player's input. The warning itself now requires a continuously clear ray to the paired specimen's feet, not merely proximity. Solid or unloaded blocks reset its timer without erasing a recent defensive provocation. This conservative ray can defer a warning on a partly hidden specimen. The managed entity must be alive both when the cohort is validated and when the exact close target is checked; zero Health or a nonzero DeathTime never qualifies for a warning, pressure or return-to-anchor.
- **Leash:** only exact zone-managed unowned Pokémon may return to the checked authored pad. Owner/trainer detection detaches rather than returning or attacking them. Spawning and return share an anchor check: the terrain must still match, and a living non-spectator player (even without opt-in) or another native specimen within two blocks defers placement. A blocked spawn does not spend its cooldown. A blocked return does not teleport or mark the outside specimen valid for warning or pressure. Historical Vanilla replay keeps its separately pinned older behavior. Native auto-battle, moves, aggro, kills, ownership transitions and damage attribution are not certified by this addon.
- **Identity evidence:** pinned official Cobblemon 1.8.4 JAR supports spawn command, uncapturable property and owner metadata; a private server console observed Swinub `Species="cobblemon:swinub"`, Level 3, an `uncatchable` entry and absence of `PokemonOwnerId`. Native compiler checks exactly one matching unowned entity after an empty spawn pocket; NONE may be omitted by the codec. That observation did not exercise native Pidgey/Spearow/Numel combat.
- **Terrain:** exact input digest, world box, realm-built registry, sanctuary inclusion and 24-block buffer are required; bounded loaded return, dry pad or genuine water column, and only passive underwater mode. Other realms are actively refused until there is a coordinated mapping and protection integration. Geometry-only local anchors cannot be promoted to world coordinates.

## Acceptance beyond fixtures
A prepared private instance must have build/realm/entry scores from the platform. Spawn and pressure each require separate explicit operator arm and opt-in player tag. With two authorized players, test defensive provocation by A while B sees no warning, aggressive warnings with independent exit/rejoin, no effect through rock or to protected/non-admitted players, and non-owned isolation. Inspect spawned NBT before tagging; verify native run and cleanup separately. Do not boot another server or change production config from this package. Unit/command parser tests are not proof of native client aggression. The existing stock warning rehearsal includes a paired inert-husk death control (clear the old provocation and never warn again from it); that check is not a Cobblemon battle, and this change does not claim a fresh execution of that rehearsal.

```sh
python3 world-zero/wildlife/test_wildlife_bridge.py
python3 world-zero/wildlife/wildlife_bridge.py --catalog catalog.json --profile reviewed-profile.json --geometry actual-geography.json --private-placement manifest.json --out private-test.zip
```

The [local provocation regression](../qa/evidence/Wildlife-Local-Provocation-Vanilla.json)
observed an ordinary test arrow actually damage the distant inert mock
victim while the nearby mock did not warn or receive provocation. An
ordinary direct hit to the nearby mock then produced its own warning;
intervening walls and native mock death still reset the warning. The
bow, targets and chamber are explicit fixtures, the harm gate stayed
OFF and the player lost no health. This does not activate hunts or test
Cobblemon aggression.
