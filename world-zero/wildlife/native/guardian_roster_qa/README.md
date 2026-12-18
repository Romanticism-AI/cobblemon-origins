# Private native stock-species readiness (OFF)

The fixed, inactive nine-room registry and all three tier placement
contracts are byte-pinned. The build checks each **proposed** candidate
against the exact 1.8.4+1.21.1 Cobblemon data and compiles with the pinned
Fabric/Minecraft/Cobblemon ABI used by the private engine test; it does not
install anything or start a server. Seven room contracts include a reserved
guardian feet anchor. Iceglass Relay and Whiteout Roost do not, so they
remain explicitly unassigned. An authored coordinate is not proof that
a guardian is present or that a particular assembled save currently has
the same geometry.

Reedglass Sluice's Poliwag proposal is the only row with the existing
`canonical_late` observer pocket. This does **not** approve the species,
admit the player, detect a battle, record a win, or turn `ocs_stage=4`
into completion. This OFF test does not co-load the actively enabled
guardian sidecar. Map coordinates are review metadata only.

The optional Java entrypoint, in a separately authorized private staged
run, requires an explicit `origins.native.guardian.rosterProbe` lease
equal to `origins-private-guardian-proposal-readiness-v1` and the same
one-line value plus newline in `.guardian-roster-disposable`. It accepts
only a disposable directory prefixed `origins-guardian-roster-`, an empty
whitelist and loopback, online mode, enforced whitelist, no RCON/query,
main server thread and the exact versions. It checks a detached stock
Pokemon representation with native species ID, positive HP, legal
nonempty moves, no owner or Minecraft entity; sampler level 10 is not
encounter balance. No entity, native encounter or victory is created,
and no score, level, rewards, egg, faction or signed receipt is written.
The entrypoint has not been run here.

Compile with `build.py --jdk <exact-JDK21> --cache <verified-native-cache>
--out <new-local-jar>`. Tests with the same exact dependency cache and
new JAR use `ORIGINS_GUARDIAN_TEST_CACHE` and
`ORIGINS_GUARDIAN_TEST_ARTIFACT`. A typical next battle-enabling step is
separate: agree one proposal and authored counterplay, then provision and
review that true native encounter for an authorized authenticated player
and use the existing fail-closed observer where supported. An NPC battle
or native stock-species pass cannot stand in for it.
