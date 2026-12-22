# ORIGINS private native mode V2 entrypoint candidate — OFF

This staging folder is **not an installed mod**, a release, a production
configuration, or a command to launch a server. Do not put it in the
current world. The exact common Stage33 runtime still has
`ACTIVE_RUNTIME = null`; its owner fence cannot yet be installed. The
entrypoint explicitly waits for that *same independently approved* common
owner fence via a read-only observation; it never creates or substitutes it.

## Independent operator inputs

A later approved private authenticated rehearsal may package these exact
sources and this staged server-only metadata. The operator must provision
all of the following outside the source tree. No default credentials,
world, deployment, boot, approval, or package hash are included:

- Explicit JVM properties `origins.modev2.private=true`,
  `origins.modev2.config=/absolute/private/config-root`,
  `origins.modev2.world=/absolute/actual/world-root` and
  `origins.modev2.operatorKey=/absolute/separate/operator-public.der`
  (X.509 Ed25519 public key).
- Config root mode 0700, disjoint from world and operator public key.
  The five existing 0700 child directories are exactly named `control`,
  `source`, `evidence`, `ready`, `keys`. Key directory contains exactly
  the 20 raw 32-byte distinct nonzero files named by
  `ModeV2DeploymentPermit.KEYS`, each 0600.
- `deployment.json` mode 0600 is canonical ASCII compact JSON
  `["ORIGINS-STAGE33-MODE-V2-PRIVATE-DEPLOYMENT-V1", {...}]`.
  Object has exact `scope`: deployment and world UUIDs as lowercase
  32-hex, archive/policy/stage/packset exact current compiled review pins;
  `boot` distinct 32-hex UUID, `activeRuntime` independently approved
  common runtime SHA256, `runtimeJarSha` actual staged packaged JAR SHA256,
  `worldRoot`, `configRoot` and `directories` identities each with
  `pathSha` (SHA256 UTF-8 canonical absolute path), `device`, `inode`
  as decimal text; `keyHashes` maps exact names to SHA256 raw key bytes;
  `issued` and `expires` integer Unix seconds (max 4 hours), and
  `purpose:\"PRIVATE_AUTHENTICATED_MODE_V2_ONLY\"`. All map keys sorted,
  no whitespace or trailing newline.
- `deployment.sig` mode 0600, raw 64-byte Ed25519 signature by the
  separate operator over exact canonical bytes (private signing key is
  not installed in the Minecraft process). Actual JAR code source must
  match before the staged Mixin plugin applies any hook. Actual pinned
  Cobblemon, Fabric loader/API, private server properties, exact compiled
  native pack roster and loaded registry are independently rechecked.

## Boot sequence

No explicit/signed input = no runtime Mixin and no Fabric listener
registration. On approved loader initialization, actual module pins,
private roots and exact datapack witness are verified, then one exclusive
signed/fsynced boot claim is published. The same boot cannot be retried
after a failure. No config/world directories are made or installed.

Off-thread worker monitors current file identity and signed control frames,
transports immutable receipts, and verifies exact permit/key continuity.
The native SERVER_STARTED callback binds only the reviewed zero-client
loopback authenticated private server/world. A bounded 200-tick wait for
the current independent signed stage review and the already installed
shared owner fence precedes one exact mode V2 arm. During registration
the gate is ARMING; afterwards it stays READY_PENDING (no new gameplay
permission) until the separate off-thread atomic/fsynced signed readiness
artifact exists and the actual native tick rechecks all current conditions
with zero clients. Only then may the previously gated native listeners
act on actual authenticated players and exact signed owner/stock/ledger
records. Expired operator approval, missing stage frames, changed files,
worker failure, or common owner fence loss disables new native authority.
Already-observed immutable receipt transport may finish until server stop.

The ready artifact is a *zero-client registration observation*, not an
authenticated character, successful capture, owned persistence/restart,
dungeon clear, or alpha proof. The current source is intentionally blocked
at the common runtime readiness and independent operator setup; no
launcher, self-signed production key, auth bypass, EULA action, or
automatic deployment is provided.
