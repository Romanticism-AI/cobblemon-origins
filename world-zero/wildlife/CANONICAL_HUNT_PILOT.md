# Frostpine: private native Swinub pilot (OFF)

This companion to Field Signs intentionally covers **one** validated ecological case.
It requests one native level 3 uncatchable Swinub at the existing Frostpine bed.
Zapdos and Moltres have habitat evidence only; do not use this to promote them to native encounters.
The pilot does not automate spawning, assign custom aggression, start fights, modify
Pokémon, or issue items/XP. What ordinary native interactions do is not validated
by this datapack. Never install this pilot on the campaign or a shared world:
use only a separately authorized, freshly disposable canonical Fabric/Cobblemon test.

1. Build the separate native ZIP from the exact reviewed catalogue, route manifest
   and hunt receipts. The optional syntax fixture must never be installed.
2. In the disposable server, after canonical arrival is armed, use
   `function origins_frostpine_pilot:operator/arm` and explicitly opt in one
   issued Articuno tester (shared issuance + local Articuno tool) with `tag <tester> add owhe.opt_in`.
3. At the exact stand near `-1294 105 -455`, the player may request
   `/trigger owhe_request`. A live player, actual stand and all nine checked berths,
   the Overworld and four-block separation from the bed are required; an existing
   Pokémon within eight blocks blocks the attempt. The floor and clearance must
   match all loaded check points. A refused request explains whether changed or unloaded terrain, visitors, or another Pokémon blocked the bed; these checks never spend the one-shot budget, and an eligible tester can retry.
4. Record the result with `scoreboard players get #pilot owhe_result`.
   The count must be exactly one matching uncatchable native specimen at the exact bed.
   Independently check native NBT and no unrelated specimen/owner changes. Do
   not claim authentic player or combat validation from command parsing.
5. Disarm with `function origins_frostpine_pilot:operator/disarm`, remove the
   tester tag, and dispose of the copy. One spawn command attempt permanently
   spends its budget in that save, even if native spawn fails. Reload does not
   restore the budget. The pack neither tags nor removes existing Pokémon and
   deliberately does not forcibly clean up the observed specimen.

```sh
python3 world-zero/wildlife/canonical_hunt_pilot.py --catalog "$E/catalog.json" \
  --routes "$E/continent/Continental-Routes.json" --hunts "$E/hunts" \
  --out /tmp/Frostpine-Pilot-OFF.zip \
  --parser-fixture /tmp/Frostpine-DO-NOT-INSTALL.zip
ORIGINS_CANONICAL_ROOT="$E" python3 world-zero/wildlife/test_canonical_hunt_pilot.py
```

The offline stock parser sees inert native spawn and registry substitutions with
no hooks; this proves syntax/structure, not Cobblemon behavior.
