# Colored Feather — F004, original hand-keyed inventory review

A broad russet and slate-blue split vane, ivory rachis, and deliberate
barb cuts at native 16×16. Unlike Amber Plumage, this reads as a single
feather/quill. The stock item and original art were compared, not copied.
The descriptor is still proposal-only even though the design name is in
the approved Stage II notes.

This explicit option replaces the previous six-item visual review, never
stacks it. It leaves all six canonical textures and their boundaries
unchanged, using the previously reserved *proposal* 642018 and immediate
fallback 642019. No game item, drop table, reward or source approval is
created. It is not an installed resource pack.

```sh
python3 -B world-zero/art/colored_feather/extend_drop_review.py \
  SIX_ITEM_VISUAL_REVIEW.zip EXACT_DROP_REGISTRY.json ABSENT_REVIEW.zip
```

Exact generated output: a617a7bb267aec64baae78ce6407d28d5c993a4dd62ab09f9ca2dfcccfc7916f.
