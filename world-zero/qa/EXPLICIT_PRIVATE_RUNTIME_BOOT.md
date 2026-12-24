# Explicit private runtime installer (review candidate)

The normal ORIGINS review archive remains OFF: no entrypoint, no default native hooks, no approved production runtime. The separate explicit installer artifact is an operator-controlled candidate with verified real Mixins and a single data-only server entrypoint; installing it without the independent signed data fails before an ORIGINS player session. It does not generate operator credentials, accept a deployment on someone's behalf, contact external signers, or silently start an unreviewed world.

## Build and exact scope

1. Run the full fresh official native reference compile, including its exact source manifest.
2. Build the ordinary OFF review with `corrected_woodland_runtime_packager.py`.
3. Separately build the intended **explicit** candidate with `corrected_woodland_explicit_runtime_packager.py --classes ... --out ...-EXPLICIT-OFF.jar --report ...`. This verifies all selected native transform source bytes and compiled JVM classes; the reviewed adapter report accompanies the exact JAR. Never use old compile-reference classes or mixins from a different snapshot.
4. The independent operator deployment prerequisite must name the actual explicit JAR SHA256 (not the ordinary OFF JAR), reviewed adapter bytes, boot UUID and exact selected world/provider/region identities. The initial max Pokémon level is the actual stock configuration value 10; free starter/evolution/spawn/climate rules and world registry checks are enforced separately. This document does not change the selected world or promote any optional terrain candidate.

## Data-only manifest

Run `origins.nativeproof.CorrectedPrivateRuntimeManifestSchema` against the reviewed compiled classes to produce the actual nested JSON schema. Every record field must be present; optional fields are explicitly null. Keys and binary assets are references to actual mode0600 files with exact SHA256, not plaintext key values in JSON. Resource ZIPs, reviewed model/recipe books and native geometry inputs are independently pinned; the legitimate selected title visual approval is not inferred from a file or a PNG. Party and field sources are concrete typed implementations; arbitrary injected movement/effect callbacks are not permitted in the manifest.

The optional Fishing source is a private 0700 spool and twelve distinct mode0600 key references; omitted by explicit null. Fishing is bound to the exact profession and common owner lane, never mounted by a generic global tick callback. Optional Guardian retirement additionally requires an independent private stage spool and stage key/pin, separate from the reviews and saved flushes. Its worker requires a current actual native clock and stage installation identity. The optional nested `unreturned` retirement review is separate from disconnect/failure review: its own independent review key and private reviews/flushes roots are mandatory; it intentionally reuses only the exact native flush signer from the failure authority. Successful terminal history is retained; no timeout grants a reward. The separate terminal worker must be bound to the same actual selected journal and native saved clock. Neither is inferred from a fixture. The generated [manifest schema](operator/private-runtime-manifest-schema.json) enumerates the typed records.

The canonical UTF-8 JSON (sorted object keys, no whitespace) is signed by an independently provisioned Ed25519 configuration reviewer. Install only that reviewer's real public DER, signature and expected SHA256 through the operator's private setup, independently of the runtime code. The separate signed deployment premise and activation/worker authorities must also independently validate. Actual data-only boot uses these explicit JVM properties:

- `origins.privateRuntime.manifest`: absolute canonical private JSON
- `origins.privateRuntime.manifestSignature`: absolute exact raw Ed25519 signature file
- `origins.privateRuntime.configPublicKey`: absolute exact Ed25519 public DER file
- `origins.privateRuntime.configPublicKeySha`: independent expected public-key SHA256

No key material belongs in Git, stdout or public resource packs. The entrypoint binds the actual reviewed JAR, registers native pre-world attachment descriptors, builds the exact ten-unit private installer, and leaves native player effects held until real independent worker/cache/boot state passes. Missing/changed source, key, actual native holder or permit fails closed rather than falling back to plain Minecraft gameplay.

## Scope not yet established

The data-only manifest parser's detached negative tests deny missing/foreign/tampered data; the normal native OFF candidate has been tested in an actual dormant Fabric/Cobblemon server. The exact V90 explicit candidate was independently loaded by the real Fabric launcher without its manifest, and refused at its server entrypoint before any world readiness or authenticated client (see `evidence/Dec24-Explicit-V90-Missing-Manifest-Native-Denial-OFF.json`). This proves fail-closed missing configuration only; a valid independently signed installation and authenticated gameplay still require acceptance. Independently admitted actual client gameplay, complete dungeon/gear/fishing/capture journeys, visual approval and all alpha readiness gates remain outstanding. No production deployment or side effect is approved by this document.
