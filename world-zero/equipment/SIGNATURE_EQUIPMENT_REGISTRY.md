# Full Stage II Signature Equipment design index — OFF

The exact v0.22 design JSON has 90 canonical linked roots but only 77 structured equipment rows (F014–F090). The separately published v0.21 early annex has named pieces and specific pages; the compiler transcribes only recoverable facts and preserves the boundary between that historical evidence and exact v0.22 family approval. The older broad equipment TSV contains evolved pieces and superseded class/motif names, so it is not used as an alias or source of current authority.

All 90 families now have at least one slot-resolved design. There are **106 named pieces** (77 structured later pieces and 29 earlier pieces), **102 resolved design descriptors**, and four explicitly unavailable rows. The resolved count by canonical family role is Guardian 20, Hunter 18, Mage 17, Priest 16, Rogue 15, Warrior 16. These are piece counts, not class availability, item balance, or required progression. Default Guardian equipment remains unavailable; the separate private class fixture does not authorize it.

| Held row | Missing evidence |
|---|---|
| Decoy Balloon | The exact annex calls the physical piece off-hand and the action Balloon Decoy. The ten-slot schema has no generic off-hand kind, so it is not silently promoted to a Shield or Relic. |
| Crownfin Sword | The archival weapon slot is recoverable, but the name is explicitly unratified. Crown of the Karp remains the archival headpiece; the alternative Crown of Defiance is not an alias. |
| Resonant Bell | Named in the annex, but the exact ten-slot kind is not documented there. |
| Wraithsilk Mantle | Named in the Frillish redesign, but its exact ten-slot kind is not stated. |

Role, family, species, Pokémon types and realm distribution come from the exact standard-root registry. Affinity fields describe a future requirement for independent account affinity and an owned exact standard-root Bond, not a grant. Both ring positions are explicit; no player can equip a row from this manifest. The optional three signature recipe pilot identifiers and provisional grades agree with the separate reviewed source; no other grade is invented.

Each resolved row reserves a pure namespaced draft key and 102 distinct numeric model slots plus 102 immediate fallback sentinels on an otherwise unassigned neutral carrier. The exact stock runtime (18 server / 2 client packs) and the locked V5 review (20 addon positions) are audited for stock carrier or dispatcher ownership, custom-model assignments and range-dispatch cutoffs. The audit is scoped to those exact ZIPs, not arbitrary installed packs. These are only future representation reservations; no model/texture binding, weapon attack, class restriction enforcement, sender, drop, recipe, or acquisition path ships with the manifest. Draft descriptors contain no owner, serial, issuance or custody epoch and cannot produce real equipment evidence.

Historical Rift Ring remains exact: amethyst shard 427007 for the old offhand prototype, with no real issuance and no matching draft alias. The new ring design key has a distinct draft reservation; old model, assets and commands are untouched. Evolved items, historical artifact names and unrelated old model IDs are never accepted as current signatures simply because they are similar.

```sh
python3 -B world-zero/equipment/signature_equipment_registry.py \
  --catalog /path/to/exact-v0.22.json --runtime /path/to/exact-stock-runtime.zip \
  --v5 /path/to/exact-Lockbank-V5.zip --out /path/to/SIGNATURE-DESIGN-OFF.json
python3 -B world-zero/equipment/native/verify_signature_design_codecs.py \
  /path/to/SIGNATURE-DESIGN-OFF.json /path/to/exact-Mojang-1.21.1.jar
ORIGINS_STAGE_II_CATALOG=/path/to/exact-v0.22.json \
ORIGINS_CURRENT_RUNTIME_ZIP=/path/to/exact-stock-runtime.zip \
ORIGINS_LOCKBANK_V5=/path/to/exact-Lockbank-V5.zip \
  python3 -B -m unittest discover -s world-zero/equipment -p test_signature_equipment_registry.py -v
```
