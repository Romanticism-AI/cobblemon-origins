# Moraine Intake — retired Runner Vault mechanism

The old room had overhead runner accents and small copper blocks on a
low platform, but the large wall in front of the inspection deck was
blank. A stationary copper runner now sits in a pale calcite collar,
connected visually by a raised axle and lateral inspection lamps. The
surviving foreground bearings, original lights, and separate cyan
inspection causeway stay intact. This is a retired waterworks feature,
not a moving mechanism, new puzzle, control permission, or flood gate.

The exact reviewed room and return sparse jobs match the real late-V1
native region before modification. The bounded art changes 51 wall faces
and adds ten attached relief/projection blocks. All other voxels and
untouched packets stay exact. Offline checks preserve:

- all 16,126 original reachable standing positions, their distance from
  Runner Ledge, and every next step in the original graph;
- 872 protected original control, fixture and route cells, 124 original
  fixture blocks, and 153 signed walking samples;
- actual first hits from Screen Lever, Settling Gauge and Runner Ledge,
  including every original lamp-target ray from its control (22 rays);
- the same 140-edge interior loop in both directions, including the
  independent dry return socket;
- new runner axle sight from four existing dry stances.

Obstructing the actual Screen Lever, Runner Ledge or return socket fails
the exact regression. There is no water, spawn proposal, reward,
gameplay activation, or change to the signed encounter.

```sh
python3 -B world-zero/continental/moraine_runner_wheel.py EXACT_LATE_REVIEW.zip \
  moraine_rooms.json moraine_return.json Moraine-Intake-Geometry-Proof.json \
  Continental-Masks.json.gz MORAINE_RUNNER_REVIEW.zip --codec MORAINE_RUNNER_CODEC.zip
python3 -B world-zero/continental/test_moraine_runner_wheel.py EXACT_LATE_REVIEW.zip \
  Moraine-Intake-Geometry-Proof.json MORAINE_RUNNER_REVIEW.zip
python3 -B world-zero/qa/verify_anvil_with_minecraft.py MORAINE_RUNNER_CODEC.zip \
  --server-jar PINNED_MOJANG_1_21_1_JAR
blender -b --python-exit-code 1 --python world-zero/art/render_moraine_runner_wheel.py -- \
  EXACT_LATE_REVIEW.zip MORAINE_RUNNER_REVIEW.zip STOCK_1_21_1_CLIENT_JAR REVIEW_DIR
```

The stock Blender cameras and point-light proxies are offline studio
review only. They do not certify actual game lighting. The original
lower platform partly obscures the wall from the close contact, so the
wider exact gallery view should be judged along with the original
control stance. Do not mount the review bundle.
