# Iceglass lens observations — private optional exercise

This is an actual optional Java 1.21.1 datapack, not a new geography layer. It queries the existing canonical Iceglass blocks, never replaces or summons anything. It is installed nowhere, has no payout/XP/loot, does not set a general dungeon completion, and never teleports. It is separate from the experimental Lab addon and from Canon's room-readiness controller. Enable only in the approved disposable canonical build.

The exercise begins by looking at the cyan block from the Grounding Shelf. Walk to each side of the actual bifurcated gallery; aim at each closest copper witness from its reading stance. The two lens readings are private and rolled once per exercise. At the finishing rail, compare them and commit an alignment while looking at its copper witness. Identical readings are Parallel; different readings are Crossed. An incorrect alignment retains both readings; walking the exit returns normally. Only an eligible audience can trigger checks. No mob, guardian result, ability unlock or actual permanent reward is implied.

| Stance | Feet | Physical target |
|---|---|---|
| Grounding Shelf | (−1448,123,−1902) | cyan ceramic (−1447,124,−1902) |
| West Lens | (−1456,123,−1890) | copper (−1457,124,−1890) |
| East Lens | (−1444,123,−1890) | copper (−1443,124,−1890) |
| Transfer Rail | (−1430,125,−1870) | copper (−1431,126,−1869) |

Each action uses /trigger owio_use set 1 while looking at the target. At the rail, set 2 to align Parallel or 3 to align Crossed. Attempts are player-local, rate-limited to one every 25 ticks, and time out after 1,800 active server ticks. Trigger requests used away from valid stances are not queued. Processing requires the private gate, armed canonical arrival, a loaded and matching four-site terrain fingerprint, Articuno canonical `owzp_lv` level 6–10 (never the legacy pilot score), expired arrival protection, Adventure mode, Overworld, loaded target and actual floor and eye hit. The gate is reset to zero on every load and pending inputs are discarded; no enabling command is packaged. No XP or level source is added.

    python3 world-zero/continental/iceglass_observation.py       --geometry /path/to/Iceglass-Relay-Sparse-Job.json       --proof /path/to/Iceglass-Relay-Geometry-Proof.json       --out build/iceglass-observation

Pinned authored job/proof checks exactly four floors and 12 air-first eye rays at 0.20-block increments. The command contains equivalent runtime ray-tracing and verifies the physical target again before each attempt. The offline behavior model covers all four bit combinations, both lens requirements, wrong answer, missed aim, anti-spam cooldown, expiry and two independent states. The official 1.21.1 command parser also accepted the exact ZIP as an add-on to the World Zero preset, without running Minecraft. The parser does not prove client view, action execution, or registry loading of custom JSON predicates. Verify those in approved playtest before claiming it works live.

The baked canonical save does not use legacy Lab build or sparse installer scores. This addon does not create them.
