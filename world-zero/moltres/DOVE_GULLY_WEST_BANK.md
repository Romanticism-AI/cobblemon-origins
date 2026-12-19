# Dove Gully: west-bank terrain candidate

Dove Gully stays a passage, not a hunt or a point of interest. The signed road
crosses an incised ash corridor. Looking west exposed the abrupt outer edge of
the authored terrain. This candidate adds the low toe of a dry channel, a
broad talus slope and its distant west shoulder. An offset saddle preserves
a break in the skyline rather than making two parallel walls.

No existing block column, trail height, landmark, loot, spawn or runtime
selection is edited. The job is not included in the public or private runtime
assemblies. The combined file below covers only the Ashford corridor; the full
private-alpha Anvil host is not verified. Do not import it over an existing save.

## Rebuild the scoped offline candidate

    T="$(mktemp -d)"
    C="$T/continent"
    B="$T/corridor"
    python world-zero/build_continent_stage.py --output-dir "$C"
    python world-zero/moltres/ashford_channel.py \
      --mask "$C/Continental-Masks.json.gz" \
      --redwash "$C/Redwash-Quarry-Sparse-Job.json" \
      --proof "$C/Redwash-Quarry-Seam-Proof.json" --output-dir "$B"
    python world-zero/moltres/dove_gully_west_bank.py \
      --mask "$C/Continental-Masks.json.gz" \
      --redwash "$C/Redwash-Quarry-Sparse-Job.json" \
      --redwash-proof "$C/Redwash-Quarry-Seam-Proof.json" \
      --route-receipt "$B/ashford-corridor-proof.json" --out "$T/bank"
    python world-zero/platform/offline_anvil.py \
      --mask "$C/Continental-Masks.json.gz" \
      --job "$C/Redwash-Quarry-Sparse-Job.json" --job-dir "$B" \
      --job "$T/bank/dove-gully-bank-job.json" --output "$T/Dove-Gully-Corridor-Anvil.zip"
    python -m unittest discover -s world-zero/moltres -p test_dove_gully_west_bank.py -v

The route receipt must match SHA-256
`accb8a11330ad05c3afcb207263fa34109f144886d063d9bc0e1048c103fd606`.
The generated sparse job SHA-256 is
`b7d04dcdb9a8c08dbaeabe679c89d93ce83545fa63cfecef5a98918840b72b2a`.
The 14,964 new columns add 134,676 dry blocks and preserve all 46,132 old
columns. The route checks compare 49 cardinal surface distances in the
modified stretch, including reverse trips; all three existing authored
routes retain their original floor and headroom.

Within a 140-block cutoff, 38 of 45 west-side bearings previously missed
solids after crossing unbuilt space. With the candidate, 38 of 45 hit solid
ground without first crossing unbuilt columns, including all five central
bearings, and 31 hit the new bank. All 45 east-side bearings and their exact
hit distances are unchanged. The seven other west-side bearings still miss
through unbuilt terrain: six are side angles at all three pitches, and one centered rising view
also misses. In concrete terms: all three pitches at yaw −15° from stop −22,
all three pitches at yaw +15° from stop −10, and the +6° central-yaw view
from stop −10. The two horizontal and two descending side misses cannot be
dismissed as sky. These are geometric eye rays at ordinary standing height,
not an in-client visual approval.
