# Iceglass Relay — canonical Level 6 geometry

A physically authored lateral inspection route off the 4–6 Hangingwater approach. Its framework does not copy the Lab relay. No mechanism, guardian, reward, teleporter or install is added.

| Hall | Exact feet | Physical function |
|---|---|---|
| Prism Landing | (−1450,123,−1902) | Ascending stone hood opens to a light seam and a recessed grounding shelf. |
| Split Lens Gallery | (−1450,123,−1885) | Two clear routes skirt opposite sides of a stepped central ice lens and physically reconnect. |
| High Relay | (−1431,125,−1872) | Raised transverse manufacturing room behind a compression turn. Copper witness marks and ceramic transfer strip distinguish it from the arrival rooms. |

Existing Iceglass outdoor TAIL stays (−1456,131,−1926). Dry exterior contacts are available 17 old steps from TAIL on each side: old entry (−1450,123,−1915) → new (−1450,123,−1914), and new return (−1445,122,−1919) → old (−1446,122,−1919). The protected inside walking distance is 140 dry steps in either direction. The separate return follows the east wall back to the outer route, not a teleport or a dead end.

    python3 world-zero/continental/iceglass_relay_canonical.py       --mask /path/to/Continental-Masks.json.gz       --guard /path/to/moraine_rooms.json --guard /path/to/moraine_return.json       --out build/iceglass-canonical

Native sparse job and proof only. The builder rebuilds exact Moraine, Hangingwater and Whiteout legs as strict no-overlap X/Z guards and additionally accepts explicit compiled source jobs to protect. The native parser accepts the exact job and verifies its budgets. Named room stations are dry review positions, not spawned puzzle entities or a promise of tuning. Check the JSON for stances. Nothing here tests real client lighting, in-game challenge design, or placement over preexisting generated substrate.

The west lane has a cyan floor lead; the east lane uses white ceramic. Fixed
light ribs announce the intake and both lens wings without changing their
working stances or the exact blocks targeted by the optical exercise. Four
suspended copper-and-stone assemblies mark High Relay. A continuous cyan floor
stripe and twelve recessed lights identify the return even after it turns
across the ridge. The exporter validates return access from all three halls with
the front lip removed in the test only. No statement is made about ambient
brightness in a live client.

## Focused Iceglass campaign circuit

The private circuit scenario uses the exact previously reviewed terrain
triple, unchanged. It starts at the last signed upper Hangingwater ridge
before the calving descent, passes both old/front contacts, Prism Landing,
the west lens wing and High Relay, then returns along the separate cyan
inspection route and both east contacts. The two exterior legs merge
only on the old trail where they climb back to the original ridge.

```sh
world-zero/qa/gameplay/test_iceglass_campaign_loop.sh EXACT_TRIPLE_REHEARSAL \
  Iceglass-Relay-Geometry-Proof.json REPORT_JSON PINNED_MOJANG_1_21_1 \
  --accept-eula-for-this-fixture
```

The plan derives 127 edges to High Relay and 141 edges back from the
actual signed terrain and exact region bytes. It checks cardinals,
native materials and rise clearance offline. The focused native test
requires grounded player movement from one disclosed setup placement,
four actual first-hit and look-away block rays, the same profile and
gates, and clean shutdown. It deliberately verifies only one lens-wing
route, without activating the separate optical exercise, any dungeon
admission, guardians, rewards, authentication, or a graphical client.
