# Blackglass: east Scoria route survey

The west Basalt Shoulder, old Calcite Rib and Dry Fan remain the three
productive faces. This proof identifies an alternate approach from Ember
Scrape, not new ore supply. No blocks, pickups, gameplay gates or original
coordinates are changed.

| Working name | Candidate host | Dry stance | Authored ground |
|---|---|---|---|
| Ember Fan Apron | −994, 88, 655 | −995, 88, 655 | Tuff on the low apron of the Dry Fan |
| Calcite Tail | −1019, 95, 726 | −1018, 95, 726 | Calcite at the south end of the rib; tuff footing |

These are two pockets of the existing Scoria field, off the central path.
Ember Scrape reaches the first in 37 dry steps. They are 94 steps apart, with
a separate 91-step return to Ember Scrape from Calcite Tail or 180 steps to
Ashford. Reverse paths have the same lengths. The proof does not require
walking through any of the old host or stance columns: all six are blocked
for the alternate route search. Existing work-face access metrics and the
99-step Ashford–Ember connection in each direction are unchanged even with
both new hosts simulated. The proof checks both candidate supports, clear
three-block swing columns, and floor/headroom for every selected path cell
against the published rehearsal's Anvil, not an atlas drawing.

The original fixture has only familiar tuff/calcite terrain at these locations.
If approved in a later terrain or runtime change, a visible exposed face
should use the existing ore block and existing available/recovering cues,
not a new marker language. Check the approach from ordinary player eye
height; this file proves walkable geometry, not that the lone proposed face
already reads as a landmark.

## Why not add two independently productive nodes?

Two basic fittings need six copper; two *initial paid repairs* need eight
completed extractions to make room for the ten-use restoration with 12-use
starter picks. With three shared faces, those are respectively three and
five successful extractions after the first batch. Even five independent
faces would still require three successful extractions after the first batch
for paid repair, while increasing the field's ready stock by **67%**. Articuno
and Zapdos can both reach each player's first wear threshold after three cuts
and currently also have three shared sources. No prices, yields, rarity or
wear should be changed to hide this difference.

A later approval could move or alternate access without increasing stock:
map Ember Fan Apron to Dry Fan's slot, Calcite Tail to Calcite Rib's slot,
retain Basalt Shoulder, and transfer/reuse the same reservation and cooldown
ledger rather than clearing it. At most one productive physical face per
slot; rotation must not occur during a claim or create a second marker,
change the 700-tick recovery, or alter output IDs, quality or tutorial costs.
That improves options for player positioning, not the hard throughput cap.
A true contention improvement should verify two players on real alternating
sites, with one winner per slot, zero wear to a blocked bidder, no reward or
reset on a relocation, and unchanged credits after reconnect or reload.

The present canonical runtime deliberately refuses anything except the exact
three approved productive nodes. The report enforces that refusal. Moving
authority or rotating pool state is intentionally not implemented here.

```sh
python3 world-zero/moltres/audit_blackglass_alternate_lane.py \
  --evidence-root PATH/TO/REVIEWED-SOURCES \
  --rehearsal PATH/TO/ORIGINS-Private-Rehearsal.zip > alternate-lane.json
```

## Separate OFF replacement candidate

The canonical 3-face compiler and ZIP are not changed. The private replacement
compiler below adds the two reviewed aliases only when both the original
site evidence and exact Anvil-backed survey match their frozen hashes.
It emits the **same namespace** intentionally: do not install it beside the
canonical Blackglass pack. Neither pack nor either face gate is armed by
loading this candidate.

```sh
python3 world-zero/moltres/blackglass_alias_candidate.py BlackglassAliasCandidate-OFF.zip \
  --evidence-root PATH/TO/REVIEWED-SOURCES \
  --reviewed-survey alternate-lane.json
```

Ember Fan Apron uses Dry Fan's owner, strike, quality, and recovery holder;
Calcite Tail uses Calcite Rib's. Both faces submit to the original slot's
inventory insertion and single commit, not to a cloned harvest reward.
Particle emission runs after all physical interactions have been resolved for
the tick, so related faces share ready/recovering predicates even when the
alias finished the cut. Existing item identity, lease, wear and cooldown do
not change. Aliases stay off separately until both physical footprints are
reviewed and explicitly armed; an offline no-player placement checks all
footprints first and may place ore only in empty air. Separate alias disarm
does not reset the underlying claim or cooldown.

Exact same-tick arrivals are resolved in command order: canonical face
before alias. This is deterministic, but not a timestamped comparison of
network packets. The first face **accepted** by the server owns the same
global reservation regardless of which face the second player uses. A
returning owner can continue within the original lease even from the other
face; both faces still observe the original per-player swing throttle.
A failed delivery consumes nothing and leaves the claim active.

Tests check provenance rejection, the original ZIP byte hash, identical
visual predicates after actual settlement, and an offline two-actor contract
model with both physical faces, failed delivery, a single accepted harvest,
shared renewal, and later reverse ownership. The candidate has not been
loaded on a server or played with two clients.

The separately reviewed hosted five-role rehearsal is also admitted, but only
with its own exact survey and replacement ZIP. The archived geometry audit
checks each retained floor and route witness; the hosted replacement differs
from the local replacement only in its provenance JSON. Never cross-pair
a local survey/pack and a hosted rehearsal.
