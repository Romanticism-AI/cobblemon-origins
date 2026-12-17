# Combat progression registry
Reference registry and optional function compiler on top of the Cobblemon bridge. The stage catalog is pinned to `db6e4a11`. The core retains legacy numerical class IDs, adds Guardian at 6, models levels 1–10 and preserves the existing 1,3,6,10,15,21,28,36,45 XP thresholds. At levels 2, 4, 7 and 10 the player may spend an earned point on one A/B option per node. A/B currently records a choice, **not unexplained combat effects**. Role-specific variants and named perks wait for defined implementations.

The code neither edits the working datapack nor auto-registers any Minecraft function or player trigger. The emitted operation maps can be assembled into `origins_zero:progression/` by a future explicitly integrated addon. Only call credit from the server bridge after closing a valid encounter epoch. Do not use the reference fixture to grant production XP or validate a native UUID without engine evidence. The current starter tutorial's separate three-victory curve is unchanged; keep that distinct from this full 1–10 contract until an intentional migration.

The entitlement gate requires class, realm, affinity, base form, an unowned individual UUID and explicit experimental support. The only exposed action in the reference runtime map is Pidgey Quick Attack, experimental only. No populated design schema is a skill registry. Save validation rejects altered levels or duplicate talent spending. The cross-player responder checks ownership and engine killer, and consumes a shared epoch before returning a personal update. Its tests are synthetic; true Cobblemon damage/defeat and persistence remain native client gates.

Run with Node 22+:
```sh
node world-zero/combat/test_progression_registry.mjs design/stage-ii/catalog.json
```
Use the catalog from the design branch at the exact pinned commit if it is not present in the runtime checkout.


`class_gate.mjs` compiles a private, explicitly separate six-class choice pack:
only real Articuno Adventure mode, at the authored Trail Desk, with a
persistent non-reselectable profile. A hunter-training profile is mutually
exclusive. Nothing is installed by default; no skill action, XP grant, combat,
talent effect, or Pokémon spawn is added by this adapter. Use the two test paths
on different private accounts; don't merge this addon into a production pack.
