# Quarry Drifts, dry Moltres corridor

The next authored land leg continues from Cinderline Quarry across the Haul Basin to the approach at Blackglass Hoist. It joins the exact Ashford job set at a natural low exposed edge; the previous 39,007 authored columns remain byte-for-byte source inputs. Behind the west bend, layered dry Quarry Drifts expose calcite as a belt rather than a collectible marker field. The optional prospecting bench ascends two cuts and rejoins the road. Beyond it a separate ledge overlooks the haul path. High beds at Blackglass expose hard dark stone, while real side turns give the last incline an alternative to a uniform graded ramp. Quarry surfaces and remnants are authored voxel geography, not resource spawn, mechanical hoist, combat or NPC activation. The proposed cross-country Cinder Rim bypass is not this bench loop and is not built here.

    python world-zero/moltres/quarry_drifts.py \
      --mask /path/to/Continental-Masks.json.gz \
      --ashford /path/to/verified/ashford/output \
      --output-dir /new/path/quarry

The input Ashford folder must have its twelve raw jobs (the proof file is ignored for the input digest). Its sorted path/content signature is pinned. The script emits sixteen private sparse-job inputs and quarry-drifts-proof.json. Use the same mask to compile each via world-zero/sparse_world.py with a distinct output folder and archive filename. Do not add these archives to a live save. The older Redwash job stays separate. Exact candidate coordinates and stage ordering are offline only; neither first-arrival nor realm membership is affected.

The output includes independently searched outward and return routes over actual collidable solids, a continuous four-neighbour line with headroom, and the three individually reachable reference faces. Counts represent authored blocks and offline voxel access, not player observations or a full world. The unbuilt surrounding land, gameplay and level-gated facilities require separate implementation and client verification.
