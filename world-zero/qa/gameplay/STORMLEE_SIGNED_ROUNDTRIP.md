# Exact Stormlee Sanctuary → Rushwater → Stormlee native movement

Separate private scope on the pinned 865e rehearsal. Stage reads exact Anvil and signed journal proof, derives each shortest dry reciprocal leg independently, and pins the resulting **598 positions / 597 edges**. No operator movement or placement is available to the native navigation helper, even before the first step. The controlled bot normally chooses Zapdos and the Rogue class. It walks the same original coordinate trail in reverse, rather than recalling or reconnecting to manufacture a return.

The test requires ordinary journal acknowledgements 1–8 in order, exact material/headroom and grounded footing on each signed route segment, stage 9 at the returned sanctuary, retained completion in the normal journal menu, unchanged role/level/XP/points/inventory and gate state. Vanilla mob spawning must be off, no battles/rewards or Cobblemon runtime; this verifies movement/discovery only. Stage accepts only the exact 865e archive, 42 exact regions and 17 unchanged compatible Vanilla datapacks; Field Signs is excluded as in baseline Vanilla staging. The legacy controller/scope is unchanged and not counted as evidence for this independent walk.

```sh
python world-zero/qa/gameplay/stage_stormlee_exact_roundtrip.py \
  --archive "$EXACT_865E" --server-jar "$PINNED_MOJANG_JAR" --output "$FRESH_STAGE"
ORIGINS_STORMLEE_SIGNED_DRY=1 node world-zero/qa/gameplay/run.mjs "$FRESH_STAGE" "$UNUSED_REPORT" \
  --stormlee-rushwater-signed-roundtrip-only
ORIGINS_STORMLEE_SIGNED_STAGE="$FRESH_STAGE" node --test world-zero/qa/gameplay/test_stormlee_exact_roundtrip.mjs
```

Only for an independently authorized disposable game slot:
```sh
world-zero/qa/gameplay/test_stormlee_exact_roundtrip.sh "$EXACT_865E" "$NEW_REPORT" \
  "$PINNED_MOJANG_JAR" --accept-eula-for-this-fixture
```

## Verified scope and optional GitHub run

The preserved [native receipt](Stormlee-Signed-Roundtrip-Native-Receipt.json) is the isolated loopback Vanilla run on the historical 865e world (not a rebuilt artifact for this commit). The ordinarily admitted Zapdos Rogue walked from the sanctuary plaza to Levee Desk, down South Court Gate and Freight Road, along both Freight Bends, to Rushwater Junction and the distinct Roadside/Entrance tiles. The same 597 edges led back to Stormlee; the regular journal showed stage 9 at the physical home tile and there was no item, XP or profile change. 47 outward jumps, 57 return jumps, no post-admission corrections, all dimensions saved, no game client graphics, authenticated session, wild Pokémon, or Cobblemon battle claim. The JSON is byte-identical to the recorded private receipt (`4399b2e6eddeb0cdf8efc60a04f9c4125a64776337fd0fba9412b8acf3a31e83`); raw server logs and launch environment stay out of the repository.

Keep the long scenario out of the required fast PR matrix. The distinct `origins-long-trail.yml` workflow has a manual entry point and runs on pushes touching its specific trail harness or workflow on the development branch. It is not scheduled and is not a dependency of required checks. Run on Ubuntu with Java 21, the frozen Node 24.24.0 and lockfile-installed Mineflayer; the successful controlled traverse alone took about ten minutes, so budget 25–30 minutes for hosted provisioning, walking and save. Use a static historical artifact reference (the same run `50081094311`, artifact `17129308598` used by the fast workflow) or an approved durable private archive of its identical bytes if retention expires; pin rehearsal SHA-256 `865e134a…` and the already pinned Mojang 1.21.1 server JAR before any boot. Do not substitute a moving branch’s build. No secrets, account credentials, workspace/world publication, or persistent checkout credentials are needed. Serialize long runs per immutable input to conserve hosted capacity.

In the separate job: derive/stage dry and run the fail-closed tests before launching; invoke the private wrapper with explicit fixture-only EULA consent; require both 597-edge counts, eight journal acknowledgements/stops in each direction, no operator placement, no forced correction, zero unexpected packet reads, and a clean save. Keep success JSON and a bounded diagnostic log as private job artifacts (not a playable archive); fail if the receipt is absent, partial or unscoped. The fast PR checks may run the dry signed-plan/negative tests independently with no dependency on the manually dispatched native job. No world binaries or diagnostics containing account details are uploaded by this workflow.
