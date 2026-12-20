# Iceglass Relay — High Relay transfer bank

The original High Relay had four independent suspended gantries and a
copper transfer strip, but the machinery did not connect visually. The
dormant addition pairs the original hangers with one continuous copper
spine, stepped white ceramic and ice insulation, and a distinct central
inspection lamp above the real floor rail. Its end is visibly capped
before the existing east inspection return. None of the blocks is a
switch, interactable display, gate, battle seat, scripted light, or
separate optical puzzle.

The exact reviewed job and two exterior contacts are unchanged. Thirty
additive native blocks occupy only the original owned room columns.
Across the old reachable component, all 4,696 standing distances and
every original next step are identical. The proof checks 881 protected
control/clearance/fixture cells, 175 signed path samples with actual
swept ceiling on candidate rises, and all 24 existing lamp blocks.
It independently replays all 12 original sampled optical rays (three
eye positions for each of Grounding Shelf, West Lens, East Lens and
Transfer Rail), plus the four signed campaign cues. All first hits
remain exact. The 140-edge reciprocal circuit and independent dry escape
are unchanged even under a proof-only front-lip cut:

| From | Dry edges to return |
|---|---:|
| Prism Landing | 128 |
| Split Lens Gallery | 109 |
| High Relay | 81 |

Three mutation checks reject an occupied East Lens stance, a changed
Transfer Rail target, and an obstructed return socket. No new guardian
designation, runtime state, natural entity, reward, fluids, or installation.

```sh
python3 -B world-zero/continental/iceglass_transfer_bank.py EXACT_LATE_REVIEW.zip \
  Iceglass-Relay-Sparse-Job.json Iceglass-Relay-Geometry-Proof.json \
  Continental-Masks.json.gz ICEGLASS_BANK_REVIEW.zip --codec ICEGLASS_BANK_CODEC.zip
python3 -B world-zero/continental/test_iceglass_transfer_bank.py EXACT_LATE_REVIEW.zip \
  Iceglass-Relay-Sparse-Job.json Iceglass-Relay-Geometry-Proof.json ICEGLASS_BANK_REVIEW.zip
python3 -B world-zero/qa/verify_anvil_with_minecraft.py ICEGLASS_BANK_CODEC.zip \
  --server-jar PINNED_MOJANG_1_21_1_JAR
blender -b --python-exit-code 1 --python world-zero/art/render_iceglass_transfer_bank.py -- \
  EXACT_LATE_REVIEW.zip ICEGLASS_BANK_REVIEW.zip STOCK_1_21_1_CLIENT_JAR REVIEW_DIR
```

Matched Blender views use the exact stock lamp frame, the same studio
fill in both views, and point proxies at native lamp positions. They
are not a native-client screenshot or lighting test. Keep unmounted.
