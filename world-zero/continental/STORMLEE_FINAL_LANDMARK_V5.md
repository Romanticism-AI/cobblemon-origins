# Stormlee Sanctuary — V5 processional court, OFF

This is a direct alternate architectural review on the exact f410 guarded Ashford predecessor, not a composition on V3 or V4. It expands **vertical and visual breathing room only** within the existing sanctuary, no terrain footprint addition, realm expansion, or relocation of the respawn/service court.

The existing covered passage had an actual low solid roof cutting off the frontal bird silhouette. V3 made the bird-like crest more readable but its crown was clipped at the longer native stance. V4 opened the central passage and added a high stone/copper wind arch on existing side footing; its comparison revealed old timber supports that now looked purposeless. V5 uses those occupied supports for a continuous narrow longitudinal east gallery, tie beams, cut stone cover, copper gutter. The central court stays open and the arch leaves an uninterrupted eye route toward the existing altar. The original first-spawn eye and long native witness station both have all five direct crown, eye, beak and wing first-hit rays.

Native local proof: same 11,158 reachable stance addresses and distances; exactly preserved original 5×5 spawn floor plus four clear layers, original yaw, five service distances, four altar and two exit ray datums. Every remaining and new local roof block is connected to original court level; no removed cell within the cardinal, diagonal or overhead ±2 interaction envelope of any old reachable stance. This does not model exceptional class movement or authenticated play. Four native terrain packets touched; no other geometry changed.

Reproduce independently (all exact inputs and outputs pinned):
```
python -B world-zero/continental/stormlee_final_landmark_v5.py PARENT.zip CANDIDATE.zip CODEC.zip
python -B world-zero/qa/verify_stormlee_final_landmark_v5.py PARENT.zip CANDIDATE.zip SIGNED-ROUTES.json
python -B world-zero/qa/verify_anvil_with_minecraft.py CODEC.zip --server-jar SERVER.jar
```

Source V3 remains a separately verified intermediate review; V4 exact geometry and images are summarized as comparison only. No tracked archive backups or binary additions. Visual approval remains HOLD pending a high-quality client review. No spawn, service, runtime registration or activation.
