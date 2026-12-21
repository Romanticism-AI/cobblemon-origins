# Shared gathering conservation (current exact baseline review, OFF)

The current canonical Articuno Frostpine / Zapdos Stormfern packs debit one
tool use on every accepted partial strike. A player starting with three uses
can lose two to an interrupted face, collect nothing and be trapped at one
use. Moltres Blackglass already charges only three uses after a successful
output. Additionally, all current baseline packs store a lease per node but
do not prevent one profile from holding multiple live leases across the
three local nodes. Free interrupted work without a one-lease fence would
increase that starvation problem.

This optional exact-current-baseline composition changes all three realms:
one active lease per profile while its original 100-tick deadline is live;
expired unloaded leases do not prevent another attempt, and a rival can
still claim any unowned node. Partial hits alone spend no tool condition.
Frostpine and Stormfern now debit exactly 3 uses only after the existing
successful one-unit output guard, matching unchanged Blackglass. The
existing 6-tick swing cooldown, 8–14 quality window, all node cooldowns,
node/stance identity, grades and outputs remain unchanged.

The atomic cut consumes three uses at once. The existing Zapdos Q3 Wrap
and Moltres Q2/Q3 Fitting previously required exactly zero condition to
accept a twelve-use restoration. A residual 1–2 cannot fund another
three-use cut: those paid premium repairs now accept residual 0–2 and
restore exactly 12, preserving the same one-item debit and successful
prior zero-use restoration. No extra raw material, tool, XP or repair is
issued and no prices change. The Articuno basic repair kit is byte-identical.

This is not a reconstruction/repin of the historical V8 review. V8 had
separate Stormfern atomic and residual Moltres corrections; this candidate
targets independently checked current baseline source bytes and adds the
new all-realm one-live-lease fence plus missing current Frostpine partial
wear conservation. It must be reconciled with any later exact regional
review before installation; it is OFF and not advertised as playable.

Model: from a real 12-use issued tool, zero raw stock, every completed cut
returns one raw item. Basic repairs cost two Timber/+9 Articuno, two
Fiber/+8 Zapdos, three Copper/+10 Moltres. Twenty-four uninterrupted paid
cycles leave positive raw reserves in each realm; the exact reachability
condition is `inventory raw + floor(remaining wear/3) >= basic repair cost`,
conditional on actual access and no competing spending. These are
mathematical conservation bounds, not measured player cadence or a claim
that every inventory is recoverable (no tool, unavailable node or missing
reserve still needs genuine recovery). Individual unit scarcity and
crafting input costs are unchanged.

Native command parser: exact current canonical base + all existing private
canonical add-ons with the five review members substituted, plus the
existing Field Signs syntax-only parser adapter: 4,970 functions, 307,802
lines, 23,453 references, zero rejected. No pack was installed or armed.
