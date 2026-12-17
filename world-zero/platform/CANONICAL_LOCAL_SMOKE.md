# Approved private canonical smoke test

The real Java 21 / Minecraft Java 1.21.1 server started with Fabric Loader
0.20.1, Fabric API 0.116.19 and Cobblemon 1.8.4 in one explicitly approved
disposable lab. The inputs were a new 41-region canonical Adventure save and
the unarmed arrival, class, room authority, and Iceglass inspection packages.
The terrain source was 092aff9 and the preflight runtime source was 8c09533.
The overworld contained Threshold Archive, the three sanctuary courts, and
nine source-verified dungeon interiors.

Observed on initial startup **and on a restart of the same saved instance**:

| Check | Observed |
|---|---|
| Bind and auth | 127.0.0.1; online authentication maintained; blank whitelist; no exposure |
| Server | Ready; all four custom packs listed enabled; no datapack parser/load errors |
| In-world archive | Vanilla command checked the loaded archive pad of the actual saved world |
| Gameplay gates | Arrival, class, room, and Iceglass scores all remained zero |
| Players | Zero on both boots; no player save files written |
| Stop | Save + graceful stop; exit code 0; no background listener |
| EULA | Acceptance limited to this isolated test; temporary marker removed afterwards |

The initial synthetic metadata omitted the End DragonFight state; the server
logged that omission, supplied its own fresh defaults, and loaded the saved
metadata on restart without that warning. Fresh export now includes the normal
unbeaten/unscanned state explicitly.

The isolated environment's Java authlib could not fetch Mojang's public
authentication keys. No fallback authentication or real username was used.
These are server-load and persisted-world checks, **not** a recorded client
join, a completion of any dungeon, a battle, a reward, or a reappearance
test. The separate player runbook lists the remaining observed client cases.

Later canonical gate fixes, route repairs, and drills were parsed offline;
this recording does not upgrade those changes to live evidence.

A third boot used the same saved disposable instance with the four revised
OFF packages. The canonical gate and level fixes loaded, the archive physical
probe passed again, all four gate counters remained zero, authentication
remained on, and the server saved and stopped with exit status zero. No new
optional source modules were installed into that smoke instance.
