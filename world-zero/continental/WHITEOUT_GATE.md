# Continental Whiteout Roost threshold

A separate additive macro-scale structure, not the old Lab coordinate or a spawn. Route eye line approaches along the real Whiteout cirque and enters an asymmetrical lee notch: a cold north rock face, an inset strip of three ice ribs, split overhang and broken south retaining side. The drafted leeward court has functional bench/storage against the side so the middle stays clear. The return view picks up a lantern below the cantilever, not an artificial tunnel closure. There is no fog overlay, teleporter, encounter, sign entity, installation, or hidden spawn flag.

Native feet/support contract:
- Existing macro approach anchor (−694, 166, −2330), arrive from southwest and walk east.
- Threshold (−686, 166, −2330), eight blocks inward.
- Leeward Court (−668, 166, −2330), central dry 5×5 ready pad.
- Future inner socket (−660, 166, −2330), east face, dry x/y/z endpoint. No interior continuation exists past this edit; do not activate an encounter here or treat the east edge as safe beyond the defined socket.

Local authored reserve x 0…34, z −8…7, y −11…17 from that exact route anchor. Hard limit actual coarse-mask chunks checked by the exporter. All walking support is full blocks at Y165. The only narrow seam is the pre-existing route approach before the gate; beyond local x6 the whole centerline ±1 is dry with three blocks of headroom. The roof changes section between threshold and vestibule, rather than repeating a tunnel. Lanterns and office props are off center. This is a small physical shell, not a completed capstone dungeon.

From repository root:

    python3 world-zero/continental/whiteout_gate.py       --mask /path/to/Continental-Masks.json.gz       --cirque /path/to/iceglass-whiteout       --out build/whiteout-gate

The cirque directory must contain the nine exact authored sparse jobs and approach proof produced independently by the macro builder. The script checks mask provenance, route anchor, lack of overlap, prior route standability, new walk in both directions, 5×5 court, arrival/reverse eye traces, and round-trips the sparse result. Existing positive voxels are byte-unchanged; the build skips old cells rather than carving through them. Unspecified cells are air **in the planned sparse lab**; verify any future Minecraft substrate/real chunk overlaps before binding the endpoint. No pack is installed or emitted as runnable server behavior.
