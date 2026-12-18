# Cistern Outwash · private Moltres terrain candidate

Two real Emberwell shoulders open into a dry flood fan below the sanctuary.
One trail follows ochre silt and the old **Split Weir**; the other climbs the
dark outer rim before returning. Basalt plugs appear only on ridges, and
tuff, mineral clay and terracotta follow the direction of past runoff rather
than mixing as decoration. The small open-air Split Weir has stone piers,
an oxidized water mark, and a spill lip keyed into the low rock. Every added
masonry block connects by actual faces to the ground. This does not add
flowing water, a gathering ore, wildlife, loot, or a workshop.

The original dry 17/18-edge paths from Emberwell to its two old toes are
unchanged. The alternative loops measure 299 edges low and 503 edges on the
rim between those toes. The new field has 15,056 columns (14,971 connected
floor columns under the conservative adjacent-height check), 92,677 blocks,
148 weir masonry blocks, 75 new native chunks, and 124 old chunk packets
literally unchanged. An independent Mojang 1.21.1 Anvil parse read 203
chunks, 360 sections and 231,265 dry blocks in the one region. This geometry
proof is not a gameplay walk, a rendered client or an alpha release.

    PYTHONPATH=world-zero/continental:world-zero/qa:world-zero/platform:world-zero \
      python -B world-zero/continental/emberwell_overflow.py \
      EXACT_PRIVATE_SIX_REHEARSAL EXACT_CONTINENTAL_MASK NEW_PRIVATE_DIRECTORY

The standalone private geometry ZIP SHA-256 is
`72b819f9e4a274559aef514a3a07af9ca3bebb96217d6b075b01703e2bc9684d`.
The six-field composition
`qa/gameplay/compose_outwash_geometry.py` keeps the other 41 region bytes,
contains no server configuration or packs, and independently decoded 4,843
chunks / 9,381 sections / 5,369,197 dry blocks. Its geometry ZIP SHA-256 is
`fd095768747ab27f5d3d03ed908acb0aee3e1be496d3d274ee9541fe72aadf9a`.
