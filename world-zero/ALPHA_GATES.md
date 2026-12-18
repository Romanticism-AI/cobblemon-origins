# ORIGINS | What must pass before calling it a playable MMO

A successful data parser, local server build, or geometry walk is not a player playtest. Retain evidence for each layer, against one immutable set of build hashes. The acceptance target here is the agreed level-10 alpha, not a public release or a claim of commercial readiness.

| Gate | Required evidence |
|---|---|
| Arrival and death | Three real clients, start unaffiliated, select different realms, cannot change a selected realm, die and return, reconnect after restart. Temporarily obstruct one pad: its player must wait without being assigned another realm. Keep server online mode and whitelist. |
| Coherent world | Actual Minecraft path walkthroughs from each sanctuary, all realm approaches, each dungeon door from the approach and a complete walk back. Real terrain inspection at player eye and in hand. Separate those views from the offline atlas. Preserve natural boundaries and connect the map where claimed; placeholder lab coordinates are not world geography. |
| Milestones | Per realm: three distinct dungeons with normal walk-out, real synchronized multiplayer goals, a final native guardian and an egg milestone. A placeholder, survey receipt, or echo is not a native fight. Validate individual payout, nonparticipants, retries, and realm-scoped faction effects explicitly. |
| Character systems | The five agreed base classes (Warrior, Rogue, Hunter, Mage, Priest) use their saved level, skills and choices consistently. The private six-ID registry also reserves Guardian; that is not a sixth approved base class. Cooldowns, targeting, party attribution, death and cross-realm restrictions verified with two clients, not merely a mock entity. Show one skill proof per runtime and do not label dormant Stage II data as active. |
| Cobblemon | Verify each enabled base species against the approved realm/ecology/class/Bond rules. No evolution or evolved bond in Alpha I. Verify ownership, affinity, signature item/equipment and reward boundaries; enable only tested native behaviors. |
| Professions/economy | Starter accessibility, first-hit reservation as observed by the server, regeneration, quality, tier unlock, repair and inventory-full handling. Run same-node two-player test and verify neither realm nor profession can grant cross-site free materials. |
| Presentation | English location names, meaningful roles and signs, material transitions guided by geography, art pack ID stability, held silhouettes, recognizable landmarks. Visual approval requires actual Java client footage with the matching pack. |
| Release hygiene | Reproducible pack set, no backups in the active checkout, no test auth assumptions or default admin unlocks, no user worlds modified, no mod or Mojang JAR redistribution, no unrequested public deployment. |

[Observed private Fabric test](LAB_EVIDENCE.md) verifies generation, persistent placement and a single controlled native Swinub creation. It does not fill the player gates. [Private realm admission](PRIVATE_REALM_TEST.md) and private class laboratories remain opt-in. The primary battle kit, faction bonus, and final authentication walkthrough are not automatically enabled by any of these builds.

## Verified automation baseline

[World Zero CI run 49984695516](https://github.com/Romanticism-AI/cobblemon-origins/actions/runs/49984695516)
and the native terrain review both passed at `c40e556cd204b45dca0b97b0c37066ef500036f3`.
The run retains separate evidence for the
[Java protocol bots](https://github.com/Romanticism-AI/cobblemon-origins/actions/runs/49984695516/artifacts/17085188544)
and the [online Fabric listener with zero players](https://github.com/Romanticism-AI/cobblemon-origins/actions/runs/49984695516/artifacts/17085507514).
Both use a disposable copy. Neither changes production authentication or
claims an authenticated player.

| Layer | Verified here | Still open |
|---|---|---|
| Arrival | Realm/class selection and reconnect for all sanctuaries; controlled fall and native respawn in Articuno. | Authenticated sessions, all-realm death cases and obstructed pads. |
| Map and puzzles | Real Gantry traversal, three Moraine survey checkpoints, native Iceglass lenses with wrong and correct input. | Full routes and returns, visual approval, guardian fights and clears. |
| Economy | One actual profession chain per realm and two simultaneous clients sharing a Frostpine node: reservation, no blocked wear or payout, natural regeneration and exclusive award. | All tiers, inventory-full cases, live economy and loot. |
| Character | Earned progression through level 6 and persistent talent selection with invalid alternatives rejected. | Talent effects, class abilities and equipment, a complete level-10 journey. |
| Fabric | Exact locked Reedglass listener with online mode, zero clients, gates off and no fabricated receipt. | Authenticated battle, Bond, affinity, cast, victory, egg or payout. |

Synthetic examples for the visual evidence checker do not replace [real client footage](qa/visual/README.md).

## Verified on 2026-12-17: what advanced and what did not

- The [green GitHub run for the workshop revision](https://github.com/Romanticism-AI/cobblemon-origins/actions/runs/50055345762) exercised the three homes, native falling and respawn, Frostpine inventory capacity, Moraine's two-sill descent, and a closed Stormlee workshop discarding an already-authorized click without charging for it.
- The revised Flood Datum map was built by the standard native compilers. A local protocol client found the lamp as the first block in its eye ray from the upper freight road and sluice contact; looking away did not find it. This does not assess brightness or aesthetics. The same rebuilt revision passed the closed-pad recovery and strict Reedglass Fabric listener (online, zero players, no clear or receipt).
- The separate pinned vanilla 865e native test completed the first-hunt guide's full 597-edge outbound and exact 597-edge reverse route (eight acknowledged signed stops each way) under an ordinary Zapdos Rogue. Canonical Stormlee admission was the only placement; no forced correction, recall, reward, native mob or Cobblemon action. The journal was stage 9 at physically reached home, with unchanged profile/XP/inventory, and the disposable server saved cleanly. The earlier partial protocols are independent evidence, not added to the exact round trip.
- The isolated native Frostpine macro caused exactly one Cobblemon Swinub with uncatchable NBT in a disposable world with zero players. No natural spawn, aggression, capture, fight, Bond or inventory payout was verified. The drop ledger now atomically stages and consumes a verified encounter at the storage layer; no player-facing grant is enabled.
- [GitHub verified the visual runner prerequisites](https://github.com/Romanticism-AI/cobblemon-origins/actions/runs/50057393450): software GLX, source staging/checking and client code compilation. No client footage was rendered. The runner requires an explicitly authorized development host with legitimate game access.

The third Stormlee leg from South Court Gate to Freight Road has a focused
native protocol receipt: the client crossed 17 columns, climbed three
individual risers and used one normal jump to return; the diary advanced
3 to 4. In the same focused proof the client then walked 147.26 horizontal
blocks via all four curving downhill legs to Upper Freight Bend, advanced
to stage 5 and returned using four ordinary jumps. These are focused route
results, not a completed eight-stage or all-kingdom test. The internal drop
pipeline has an integration test from reserved evidence through the
transactional ledger to the mailbox: replay after a lost acknowledgement
delivers one mailbox receipt, and an empty roll cannot be repeated for a prize.
No connector to a live player's inventory is installed.

The first paid service has now been exercised in all three realms by native
Vanilla protocol clients. Articuno uses two real timbers for its kit; Moltres
crafts and consumes a Cistern Fitting; Zapdos crafts a Stormfern Wrap from
real harvests and consumes it once to repair the shears. Landing at the two
reviewed field positions was fixture setup, not a walk. Each reached level 3
without operator-issued XP. This is not the full profession economy or a
Cobblemon playtest.

Vanilla protocol clients have reached level 10 and retained 45 earned XP
after reconnect in all three realms. Each used its own seven source-bound
recognition stops after the paid first service; early and repeated stops did
not award XP. This validates the level curve and the recognition ledger,
not a walk between checkpoints, multiplayer mechanics, guardian victory or
Cobblemon combat. The independent Rift Ring diagnostic was also exercised
on a real level-3 Mage bot with no signed native bond and no ring. It showed
both missing conditions; two attempts were denied without movement,
inventory change or cooldown. No equipped ring under legitimate ownership
has been demonstrated, and there is still no acquisition or Ring slot
authority in this private module.

The same source ZIP was also exercised by Vanilla bots and by a zero-client
Fabric server; CI now recomputes the exact archive hash before showing either
receipt as current. A different ZIP's green result stays excluded rather than
being reused. All three controlled falls returned to the correct home; the
separate Stormlee pad obstruction deferred return until the original pad
was restored. This does not establish realm selection or reconnect after
restart for authenticated players.

Focused private combat checks now cover Hunter (actual Vanilla damage on
a practice target, range refusal and cooldown), Priest (self-heal only) and Warrior (4.0 fall damage
without guard, 3.2 during guard, 4.0 after it ended, recast denied during
cooldown). This does not establish live target ownership, party attribution,
species effects or the five complete class kits. Rogue's current practice
drill can only hit the one reviewed inert Frostpine target. The packaged
selector and Speed-on-hit rule are covered by compiler checks; there is no
positive native ordinary-target Rogue proof or active adapter to claim.

The Stormlee workshop now protects a gatherer's last viable route to a
repair. A native bot kept its inputs and earned no Alchemist practice when
consuming the last Wrap would strand it; another native run earned the same
inputs by gathering and repairing normally and crafted one Poultice with
enough remaining durability to obtain a replacement. Neither run tested a
full economy. Managed wild-drop storage also now refuses to lease orphaned
payout rows without a consumed encounter for that recipient. That is tested
against its SQLite mailbox, not a live player grant.

Two optional native puzzle overlays have separate evidence. **Fulgar Runworks**
uses three grounded stations with a deliberate wrong choice; two independently
earned level-6 profiles completed it, and Minecraft loaded all four names and
colors after the alignment field was fixed. **Whiteout Crosswind** requires two
separate sightlines and a synchronized choice by two independently earned
level-10 Articuno profiles. Both private overlays remained outside the normal
world save and recorded only puzzle state; no guardian, egg, reward, or
authenticated production party was involved. Native route evidence also
covers the Blackglass Hoist eastern exit and Whiteout Roost's sheltered loop.

The [experimental rooted Bond policy](wildlife/bond/root_policy/README.md)
makes all 90 registered, unevolved catalog roots candidates for each of the
five playable classes, conditional on exact current native ownership and
standard form. The 15 Guardian catalog motifs are not a sixth playable class
or a class lock. This audit is not a binding action, a signature equipment
grant, verified field availability, or a loaded skill mapping. Authenticated
live ownership and active effects still need separate evidence.

A successful protocol-bot, command-only Fabric, data-compiler, or local render
check is not an authenticated Cobblemon multiplayer playtest.

## Current private slices (same exact hosted rehearsal)

The `0133227` source revision promotes optional test recipes, not player
authority. The declared hosted edition is `865e134a…`. A different archive,
a skipped optional case, or a green bootstrap is not accepted as its evidence.

- **World:** Cinderline's authentic cursor inputs accept the raised cyan
  clue then the gauge. The lower exit permits a retry without losing both
  clues; a separate walk through the high exit, over its actual basalt
  contact, closes the private survey. The two exits do not award loot or XP.
- **Fishing:** two real Vanilla rods in the exact five-cell optional pool
  keep their own bobbers. One natural bite appeared and expired; waiting
  or reeling after expiry produced no reward. Shore bubbles match the
  indicated cells and do not count as a bite. Separately, Fabric measured
  one native unowned Psyduck in the physical envelope, removed it and
  restored the dry cells. This is not a fish-to-encounter path, normal
  swimming, capture, battle, or connected reward.
- **Systems:** the loaded private effects include consenting Priest aid,
  Rogue's physical sidestep and two Warrior talent durations under native
  motion/effect checks. A genuine two-process clean restart retained a
  previously earned Hunter profile and did not auto-rearm the gates.
  These cases are not complete skill kits or authenticated multiplayer.
- **Boot and presentation:** Fabric recognized all three homes and
  workshop sites in one clean online-mode listener with no players. The
  editable Rift Scepter, sprite and studio renders do not substitute for
  matching footage of the equipped item in Minecraft.

Still open: the authenticated client journal for selection/respawn and
concurrent party authority, complete walkable campaigns and eye-level
art review, native guardian/egg payouts, activated Bond and signature
equipment, and all profession tiers. Keep the alpha marked incomplete.

The current reviewed terrain also supports two private native checks:
Stormcut's optional two-rung climb works in both directions without closing
the ordinary path, and Iceglass's new glacial shoulder remains visible from
the existing descent without moving its optical facet. Neither enables a
dungeon gate. The three local neutral-to-realm boundaries were walked in
both directions; separately, a client completed 394 blocks from Threshold
Archive to the Zapdos boundary and back. That is not a journey to all three
sanctuaries. The long route planner remains geometry-only beyond the
client's last documented boundary.

The Mage drill now has a native positive damage case and negative controls
for obstruction, range, class, target identity and immediate re-use.
Stormfern's shared reservation was abandoned after two genuine cuts:
another client could not inherit the cuts, and only its three fresh cuts
consumed its tool and awarded one fiber. This does not yet establish
gathering profession XP. All of these are local Vanilla protocol cases.

The pinned native Cobblemon topology supports four real actors in a 2v2
with a distinct guardian and escort, but an opponent's presence is not
direct player contribution. Group victory and payout remain disabled.
The private signed lifecycle journal now interoperates with its Python
verifier for synthetic open/join/leave examples only. It is not installed,
has collected no real players, and does not complete a gameplay case.

The exact hosted copy now also passed the entire **Threshold Archive
→ Stormlee Sanctuary → Threshold Archive** native Vanilla trip, at 1,337
route blocks each way and zero corrections. The complete 21-case core
suite also passed again on that hosted archive after distinguishing
the Gantry setup acknowledgement from ordinary motion. Subsequently,
the exact same baseline passed the full native journeys to Stillwing
(1,539 per direction) and Emberwell (1,616 per direction). The three
routes are independently witnessed, not a single authenticated party;
they do not validate native battle/reward systems or graphical polish.

### Native terrain footprint is not a territorial reservation

`qa/realm_footprint.py` counts occupied x/z columns from the exact hosted
Anvil. It counts a cliff column once, even when it has many solid layers.
The current baseline has **181,993** authored columns in Articuno,
**210,500** in Zapdos, and **231,700** in Moltres. The largest existing
footprint is about **27%** larger than the smallest, while the original
reserved masks have a gap of about **11%**. Only about **2.6–3.3%** of each
reserved realm has authored columns. This is evidence of the authored
footprint, not the remaining workload in percent, how much a player can
reach, travel time, or map quality.

The next appropriate allocation is meaningful Articuno terrain that makes
an existing route or hunt better. A wider rectangular pad would improve a
number while making the world worse. Keep the original border shapes and
check each addition against real entrances, reciprocal routes and usable
habitat.

### Additional private checks on 2026-12-18 UTC

- **Frostpine Dead-ice Fan:** an ordinary Articuno protocol client started at
  the old west Outwash Shelf seam, walked 94 edges to the outlook, then
  returned by a separate 145-edge trail to the existing east seam. The
  16 jumps were normal movement; no forced correction occurred after the
  initial, declared setup placement. A calcite landmark was the first
  client ray hit and failed the look-away control. A dry persistent spruce
  leaf was unchanged after 82 game ticks. The authored terrain remains a
  [separate private candidate](continental/FROSTPINE_DEADICE_FAN.md).
- **Tool wear:** the reviewed paired Frostpine and Stormfern replacements
  passed a native Vanilla rehearsal. The first accepted Frostpine strike
  was allowed to expire on real game ticks and charged zero wear, produced
  no Timber and did not start the node cooldown. A full inventory also
  charged zero; one free slot let a completed harvest pay one Timber for
  exactly three working uses. Separately, five abandoned Stormfern leases
  cost zero and the successful gatherer paid three uses for one Fiber.
  The default world still has the stock packs.
- **Five optional packs:** [the sealed native boot](qa/PRIVATE_OVERLAY_PREFLIGHT.md)
  loaded all five together on both exact hosted and reviewed terrain-triple
  rehearsals. Minecraft Java saved and stopped cleanly twice in each case.
  All five optional gates and both admission gates stayed off. No players
  joined; do not count this as cooperative puzzle or native Cobblemon play.

- **Whiteout Roost:** the private lee-baffle region now has a continuous
  466-block native protocol walk from the upper ridge to the lower lintel,
  through all three rooms and out the independent sheltered return, then
  back up to the ridge. There was one declared setup placement before
  walking, no forced correction afterward, and nine actual client ray
  controls. This was one ordinary Adventure profile with unchanged XP and
  room authority left off; the run does not certify the fight, cooperative
  puzzle, or client visuals.

### Exact integrated rehearsal results

| Scope | Verified | Deliberately not certified |
|---|---|---|
| [Core and exact fast GitHub runs](https://github.com/Romanticism-AI/cobblemon-origins/actions/runs/50193480824) | The full Vanilla core contains 21 passing cases on exact hosted 865e, and the quick checks replay earned Hunter ten, Frostpine Timber and mixed workshops. | These are not native Cobblemon clients. Separate mobility and Meltwater case failures in the long cooperative run remain visible, never counted as skipped success. |
| [Exact six-region geometry rehearsal](qa/PRIVATE_REVIEWED_SIX.md) | One server, two local protocol profiles and three independent native circuits: 239 horizontal route blocks in Frostpine, 466 in Whiteout and 190 in Ashford. It preserved the same profiles, kept room authority off and loaded no optional packs. | The three runs are not a cross-kingdom journey by one player or an active campaign on this layout. The three disclosed fixture placements are not movement evidence. |
| [Exact reviewed terrain triple with five optional packs](qa/PRIVATE_OVERLAY_PREFLIGHT.md) | Reedglass West supported a real Zapdos protocol client while a Moltres profile recorded both Cinderline readings with both systems active, then both cases completed and disarmed cleanly without console-item/stat grants. | That separate active test did not use the six-region package, authorize guardian encounters or verify simultaneous play of all five packs. |
| [Private Hangingwater follow-on](continental/FORGE_TRAINING_PICK.md) | Native owned-face sampling, one capacity-gated training pick, unchanged eligibility when full, and no duplicate through replay/reconnect. | No production issuer, commercial Tier II harvesting, native Bond, real class XP gain, or trade/loot claim. |
| [Frostpine visual review](continental/FROSTPINE_NATIVE_VISUAL_REVIEW.md) | Exact Anvil-derived route raster and five explicitly varied leaf crowns; official offline decoding preserves all original ground, trunks, route positions and room boundaries. | This is an offline visual study, not a promoted change to the tested six-region package or a true in-client visual sign-off. |

### Three sanctuary obstruction recovery, exact Vanilla fixture

Three ordinary profiles selected their own realm and class. For each, the
fixture waited for arrival safety to expire, then temporarily filled only
the two verified air cells of that profile's home pad. One actual fall
and death led to the safe Threshold Archive position; the pending return
flag stayed active until we restored the air. The character then returned to
its original sanctuary without another death or a realm/class change.
Each home and starter slot survived reconnect. The original pad was restored
before teardown for every case. Exact private receipt SHA-256:
`f3f6ecf456b681232e5439ff160fd484e7be239b4ad79b8b3988d8da7c26b20c`.
This closes the three obstruction branches for the pinned Vanilla transport,
not the authenticated Cobblemon gate. Use
`qa/gameplay/test_all_sanctuary_obstructions.sh` with the exact pinned
historical archive and single-test approval to reproduce.

[Fast exact gameplay checks 50200299205](https://github.com/Romanticism-AI/cobblemon-origins/actions/runs/50200299205)
completed all six named jobs for revision
`086ad7cae8567f9f5fdbc4f5a9700245f978ee6b`: Hunter progression, the real
Frostpine foraging trip, both grade-aware workshops, the long Archive hike,
three border crossings, and Meltwater marker/rod behavior. Each job verified
its own actual receipt on the pinned historical archive. This run did not
rebuild the latest map, launch as authenticated Cobblemon, or validate the
separate upcoming terrain and equipment candidates.

### Advanced Alchemist on the pinned Vanilla rehearsal

An ordinary Zapdos player earned the paid first service, then made 21 actual
Q3 harvests after naturally timed renewals. Together with the existing
graded wraps, the player produced two Q1, one Q2 and one Q3 Reedlock Poultice.
The Alchemist practice counter reached four, Artisan reached ten, and
six shears uses and an obtainable repair reserve remained. The four actual
products and practice survived rejoin. No materials or XP were injected,
regrowth was not sped up and the class ledger was unchanged after the
original paid service. Clean stop, no unlisted packet reads. Native
receipt SHA-256: `4b9079d68669c2c20c5d3022e12ba0c4388e49b302cad82258471bc12e051537`.
This is authentic native use of original workshop formulas at the tested
private sites, not a live trade economy or a public pack migration.
