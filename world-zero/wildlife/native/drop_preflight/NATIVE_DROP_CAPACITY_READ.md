# Managed wild drop capacity reader (OFF, no inventory writer)

This compile-only adapter does not change the mailbox, outbox, reward tables, acknowledgement or current runtime. It closes a gap between a native codec fixture and the future private host: compute a read-only, complete placement witness on an actual authenticated player's live inventory, pinned to the immutable owner/claim/policy/digest. An unavailable host, a wrong or settled claim, or uncertain authority does not produce a placement witness.

- The policy exporter reconstructs the exact canonical registry index (77 canonical policies, 136 distinct canonical items). Draft early species/identities are not accepted. Each row must be one unit from that particular compiled policy. The Java check independently reconstructs the Python outbox ASCII payload digest; a correctly hashed unrelated canonical item still does not pass.
- The native reader has no Fabric lifecycle entrypoint. Operation requires the dedicated server main thread, online mode, secure profiles, native whitelist and alive Adventure actor, live connection and exact account ownership. An independent closed host must additionally attest the reviewed deployment, exact session, tick, persistent inventory revision and currently authorized exact pending claim. Synthesized client fields do not supply authority.
- Read only the first 36 native PlayerInventory slots, excluding armor/offhand. Decode incoming exact ItemStacks with the actual Minecraft codec, use full native ItemStack component equality and a native maximum of 64 for these drops, reserve every row before returning indices, and require the unchanged live seat, claim and all 36 slot snapshots after planning. Valid unrelated occupied stacks with their own Minecraft 99-item limit do not block placement elsewhere. Capacity returns immutable indices/counts, not mutable items. It never changes a stack, creates one in a player's slots, or acknowledges a claim.

**Not a durable inventory sink.** Seeing an identical stack or a free slot is not evidence of a claim being delivered; multiple encounters can produce the same descriptor. This adapter does not call insert_once, find or create a receipt, or switch on any delivery path. A future host must independently prove the atomic saved insertion plus durable claim marker boundary and revalidate all inputs at its actual commit point.

```sh
python3 -B world-zero/wildlife/native/drop_preflight/export_claim_capacity_policy.py \
  --catalog /path/to/exact-stage-ii.json --runtime /path/to/exact-canonical-runtime.zip \
  --out /path/to/policy.json
python3 -B world-zero/wildlife/native/drop_preflight/verify_native_capacity.py \
  /path/to/official-pinned-reference-inputs /path/to/policy.json
```

The verifier SHA-checks and reconstructs the official Minecraft 1.21.1, Fabric Loader and intermediary compile reference, inspects the native compiled read sites, and bootstraps only the vanilla version and registry. The JVM fixture tests all 136 native descriptors, the exact Python outbox digest, forged and wrong-row controls, no partial two-row capacity, 63→64 merge, unrelated valid oversized stacks, wrong-component slots, and exact slot count. It is not a server, player login, reward, or authenticated client test.
