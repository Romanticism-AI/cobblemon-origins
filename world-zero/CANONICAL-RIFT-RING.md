# Rift Ring | first signature equipment trial

F007 is the approved Abra variant: Psychic, Mage, Articuno. The reviewed effect
is four-block Blink, with 25 seconds of active recovery and no invulnerability.
This is a private implementation sample, not a vendor or recipe. The normal
package never issues the ring, binds Abra, advances affinity, or arms Blink.

The gameplay sample uses an exact non-stackable F007 Rift Ring carrier in the
offhand while the Ring inventory system is not present. It needs a genuine
native Psychic Abra Bond proof from an authorized provider (not shipped by this
pack), canonical level 2–10 Mage in Articuno and the exact loaded Stillwing
Sanctuary floor. The player must be alive, in Adventure, grounded and outside
entry protection. Reload disarms the feature. The trigger stays disabled
without those requirements. Recovery uses active game ticks; logging out does
not reset it.

The private command is /trigger owrg_blink. It samples the horizontal line
every quarter block, requiring air and lateral clearance, then a safe full
landing. No Blink into liquid, blocked or unloaded terrain, around walls, or
out of the local court. Failure spends no cooldown. No damage or invulnerability.

The client bundle includes an original bronze ring with an open band, purple
cut stone and luminous fracture, plus a separately painted pixel icon. The
Blockbench source has sixteen named parts in three editable groups and uses
the same per-face UVs as the Minecraft model. Item acquisition, usable Ring
slots, native Abra authorization and live client rendering remain unverified.

## Packaged authorization audit and signed-in negative test boundary

```sh
python world-zero/audit_rift_ring_authority.py STAGE_II_CATALOG.json ORIGINS-Canonical-Rift-Ring-OFF.zip
python world-zero/test_audit_rift_ring_authority.py
```

This read-only audit verifies the exact compiled archive. It checks that the
trigger is gated, every request rechecks scope before sampling or moving,
the cooldown is charged only after a successful reposition, and the archive
has no alternate teleport, item grant, offhand writer, or Bond writer. It
does not test a denied cast from a connected user.

There is one actual input: `/trigger owrg_blink`. There is no command, menu,
vendor, recipe, or equip/unequip handler for Rift Ring. A vanilla offhand
check is not a logical Ring slot; a plain amethyst shard can still be
placed in that slot and is not the signature carrier. The separate
`/trigger owba_check` observation may confirm the signed-in user's owned
Abra lead, but never grants Psychic affinity or the Blink authority.
No trusted issuer of the exact carrier or linked/affinity authorization
is present in this release.

To test the real negative, use an explicitly authorized, signed-in
Minecraft account on a disposable **online-mode** instance with the
pinned Fabric/Cobblemon client and server. Do not reuse an account or
accept terms on its behalf without the appropriate approval:

1. Select Articuno and Mage through the real menus. Earn level 2 or higher
   normally. Come to the exact Stillwing court in Adventure, alive,
   grounded and outside arrival grace. With truthful ownership/affinity
   unchanged, establish before-state: no canonical F007 carrier in
   inventory/offhand, no native authorized proof, no Blink result, and no
   active cooldown. Confirm that normal player commands/dialogue work so
   a disconnected or inert client cannot pass.
2. Have the operator explicitly arm the private pack and verify the
   active gate and exact floor. Send the Blink trigger twice as the
   player, capture the game's explicit rejection (not merely an absence
   of movement), and verify unchanged position, inventory/offhand,
   authority, cooldown and result after each request. A normal amethyst
   shard, if earned independently, is an optional ordinary offhand
   comparison, not a forged carrier.
3. Disarm and cleanly stop. Report the actual input, rejection, and
   unchanged state separately. This checks the denied use path; the
   acquisition/equip claim is **missing surface**, not a test that a
   real Ring inventory refused an item. Provider, exact authorized
   carrier, and Ring slots still require separate implementation and
   positive acceptance.

No signed-in negative has been performed here. No bot, tag, edited
affinity, forged carrier, or headless player substitute is accepted.
