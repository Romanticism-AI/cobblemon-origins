# Integrated regional economy review (OFF)

One 27-pack review artifact combines the exact 23-pack residual Cistern
economy with four separately tested additions: Articuno Q2 Meltwater
Lantern Salve, Moltres Sootcap/Cinder Cap Crumble, Moltres Blackglass
Survey Chalk, and Zapdos Rushwater field dosing for Reedlock Poultice.
It retains the Cistern premium residual fix, the separate Blackglass
stack-first output, and the earlier paid reserve/Artisan corrections.

All 23 exact core pack ZIPs remain byte-identical. Four regional packs
change only five internal JSON metadata files, specifically their required
Workshop/Shore/Blackglass/Sootcap/outer peer bindings. All item, command,
profile, effects, terrain, trigger, lease, cooldown, progression, objective
and reward logic remains byte-identical to the four reviewed inputs.
No historical file is rewritten. The new outer compatibility manifest
lists every actual nested hash and fails if a stale inner peer is hidden
under a refreshed top-level manifest. New command and item-modifier paths
may not collide, new objective definitions may not collide, and additions
cannot replace shared load/tick tags.

Pass the exact reviewed old integrated economy, current residual Cistern,
Q2 Salve, Chalk, Sootcap peer, and Rushwater field archives to
compose_regional_alchemist.py in that order, followed by an absent OUT.zip.
Tests use the same filenames via ORIGINS_REGIONAL_OLD,
ORIGINS_REGIONAL_CURRENT, ORIGINS_REGIONAL_SALVE, ORIGINS_REGIONAL_CHALK,
ORIGINS_REGIONAL_SOOTCAP, and ORIGINS_REGIONAL_FIELD. Native official
1.21.1 parser review covers the exact 27 packs and core except that the
registry-only Field Signs adapter is substituted for parser syntax because
stock Vanilla cannot provide the Cobblemon entity. That adapter is not
written into the delivered archive. No server, client, native battle, live
lease, player transaction, or runtime activation is verified. This is not
a playable release.
