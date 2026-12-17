# Rushwater Flats and Ashford Ember Scrape: exported terrain only

The approved catalogue pins Spearow for Rushwater and Numel for Ember Scrape,
but both records are explicitly habitat-only. Frostpine's disposable native
pilot permission does not extend to either realm.

    python world-zero/wildlife/audit_counterpart_habitats.py \
      --catalog "$E/catalog.json" --routes "$E/continent/Continental-Routes.json" \
      --hunts "$E/hunts" --geometry "$G/Geometry.zip" \
      --verification "$G/Region-Preview-Verification.json"
    ORIGINS_CANONICAL_ROOT="$E" ORIGINS_COUNTERPART_GEOMETRY="$G" \
      python world-zero/wildlife/test_audit_counterpart_habitats.py

This reads the previously native-decoded archive against its digest, pinned
sparse jobs, and approved catalogue. It compares every candidate's footing
and three-block clearance, plus the Field Signs observation stands. It
enumerates flat 3×3 layouts and which are over four blocks from both stands.
The latter is comparison with Frostpine spacing, not a new placement rule.

The reviewed archive had 84/2 exact candidate feet in Rushwater/Ember Scrape;
33/2 had native 3×3 clearance, and neither Ember candidate met the all-stands
separation check. No datapack, encounter, AI, or world change is made or
claimed. A separate review must cover actual placement and Cobblemon behavior.
