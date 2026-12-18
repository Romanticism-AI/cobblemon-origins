# Minecraft Services readiness, not a login test

The two successful sealed Fabric/Cobblemon startups still logged Authlib’s `java.net.UnknownHostException: api.minecraftservices.com` for `/publickeys`. It happened before TCP connection/TLS negotiation, not because online-mode was disabled, because an account was rejected, or because the terrain or a pack failed. The zero-player receipt remains unchanged and does not claim authenticated play.

| Diagnostic | Actual observation in the same executor |
|---|---|
| OS resolver `getent ahosts` | No address for either `api.minecraftservices.com` or `sessionserver.mojang.com`; status 2 |
| Public key metadata via the process's existing cURL HTTPS policy | HTTP 200 / verified TLS / JSON via ambient proxy; nonempty profile-property and player-certificate key arrays |
| Same pinned Java 21 with original direct networking | DNS failed for both hostnames; HTTPS failure class `name_resolution` |
| Same pinned Java with the existing credentialless local HTTPS proxy explicitly selected, unchanged stock trust | Public-key request reached TLS but failed certificate validation; no credentials, no trust override, no insecure switches |

This is two distinct observations: **the server as run lacked direct name resolution**; the diagnostic’s explicit proxy choice resolved the route far enough to reach TLS but **did not provide certificate validation in stock Java**. Proxy-aware cURL success does not certify the game JVM path. [Oracle Java 21 networking properties](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/net/doc-files/net-properties.html) documents the explicit HTTPS proxy setting and disabled-by-default system proxy discovery. The only data endpoint accessed by either probe is [Minecraft Services public keys](https://api.minecraftservices.com/publickeys). The session service hostname was resolved only; no session endpoint or login was invoked.

```sh
# Read sealed logs only. Add --probe-public-metadata for credential-free HTTPS GET
# and OS resolver checks via the environment's existing policies.
python world-zero/qa/minecraft_services_readiness.py \
  --log "$RUN/fabric-start-1.log" --log "$RUN/fabric-start-2.log"
# Same pinned Java launcher as Fabric. The next command is a tiny client, not a server:
"$JAVA_21" world-zero/qa/MinecraftPublicKeyProbe.java
```

**Remaining prerequisite:** a supported hosting network route that lets the exact deployed JDK resolve and reach Mojang’s Minecraft Services and session frontends with normally trusted HTTPS. Confirm the public metadata probe using the same startup networking policy that Fabric will use. If the current environment cannot provide this, use an approved network-capable game-test environment; do not weaken TLS, spoof DNS, pin response keys, change to offline mode, or weaken secure profiles/whitelisting. Only after the route is verified should an authorized, already-entitled player perform a separately approved real authenticated test. No account need be created to diagnose this pre-login issue.


### Supported system trust versus the dedicated server's direct route

The same pinned Java 21 build, using its existing credentialless HTTPS
proxy and Debian's **already installed** Java trust bundle, verified TLS
and returned HTTP 200 from the public key endpoint. A credential-free
HEAD of the session frontend root returned HTTP 403 after a verified
TLS handshake. It did not touch any session/profile endpoint or prove that
the host will process authentication. Direct DNS remained unavailable.
No certificates were added and hostname/certificate checks stayed enabled.

Read-only disassembly of the exact server 1.21.1 and Authlib 6.0.54 shipped
in the pinned Mojang bundle confirms the distinction: the dedicated
`net.minecraft.server.Main` creates its Yggdrasil service with
`java.net.Proxy.NO_PROXY`; Authlib calls the explicit
`URL.openConnection(Proxy)` using that argument. The small public probe's
success through default JVM proxy selection consequently **does not fix
or verify dedicated Minecraft authentication**. Do not apply proxy flags
as a substitute for a working approved direct route, patch Authlib,
change secure profiles or ask for account credentials to diagnose this.

Two follow-up proxy probes timed out; the previous successful public
response is evidence of reachability once, not a stable route. The
dedicated-mode public check therefore uses explicit `Proxy.NO_PROXY`,
normal stock Java trust, direct DNS for both public hosts, a bounded keys
GET and a root-only HEAD. The independent path-scoped hosted check does
not affect the fast gameplay checks. It never calls the session endpoint,
starts Minecraft, signs in or certifies entitlement.

The isolated [hosted direct-route job](https://github.com/Romanticism-AI/cobblemon-origins/actions/runs/50212144640)
passed on the normal GitHub runner: both public hostnames resolved
directly, public keys returned HTTP 200 with validated TLS, and the
session frontend root returned HTTP 403 with validated TLS. No actual
session endpoint was called, so this is a suitable next network candidate,
not entitlement, a real login, or evidence of a native Cobblemon battle.
The local Fabric server's direct DNS failure still stands.
