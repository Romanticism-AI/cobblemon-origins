# Whiteout Roost: column-disjoint threshold and arrival chamber

**Use this build instead of the earlier whiteout_gate.py for any strict macro compiler.** That earlier preview reused 87 existing X/Z columns without changing their authored voxels. This lower lee branch writes zero prior X/Z columns. It follows the existing dry rim from the macro waypoint (−694,166,−2330) down to native feet (−683,155,−2329); a final eastward level step enters the newly built area at (−682,155,−2329). No old columns are carved, overlaid, or repaired.

| Point | Coordinate (feet) |
|---|---|
| Existing route waypoint | (−694,166,−2330) |
| Last old / first new | (−683,155,−2329) / (−682,155,−2329) |
| New split lintel | (−673,155,−2329) |
| Dry leeward court | (−663,155,−2329) |
| Furnished arrival hall | (−641,159,−2329) |
| Rear arrival position | (−626,159,−2329) |

Architecture: one split ice/stone overhang against a heavy north moraine; low retaining wing and repair bench in a real outdoor lee yard; then a rising compression throat changes scale to a 12–13-block-wide, ribbed, copper marker-lit arrival room with storage and a closed rear partition. The closed partition means the room does not falsely open into the void. It is arrival architecture, not a guardian chamber. The two separated light cues face arrival and return.

    python3 world-zero/continental/whiteout_gate_disjoint.py       --mask /path/to/Continental-Masks.json.gz       --cirque /path/to/iceglass-whiteout       --out build/whiteout-gate-disjoint

Proof: bitmask provenance for 9 earlier jobs, strict additive column set, preserved 80 sampled authored approach positions, 42 existing walking steps to the seam, 99 steps total in either direction to the finished rear arrival, three 5×5 dry pads, 3-wide full walk after the single seam, and arrangement-specific eye trace tests. Run on the same independently built macro mask and cirque job directory; outputs remain offline sparse-job JSON and a proof. No spawn, binds, deployment, dungeon gameplay or Minecraft-client claims. Existing cirque descent is navigable but not yet separately signposted; confirm approach framing in game.
