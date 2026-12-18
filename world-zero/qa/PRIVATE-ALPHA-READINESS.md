# Exact private Alpha readiness gate

This gate currently reports **not ready** for the reviewed Nine Fields Fabric candidate. It does not start Minecraft, grant approvals, read account data, or change any server default. Its verdict does not apply to later terrain editions or other pack combinations.

```sh
python3 -B world-zero/qa/private_alpha_readiness.py
# Semantic exit 2: trusted evidence was read, but the exact target is not ready.
python3 -B world-zero/qa/private_alpha_readiness.py --report-only
# Optional actual readonly stage and pack/region comparison:
python3 -B world-zero/qa/private_alpha_readiness.py --report-only \
  --stage /absolute/path/to/pristine-reviewed-nine-stage --cache /absolute/path/to/pinned-fabric-cache
```

The allowlist verifies exact tracked receipt bytes and named scope validators. The target pins the canonical pack-map digest, exact preflight seal, terrain revision, historical base and Cobblemon JAR. With `--stage`, the existing strict guard reads actual regions, level metadata, Fabric jars, canonical pack bytes and security properties before comparing the pack-map digest. Without those arguments the report is an archive review, not a current machine/runtime attestation.

Five real positive results remain deliberately **preview only**: a sealed Fabric zero-client boot (35 gate values closed, 40 actual loaded witnesses, all 18 canonical packs), ownerless proposed Whiteout stock spawn/disposal, two stock Kettlecut specimen spot checks, isolated no-player NPC choices/damage/faint, and a Vanilla Priest talent branch fixture on an older source. Only the first has exactly the target's canonical pack set. Whiteout and Kettlecut use separate optional smoke packs on the exact terrain, while stock NPC and Priest are separate runtime scopes. Screenshots, atlas, parser, and recipe/file checks provide no authenticated player, battle, or delivery authority. There is no importer which credits arbitrary JSON or a self-declared tier.

The ten exact unmet checks are emitted under `unmet`, including the nine proposed Guardian milestones separately named. Future qualifying evidence must come from bound authoritative native current actors on the exact target (or a reviewed new target and explicit re-audit) and satisfy the corresponding live capability. Mere online-mode boot, successful forced spawn, NPC victory, or visual screenshot cannot clear any of those checks.

## Explicit Twelve Fields dry profile

The default invocation above remains the original Nine Fields report. Twelve Fields is disjoint: you must explicitly supply `--candidate twelve-fields --stage /absolute/path/to/twelve-stage --cache /absolute/path/to/pinned-fabric-cache`. Use `--report-only` only to emit the same diagnostic without the semantic not-ready status. Do not pass a Nine Fields stage or pre-parsed manifest in its place.

The Twelve Fields report independently verifies the pristine dry seal, 42 native regions, 18 canonical pack bytes and 58 planned block witnesses. Separately, it credits only the exact tracked zero-client native receipt: the same 18 canonical packs, 35 closed/absent gate observations, and the same 58 actual loaded signed witnesses, with zero joined/enrolled clients, clean all-dimension save and no leaked tickets. This is server compatibility, not authenticated play. Prior Whiteout/Kettlecut command-spawn receipts are retained as **localized historical context only**, since those two exact native region files remain byte-identical and the prior separately staged smoke packages were not installed here. The Nine Fields boot, stock NPC lab and older Vanilla Priest are explicitly excluded from the Twelve Fields evidence set. The sealed native compatibility check passed; the same ten player gameplay and visual checks are still unmet, including all nine Guardian clears. No new receipt format or defaults are activated.
