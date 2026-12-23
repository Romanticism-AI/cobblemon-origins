# Isolated native equipment GameTest (not production)

`OriginsGearGameTest` runs against the actual loaded Fabric/Cobblemon 1.21.1 world registry, with no online actor, independent title approval, payment, grant, equipment mutation or combat effect. First test checks all 126 exact ordinary gear carriers, count/stack cap, absent stock attribute modifiers, corrected plain structural title marker, exact native ItemStack codec roundtrip and historical marker alias refusal. Second tests the full 41-cell inventory (every cell occupied) including selected weapon/offhand and unrelated bag stacks, the actual four-slot virtual codec, ten distinct slot identities, actual stock compressed in-memory NBT and normalized saved digest, owner mismatch, legacy attachment, duplicate physical and virtual alias, and physical-as-virtual refusal. No production item is issued to any player.

The runner does not mount the detached full runtime or use it at run time. It checks its exact class export manifest, all class byte hashes, and compile-only gear definition source hashes; then compiles the **current** four gear source files plus this fixture from released native inputs. Only their corresponding 17 class files and pinned test index are packaged. There is a single `fabric-gametest` entrypoint and no ORIGINS production hooks, account access or existing world. Native GameTest server launch regenerates an isolated test world and observes XML results. Offline studio art or resource pack does not participate in this test. This is not proof of actual authenticated equipment acquisition or worn client art.

## Reproduce

Obtain released pinned Minecraft/Fabric/Cobblemon inputs with the existing native reference runner, and export its detached `--review-class-directory` (with `--include-root-bond`) to a separate OFF directory. The review class export must match current gear compile-only definitions. Run:

```
python world-zero/qa/native/gametest/run_gear_gametest.py \
  OFFICIAL_INPUT_DIR NEW_ISOLATED_OUTPUT \
  --compile-reference OFF_REVIEW_CLASS_DIRECTORY \
  --gametest EXACT_FABRIC_GAMETEST_API_JAR
```

The gametest jar can be fetched by the runner when omitted. All five released source jars, loader library hashes, actual game test jar SHA, compile-only manifest, fixture classes, source file hashes and XML/log hashes are independently checked. `receipt.json` is written only after both named genuine native tests pass with no failures/errors/skips. The game test server uses loopback and online mode; no account joins it.
