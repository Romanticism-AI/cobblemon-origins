# Quarry Drifts — mid-route L4 warm lee V3 (OFF)

A direct additive review on the exact combined physical Cook/starter map 02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7. It is not a new arbitrary named micro-place detached from the map: the actual Cinderline Quarry → Haul Basin old reciprocal route is 1,390 edges. The old road midpoint (-2049,88,1605) lies 700 old dry edges from Cinderline. The east slope has an actual unoccupied Moltres-mask shoulder; an irregular rooted warm basalt lee now connects to two existing eastern road contacts. Proposed F065 Charmander L4 is geometry only, as the canonical cohort proposes sheltered warm stone ledges.

V1 was too generic grey/bright floor. V2 improved material/overhang contour but its top stood at y83 while bed feet y77, a six-block potential fall. V2 is rejected for circulation safety. V3 retracts the projecting reachable shelf and sets the natural thermal ridge back behind a low two-block stepping buffer. The vertical mineral seam is narrow and physically rooted. Native stance proof tests all 16 cardinal/diagonal reachable neighbor stances around the 3×3 bed; maximum direct drop into bed is 2 blocks, and no elevated reachable platform sits over the bed. Independent changed-packet decode additionally verifies top elevations of the full 5×5 bed ring. Special class movement/exceptional fall physics are not authenticated.

All old native voxels retained, all 6,404 old local stance distances from each of native road midpoint/north/south origin exact. 1,090 new columns, 1,075 reachable, 13,095 additions, 204 old physical root contacts, 6 new packets in the 10 changed packet set. Bed (-2004,77,1609), observation (-2009,78,1605), exact 3×3 smooth basalt clear volume, 6.777-block eye ray; midpoint→bed 59, midpoint→observer 50, bed→observer 9, independent north/south retreats 26/44.

Reproduce the exact parent and direct V3 candidate:
```
python -B world-zero/moltres/quarry_drifts_final_warm_lee_v3.py PARENT.zip MASK.json.gz CATALOG.json CANDIDATE.zip CODEC.zip
python -B world-zero/qa/verify_quarry_drifts_final_warm_lee_v3.py PARENT.zip CANDIDATE.zip SIGNED-ROUTES.json
python -B world-zero/qa/verify_anvil_with_minecraft.py CODEC.zip --server-jar SERVER.jar
```

Visual HOLD: stock-textured actual views show more continuous natural hill silhouette and no bright flat floor, but terrain still has generic gray shelves, rough recess and unfinished horizon. These are not native client screenshots. No hunt activation, wild spawn, drops, resource, runtime, or player approval.
