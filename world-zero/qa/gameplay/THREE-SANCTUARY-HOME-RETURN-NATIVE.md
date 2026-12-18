# Three native deaths and own-sanctuary returns on exact Twelve

**Standalone harness; V1 did not witness any death.** Requires unchanged actual
Twelve 83bac63c… terrain (42 regions), 18 Vanilla packs and the exact
previously witnessed text-only Arrival 4bee5b9…, with no plinth or terrain
swap. V6 three choices and message/rejoin checks remain immutable and their
runner is unchanged. This session is not authorized by that older receipt.

The center shafts above each pad are clear in exact Anvil (34 / 71 / 46 drop
heights), but are **not used by the Archive runner**. That runner plans all three
releases from the Threshold Archive shaft.
Exact unchanged Archive center through Y150 lands on solid dry tuff roof
at feet Y85, a 65-block fall away from all homes. A centered 0.6-wide body
with at most 0.15 blocks drift on each horizontal axis remains inside the
one reviewed air column. No initial movement input or subsequent correction
between that one setup placement and native death is allowed. This is not
a walking approach or a natural-play death likelihood claim.

    node run_arrival_home_return_native.mjs EXACT_DRY_TWELVE EXACT_4BEE --dry-only

A later specifically authorized run instead uses NEW_RECEIPT.json
--run-disposable --accept-eula-for-this-fixture. Same exact slot, loopback
only, original gate checks, no new default or registered authority.
Select ordinary realm through Archive. Read its genuine home, destination,
yaw, exact own one-time hint and baseline profile. Only Arrival arms;
class/tools and all gameplay add-ons remain OFF. Test profiles are
therefore ordinary realm-bound and unissued; this makes no claim about
inventory after a geared player's ordinary Vanilla death.

Before the controlled release require stock fallDamage=true,
doImmediateRespawn=false, Adventure mode, actual 20 HP, empty inventory
and no equipped gear, score protection naturally 0, and both client and
native absent active effects — including Resistance or Slow Falling.
After the one controlled release, record actual ordered descent and bound
axis drift, native fall-death message, actual zero health, known tuff roof
collision/coordinates, and exact death count 1 before the client sends
ordinary Respawn click. Mineflayer uses its documented respawn=false option
to hold the normal death screen, then ordinary bot.respawn() once; no fake
DeathTime, command damage, /kill, or score writes. Require exactly one
positive-HP return to the different stock home, matching native-client
position/yaw and spawn, newly positive canonical protection and a cleared
death marker after valid return, then natural protection/effect expiry,
unchanged profile and empty inventory, and no repeated hint. Repeat with
three ordinary separate profiles, then require closed gates and clean save
of all dimensions. No authenticated or Cobblemon claim, release or default.

### V1 attempted, no death witness

The scoped Vanilla process chose Stillwing normally. Entry protection
counted down to native zero, the authoritative effect list was empty,
health was 20 and the single controlled Archive release command
reported the expected center. Native movement then reported a fast
displacement and the client observer failed its sole-release assertion.
The run stopped before recording any death, death counter, ordinary
respawn, protection rearm, or other realm. It saved all dimensions and
closed cleanly. Receipt `85be541d…`, console `01b9f531…`; these are not
results for player traversal or a passed home-return test.

Do not accept an extra correction as the authorized placement, ignore
the displacement warning, replace a fall with a kill command, or reuse
V6's successful rejoin as proof of death. An alternate exact centered
home-shaft setup is a separate proposal and would still need a real
native death plus canonical rearm and marker handling.

### Separate centered Home Shaft V1 also stopped before a fall

A second isolated runner tried a same-X/Z controlled release at Stillwing,
starting from 20 HP after the initial protection and effects expired. It
did not reach the gravity-release gate. The stock server emitted two
movement warnings for the 34-block Y jump and the independent passive
observer recorded an extra clientbound correction. No home death,
respawn, rearmed protection, or additional realms were witnessed.
It closed with code 0 and saved all dimensions. Raw receipt
`199897e8067c…`, console `a34567a1d9bc…`. This does not change V6's
successful realm-choice and rejoin proof.

Do not retry a teleport-based release as traversal. The next candidate
must reach a genuine lethal drop under ordinary movement after the
initial sanctuary bind; the native death marker and fresh protection
still need to be observed independently of the client coordinates.

### Disposable physical approach: native fatal fall, not a return

The bounded nearby terrain survey did not certify a lethal stock drop
connected by the reviewed walking model. The next fixture therefore
used three explicit QA-only ladders and decks (+171 old-air blocks).
It did not publish those stands or alter the reusable world, default
packs, death rule, or player position. V1 stopped at a signed-zero bug
comparing the approach vector; V2 normalized that calculation and walked
the exact 10-block Stillwing approach and real ladder to a confirmed
upper deck without position corrections. The ordinary step-off produced a
native fatal-fall announcement. At that boundary, a clientbound
position packet triggered the unchanged fail-closed guard. No death
counter was read, nobody pressed ordinary Respawn, and no rearm was
observed. No other realm reached that trial. See the
[scoped V2 receipt](../evidence/Stillwing-Physical-Fall-No-Respawn-Vanilla-Public.json).

A plausible code-level explanation is that the pack's condition,
`owca_death >= 1` and `DeathTime:0s`, can briefly match a freshly
dead player. The pinned server's death handler increments the death
stat before the later dead-entity tick increases `DeathTime`;
command functions run before that world tick. V2 preserved no packet
destination or immediate authoritative marker to prove that this is what
happened. A candidate guard on actual NBT health and a separately
instrumented trial remain unproven. Do not change the pass threshold to
allow an unexplained correction.

### A/B: corrected dispatch in all three sanctuaries

The passive packet/native state A/B check reproduced the defect on
historical 4bee in Stillwing. After the real fall, while native health
was 0, a home-position packet arrived before the client's Respawn
request or a stock Respawn packet. The original pack had already
cleared the death marker and set protection (77 remained by the later
read). The captured coordinates and yaw matched home exactly; this
was premature sanctuary movement, not an acceptable stock correction.
The control stopped at Stillwing by design.

The same disposable scaffold run changed one dispatch line only:
do not call canonical return while the player has zero health, even
when DeathTime is still zero. Each realm had a real walk, climb and fall
away from its home. All three had native zero health, death marker 1
and protection 0 before the one ordinary user-protocol Respawn request,
with no pre-click position correction. After the stock Respawn signal,
each reached the original home and yaw, preserved its profile, cleared
the death marker, and got brief protection that expired without a
second arrival hint. Both servers saved and removed their isolated
worlds. See [the exact A/B evidence](../evidence/Three-Sanctuaries-Guarded-Respawn-AB-Vanilla-Public.json).

The canonical compiler now emits the corrected predicate, but is still
dormant on load. Its exact guarded output plus the existing first-arrival
text rebuilds byte-for-byte to the tested candidate (`80e03f55…`). The
historical text-only and optional geometry artifacts remain separate
and unchanged. No ladder/deck is deployed. This is Vanilla disposable
proof with unissued, empty-inventory profiles, not a test of an
authenticated client or Cobblemon.
