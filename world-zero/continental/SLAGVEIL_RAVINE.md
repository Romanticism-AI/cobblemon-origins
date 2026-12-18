# Slagveil Ravine (optional late Moltres geometry)

An optional level 7–9 landscape north of the actual Blackglass Hoist to
Ashen Crown macro corridor. It is not a dungeon, new sanctuary, shortcut
system, resource node, loot source or executable runtime. The smaller
sheltered tread traverses ash under a dark obsidian seam and passes an
abandoned prospect with a rubble work lip, open copper clamp, low channel
and asymmetrical lean-to. The exposed rim is a longer choice over the
same sheltered basin rather than a color variant.

The stage pins the exact eight-field geometry, Continental Masks, and the
original signed Kilnward macro proof. It adds only to empty coordinates in
`region/r.-2.4.mca`, not Kilnward Fumarole or Cistern Outwash's different
regions. Western and eastern tie foot coordinates are (-732,139,2304) and
(-630,143,2298); their recognized original road stances are 17 and 13 dry
steps away. There are 14/21 authored frontage columns adjacent to old
terrain in the corresponding tie zones. No underlying old columns or
blocks are changed; the two signed old corridor stances remain 160
shortest geometry steps apart. The central lee gap is left unbuilt, rather
than flattened into the old zigzag.

The actual new Anvil stores 15,239 new columns, 15,144 on a connected
dry surface under simple reciprocal step rules, and 106,767 new blocks.
Signed path lengths are 62/57 connecting spurs, 151 low and 349 high.
Every signed path passes support, three air cells, and reciprocal step
checks. Standing eye rays first hit the actual prospect copper and rim
obsidian. Official Mojang offline decoding independently read 210 chunks,
467 sections and 257,888 dry blocks in the revised region. Both build ZIPs
were byte-identical across repeats. This is not a native movement or a
Minecraft-client visual result.

```sh
python world-zero/continental/slagveil_ravine.py \
  Eight-Fields-Terrain.zip Continental-Masks.json.gz kilnward-proof.json unused-out
python world-zero/continental/compose_slagveil_geometry.py \
  Eight-Fields-Terrain.zip unused-out/Slagveil-Ravine-Private.zip unused-compose
```

The optional composition changes just one region and the receipt, with the
other 41 regions and README byte-identical. Coordinates or receipts are
not activated in a gameplay build. No existing save is an output.
