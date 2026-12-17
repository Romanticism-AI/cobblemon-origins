# Cinderline Quarry, L3 technical dungeon interior

This is an authored dry interior off the canonical Moltres Ashford–Quarry corridor, not a replacement for it. Enter at the split outcrop above the route milestone. Survey Cut retains cut faces and two narrow day shafts. Split Tram preserves a floor-to-ceiling rock median and broad trolley bends. Dead Kiln widens to a dark roofed hall, with the old chimney stack kept solid and the actor candidate separated from the combine marker. Six flush survey lamps mark the cut; a suspended copper gantry spans the tram loading floor; twin blackstone exhaust flues identify the kiln. A continuous cyan roof seam with 13 spaced lights identifies the independent return tunnel. No fixture takes up standing clearance or changes prior floors, and sight rays from each chamber decision point reach every local lamp. Each chamber has its own connecting doorway to the physically separate return gallery; no teleport, false dead ends or one-way drop is needed. Geometry only: there is no entity, encounter, gate state, profession reward, hazard immunity, client test or faction activation.

    python world-zero/moltres/cinderline_interior.py \
      --mask /path/to/Continental-Masks.json.gz \
      --ashford /path/to/exact/Ashford-job-folder \
      --quarry /path/to/exact/Quarry-Drifts-job-folder \
      --output /new/path/cinderline

The two reviewed source sets are hash-bound. The output is one dry sparse job and a proof with precise role markers and the two actual old-road joins. All legal player routes are measured over authored floor, height and headroom. Independent chamber tests close the entrance/main gallery chokes in the offline graph, traverse the separate return mouth before using the existing exterior, and verify the corresponding reverse. The exposed shafts are intentionally limited, not evidence of a lit game client. Run the sparse compiler and offline Anvil decoder if moving to an authorized disposable test; never copy regions into a live save.
