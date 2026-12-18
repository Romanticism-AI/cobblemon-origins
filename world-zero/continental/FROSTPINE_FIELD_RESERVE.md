# Frostpine Field Reserve (private, OFF)

Stillwing's basic workbench already crafts two Timber into a Repair Kit
and offers regular home repair. The canonical first service also pays
for a full repair, and an older work-order trial delivers a kit in the
field. This contract instead lets a player leave some supplies **ahead of
time** for a small field reserve. No new kit, item, NPC, currency, XP,
signature, title, terrain block, or replaceable recipe.

After the genuine first service, a player holding their issued Stillwing
axe can contribute one Q1 Frostpine Timber at the existing court. At
least two legitimate Timber of any grade must remain for a home kit.
There are no Q2/Q3 conversions or refunds. The quote/menu directs the
player to the existing tuff turnout on the dry Upper Tree Bank path and
explains that sparks on later hits improve grade. The field feed is a
one-time personal three-use reserve, available when the axe has at most
three uses; it does not change capacity or mark another service. The
player can leave and return later. Healthy tools, wrong places/items,
wrong realm, unfunded attempts, and repeats do not debit or repair.
Vanilla command sequencing is not crash-atomic across an interrupted save.

The exact hosted 865e route already has a native traversal receipt.
The new turnout is its audited column -1254, 105, -440, without changing
the route. Funding uses the proved existing repair desk and exact stock
predicate. Fresh load resets the private gate to zero; account reserve
state persists. No ordinary test runner accepts this pack outside the
explicit reserve scope. No automatic activation.

Compile with frostpine_field_reserve.py EXACT_HOSTED_ZIP NEW_OFF_ZIP.
The official Vanilla 1.21.1 command parser checked the exact pack and
companions (the independent Cobblemon Field Signs pack excluded). The
native paired scenario is staged but not run: first paid service from
real harvested Timber, short-stock/wrong-place refusal, three renewed
Q1 harvests with natural cooldowns, exact deposit, healthy axe refusal,
3→6 draw, repeat refusal and unchanged progression. It uses normal
unprivileged interactions after operator waypoint placement, so it would
not prove a new physical walk.

Native result: the exact Vanilla run completed the paid service, then three
real Q1 harvests, deposited one timber, and moved the issued axe from three
to six uses at the field turnout. Low stock, wrong place, healthy axe and
repeat requests were refused; progression was unchanged and all dimensions
saved cleanly. This scoped proof used disclosed operator setup waypoints
and is not a new traversal or Cobblemon battle.
Receipt SHA-256 `106dcda880d5ec786f62dfa794b805dd8e33e337c8f16a3bb816197aa18dc79a`.
