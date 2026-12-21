# Ashford Channel — sequential final ash cave (OFF)

Earlier sibling habitat was buried by the final expanded terrain. This is a direct authored addition on the actual final Articuno V2 predecessor, not a clipped or transplanted volume. New west ridge follows the old ash drainage, with a real hollow rather than an open pit. Basalt ribs and tuff floor under a roof, a small reused timber brace at the mouth and distinct open south fissure give the proposed F070 Ekans L3 den geographical habitat; no spawn permission.

- Separate north/south regional routes, 32 and 34 dry steps; actual cave mouth and independent fissure 7 and 10 steps from bed.
- Numel → bed → Cinderline 935 + 1128 versus native direct 1857 (+206 optional steps).
- 1,822 new columns, 1,816 reachable, 30,773 native blocks, 557 root contacts. Existing 178,704 dry standing distances exact from each regional anchor. No old native materials removed or replaced.
- Existing 42 signed global route distances and previous composition proofs retained. Source pins exact SHA and rejects mismatches.
- Official 1.21.1 Mojang region/NBT/block codec reads 18 changed chunks, 50 sections, 42,889 dry blocks. Root independent 1,735 fixed block occurrences / 1,217 unique predicates, 4,728 relative start/yaw samples and 16 drill ray steps passed.

```
python -B world-zero/moltres/ashford_channel_final_ash_cave.py PARENT.zip MASK.json.gz CATALOG.json CANDIDATE.zip CODEC.zip
python -B world-zero/qa/verify_ashford_channel_final_ash_cave.py PARENT.zip CANDIDATE.zip SIGNED-ROUTES.json
python -B world-zero/qa/verify_anvil_with_minecraft.py CODEC.zip --server-jar SERVER.jar
```

Native geometry review only, no runtime, activation, native player, client screenshot or visual approval. Previous exact predecessor remains an independently reproducible review and no binary is tracked.
