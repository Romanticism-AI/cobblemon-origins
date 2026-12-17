# Canonical-intent Stormlee Sanctuary

Stormlee is a sheltered working court, not a recolored Stillwing. It uses a low folded copper weather-foil, a heavy broken basalt shoulder with five actual daylight filing slits, and a sheltered side next to an asymmetrically lit weather altar. The camera from the dry arrival pad can see the ceramic weather gauge; no spawned lightning, fluid, rails, gravity-dependent objects, or imitation of the experimental Lab architecture. A bench and exit desk have separately supported feet positions, not invisible teleport points.

| Use | Macro feet (x, y, z) |
|---|---|
| 5×5 dry spawn proposal; yaw 180 toward altar | (672, 79, 290) |
| Rain Gauge | (666, 79, 290) |
| Stormkeeper Bench | (677, 79, 289) |
| Levee Desk | (678, 79, 301) |
| New edge / old edge | (672, 76, 320) / (672, 76, 321) |
| Exact Stormlee–Reedglass proof START | (672, 78, 336) |

The shelter occupies only x=660…684, z=274…320 and therefore leaves the western neutral link's agreed x≤656 reserve untouched. It also strictly shares zero X/Z columns with the inherited twelve Stormlee–Reedglass authored jobs.

    python3 world-zero/continental/stormlee_court.py       --mask /path/to/Continental-Masks.json.gz       --approach /path/to/stormlee-reedglass       --out build/stormlee-court

Build output: one sparse mask-bound dry-world job and exact geometry proof. The native sparse compiler parser is run using the real territorial mask; source stage count and mask and zero column overlap are verified. Proof checks a 5×5 full-block floor with four blocks of headroom, continuous 3-wide dry approach, 46 steps both directions to inherited START, 80 proven retained route samples, three reachable service feet, and direct player-eye rays to weather altar and folded exit foil. These are static proof results, not gameplay, spawn setup, teleport activation, signs, or a Minecraft client test. Leave the realm dormant until the matching canonical activation and gameplay are explicitly verified separately.
