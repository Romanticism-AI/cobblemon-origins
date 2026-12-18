# Native spawn command smoke (no players)

Run against the verified ORIGINS Fabric server artifacts, with local
Java 21 and authorization to accept the Minecraft EULA for this one disposable
instance:

```sh
python world-zero/wildlife/native_spawn_smoke.py \
  --cache /path/to/pinned-fabric-cache \
  --java /path/to/java-21/bin/java \
  --accept-eula-for-this-fixture
```

The three locked launcher/mod artifacts are required. Connected GitHub runners
let the official Fabric launcher fetch its runtime. Optional preinstalled
`libraries/` and `.fabric/server/` trees must come from trusted platform setup. The launcher
duplicates those files, never a world, config, credentials, extra mod, or
datapack. It creates a fresh flat world on loopback with an ephemeral port,
online authentication still enabled, an empty enforced whitelist, RCON/query
disabled, and no operators; it owns the console and deletes the whole instance
on exit. No live or canonical save is opened. The temporary EULA file is scoped
to this fixture.

The fixture extracts **only** the real generated Frostpine spawn macro without
load/tick hooks or eligibility gates. It measures zero nearby Pokémon at the
initial pad and one after invoking the macro on native Cobblemon. Both the total
count and exact live-pilot `cobblemon:swinub` plus `uncatchable` NBT selector must
match one; a Numel selector must match zero. The receipt also requires zero
players before and after, plus a clean save and stop. This confirms the command
and selector work with Minecraft 1.21.1, Fabric Loader 0.20.1, Fabric API
0.116.19+1.21.1, and Cobblemon 1.8.4. The fixture is not a shipped pack.

This does not prove natural spawn rates, capture denial on an actual Poké Ball
throw, AI aggression, Frostpine access or unowned eligibility, battle completion,
drops or player authentication. No reward listener, Bond provider or production
gate is installed or armed.

Offline regression checks:

```sh
(cd world-zero/wildlife && python -m unittest test_native_spawn_smoke test_canonical_hunt_pilot)
```

## Rushwater optional command scope

Pass `--rushwater-pack /path/to/Rushwater-Private-OFF.zip` to the same
licensed disposable runner to select the independently reviewed SHA-256
artifact. The runner installs only its strict level-two spawn macro, not the
hunt gameplay, map, tick hooks or eligibility. It checks exactly one native
uncatchable Spearow, level 2 explicitly, no matching Swinub, zero clients before
and after, and that all dimensions save before the clean stop. This is not a
test of the Rushwater hunt itself. The Frostpine invocation and report schema
stay unchanged.
