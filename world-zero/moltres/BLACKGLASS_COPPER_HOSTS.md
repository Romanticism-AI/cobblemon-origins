# Blackglass Copper, optional physical placement proof

Three normal copper-ore host positions are corroborated by the exact approved Scoria Foothills job: basalt on the shoulder, calcite at the rib, and terracotta on the dry fan. Each host is just off the authored route and faces a separately reachable same-height working stand. The field can still be crossed in both directions with all three hosts inserted in the offline geometry model.

The existing realm_harvest profile is checked as static source data (never imported): its host is copper_ore, its tool is Ashford Pick 423232 (wooden pickaxe), and its material is Blackglass Copper 423233 (raw copper). Those identities are references only. This addon neither rebinds old anchor offsets nor starts placement, mining, cooldowns, durability, rewards, gathering state or a realm. There is no load/tick hook, player trigger, item grant or background replacement.

    python world-zero/moltres/blackglass_copper_hosts.py \
      --mask /path/to/Continental-Masks.json.gz \
      --field-job /path/to/Scoria-Foothills-Sparse-Job.json \
      --field-proof /path/to/Scoria-Foothills-Proof.json \
      --harvest-source /path/to/approved/world-zero/realm_harvest.py \
      --output /new/path/copper-hosts

For a separately authorized disposable test only, a server operator may invoke an individual function listed in the proof. It requires the completed build, loaded Overworld cells, matching actual floors, clear footing/headroom, no players online, and no entity intersecting the write. If the host is normal copper ore already this is a no-op; any other present block fails closed. The only permitted write is vanilla setblock keep into exact air. A separate read-only verify function confirms current host and footing. Nothing here should be installed against a user save or an existing live environment. Native parsing is not an installed or client-tested ore interaction.
