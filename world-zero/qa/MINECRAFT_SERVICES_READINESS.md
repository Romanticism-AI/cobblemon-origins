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
