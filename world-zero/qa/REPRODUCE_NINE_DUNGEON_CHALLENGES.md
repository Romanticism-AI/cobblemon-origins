# Reproduce the nine-dungeon OFF review

This independent builder rebuilds the controller, all nine challenge
providers, and the unchanged historical Reedglass dependency from
source. The exact review ZIP, leaf packs, official parser totals and
SHA-256 are pinned, not recomputed as new approvals. It runs no game
lifecycle, network fetch, authentication, mounting or reward code.
The repository's regular production and historical pack compilers
remain unchanged.

Provide a local JSON mapping of these exact keys to source files:

- `dungeons`: folder with `Starter-Placement-Manifest.json` and its
  nine canonical sparse jobs and geometry proofs
- `original`: original late three-realm review ZIP (`3fbdcd38…`)
- `historical`: exact 865e private rehearsal rebuilt or retained as
  documented in [HISTORICAL_865E](history/HISTORICAL_865E.md)
- `wheel`: Moraine Runner Wheel V4
- `counterhead`: Reedglass Counterhead
- `deadKiln`: Cinderline Dead Kiln V3
- `transfer`: Iceglass Transfer Bank
- `canopy`: Fulgar Bus Canopy
- `crane`: Blackglass Crane
- `wing`: Whiteout Frost-Vigil Wing
- `splitCrown`: Thunderhead Split Crown V3
- `apse`: Ashen Crown Rekindling Apse

Each original geometry compiler also validates the complete source
archive hash; do not substitute updated terrain. Use the exact stock
World Zero core ZIP and official local Minecraft server JAR:

```sh
python3 -B world-zero/qa/build_nine_dungeon_challenges.py \
  --inputs nine-dungeon-inputs.json \
  --core ORIGINS-World-Zero-1.21.1.zip --server-jar server.jar \
  --java java --output ORIGINS-Nine-Dungeon-Challenges-DO-NOT-INSTALL.zip
python3 -B world-zero/qa/test_nine_dungeon_challenges.py \
  ORIGINS-Nine-Dungeon-Challenges-DO-NOT-INSTALL.zip
```

Acceptance is exactly
`18e5df6409aaf82f4792c9ee0c32c21cc4ee5d835df8cc97cb7c4be0d6be7a0b`.
The test refuses an absent or modified historical dependency and an
extra controller. The parser prepares official classes and validates
commands only; a green build does not certify a human play-through or
the authenticated alpha.
