# Private NPC Showdown negative (not run)
Independent server-only fixture, absent from all current build/evaluator entrypoints. It pins
the exact dependency-cache inventory and starts OFF even if its separately generated JAR is
present. A future *approved* run requires the private JVM property, a freshly staged
directory, stock isolated flat world, real server thread and zero players. It uses offline
cached artifacts, loopback bind, online authentication, and empty enforced whitelist. No
canonical save/data pack, old fixture evaluator, player stub, op path, reward handler, or
custom AI is installed. The stock public NPC constructor installs the native NPC entity type
and default NPC class. Two actual server-spawned, validated disposable NPCs receive stock
unmodified species parties from native properties; no scripted move, damage, event, or
outcome. The supported three-argument NPC battle actor constructor produces native
`StrongBattleAI` from Cobblemon itself, as verified in pinned bytecode.

### Stage only (no game JVM)
Set `D` to the isolated ORIGINS scratch root. From this directory, use:

```sh
python harness.py stage \
  --cache "$D/origins-canonical-approved-trial/isolated-fabric" \
  --jdk "$D/origins-java21/jdk" \
  --out /tmp/origins-npc-negative-proof --port 25589
```

Only after the root allocates the JVM slot and the user has authorized this exact fixture:

```sh
python harness.py run --jdk "$D/origins-java21/jdk" \
  --out /tmp/origins-npc-negative-proof \
  --approve-only-this-fixture origins-private-npc-engine-negative-v1
```

A real `STARTED` only shows that the registry accepted an ordinary attempt. A `PASS`
requires native Showdown turn/transcript, exact actors, exact natural victory **and** an
ended event, no forfeit/capture/player eligibility, zero observer lookups and zero observer
acceptances. Nothing here asserts or writes a drop, Cured Hide, inventory, receipt, boss
credit or authenticated participation. A refusal, stall, missing callback, or 1200-tick
timeout is a retained native negative **attempt**, not proof. Outer 180-second wall timeout
and 25-second stop grace cover boot or engine stalls; nonzero exit never validates. The mod
closes its observers and discards only its two own test NPCs; it never forces victory. The
wrapper retains `native-attempt.log` and disposable world on every outcome. After archiving
the actual attempt log, delete only that one disposable directory. Never reuse it.

Dry verified: a fresh exact stage compiles and creates the isolated mod, altered cache and
wrong consent are refused before game launch; two fresh stages produce the same mod digest.
No game JVM, world generation, live entities, or Showdown callbacks have yet been run.
