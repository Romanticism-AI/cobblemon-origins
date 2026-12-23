# Woodland private independent boot signer (OFF)

The native BootCoordinator publishes `<sha256>.request` in a designated
operator-owned Linux 0700 directory. The signer is an **explicit, one-shot
private operator tool**, not a server entry point or automatic approval service.
Do not generate keys or authorization on the target server in place of an
independent operator. A missing authorization or private key is a hard refusal.

## Independent authorization

The master operator verifies the actual native request and approves **that
exact request** separately. The canonical ASCII JSON master authorization is
the two-element array

```text
["ORIGINS-CORRECTED-WOODLAND-MASTER-BOOT-AUTHORIZATION-V1",{
  "boot":"<exact native boot UUID>",
  "expires":<bounded Unix epoch seconds>,
  "issued":<Unix epoch seconds>,
  "keyPins":{
    "composition":"<SHA256 of independently provisioned composition public SPKI DER>",
    "operatorReviewer":"<SHA256 of independently provisioned reviewer public SPKI DER>",
    "ownerFence":"<SHA256 of independently provisioned fence public SPKI DER>"
  },
  "purpose":"EXPLICIT_PRIVATE_WOODLAND_BOOT_ONLY",
  "requestSha":"<SHA256 of exact native request bytes>",
  "scope":{
    "deployment":"<exact request UUID>",
    "geometry":"<exact request SHA256>",
    "packset":"<exact request SHA256>",
    "runtime":"<exact request SHA256>",
    "stage":"<exact request SHA256>",
    "world":"<exact request UUID>"
  }
}]
```

Render in sorted-key compact ASCII JSON with **no whitespace outside string
values, no newline and no duplicate fields**, then sign the exact bytes with
the master Ed25519 identity. The detached authorization signature is exactly
64 raw bytes. Supply a separately provisioned trusted master public-key SHA256
pin, not one copied from the authorization or a claimant. The signer refuses
foreign scope, stale authorization (maximum four hours), altered boot,
changed request SHA and any reused key among the master and three signing roles.

The three signing inputs are distinct Ed25519 PKCS8 DER **private** key files.
The master public key is SPKI DER. The master private key is neither supplied
to this tool nor needed by it. All files supplied to this tool must be 0600
regular single-link files in canonical 0700 private directories. Authorization
and keys must remain outside the native request/response spool.

## Explicit invocation

```sh
python world-zero/runtime/corrected_woodland_boot_signer.py \
  --request /private/native-boot-spool/<requestSha>.request \
  --authorization /private/master-review/authorization.json \
  --master-signature /private/master-review/authorization.sig \
  --master-public /private/master-review/master.spki.der \
  --trusted-master-pin <independently-provisioned-pin> \
  --operator-reviewer-key /private/signer-keys/reviewer.pkcs8.der \
  --composition-key /private/signer-keys/composition.pkcs8.der \
  --owner-fence-key /private/signer-keys/fence.pkcs8.der
```

Requires Python with the audited Ed25519 implementation provided by
`cryptography` and Linux atomic `renameat2(RENAME_NOREPLACE)`. An already
existing response is not overwritten. The response remains data until the
native BootCoordinator verifies each signature against independently
provisioned pins and the actual zero-client current native deployment and all
ten exact units.

No real approval, key provisioning, launch, or activation is implied by the
detached interoperability tests. Test-only ephemeral keys are fabricated
solely inside fixture tests.
