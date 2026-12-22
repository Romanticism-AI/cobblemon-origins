# Exact actual missed Ball return credit (OFF)

A miss is neither a failed catch roll nor a successful capture. Cobblemon
can physically drop the same Ball; only the existing independently signed
native MissToken can establish that the original actor subsequently picked
up that returned entity and exactly one native unit entered inventory.
The stock credit was debited by the prior paid throw. No extra physical
item is granted by this separate credit return.

Fresh ledger `origins/capture-supply-ledger/8/cb094-v2-miss-return` adds a
one-time return order. The prior original stock throw must have its exact
durable joint receipt and released shared owner scope, and still be the
latest earned head; current physical 41 slots must match its post-debit
inventory before pickup. The return request binds the exact prior throw
reservation, actor/session, returned physical item UUID, original drop tick,
selected slot, predicted accepted received slot and both native mode-domain
inventory digests. Unique prior throw and returned item identifiers prevent
replay. The separate CAPTURE_STOCK scope is reserved and started BEFORE
actual native pickup; the host independently verifies the one exact native
return object and the projected one-slot addition. No old ledger migration.

The authenticated raw MissToken includes the exact original entity, Pokemon,
mode scope/seat, projectile, prior paid native debit proof, same returned
entity and drop/pickup chronology. The distinct persistent native
`origins:final_capture_stock_miss_return_v1` marker binds both native
inventory domains, previous credit head and exact prior settled throw,
new credit head, actual shared STARTED order and signed MissToken digest.
Native writer observes the physical unit already present and writes **only**
the persistent marker, no setStack/give/add item or refund item API. Force
the same player file containing exact inventory + old stock/barter/throw
markers + new return marker. The durable SQLite commit restores exactly
one earned BALL credit and stores both independent raw receipts plus joint
native custody. Shared release remains separate. Later ordinary v2 stock
and barter writers read the distinct return head explicitly; historical v1,
v2, barter and throw marker/wire schemas are unchanged. Any missing native
marker or false head fails closed.

Real SQLite synthetic fixture covers earned harvest/refine/barter/assembly,
paid one-ball throw, unpicked refusal, signed foreign projectile refusal,
actual pickup/canonical proof restores one credit, durable restart and
one-time replay, subsequent harvest from latest return head, foreign native
launch quarantine. Detached strict native Java codec + Fabric attachment
fixture checks real Vanilla material fingerprints, synthetic mod items/file,
return marker identity and exact later ordinary/barter head, Java→Python
canonical HMAC. No live approved capture host, native game load, actual Ball,
native authenticated pickup, automated rearm, retirement or item grant.
