# Blackglass Copper: prefer one exact existing stack (OFF)

Stock and Fresh Beats Blackglass previously rejected gathering when all 36
main slots were nonempty, even with a matching Copper stack of 63. Keep the
original 36 empty-slot alternatives byte-for-byte. Scan those same slots
first for an exact same-grade stack with count 1–63. Match the full serialized
native component map as well as carrier and grade. Do not merge renamed,
additional-component, other-grade, oversized, offhand or armor stacks.
Temporary storage is cleared before and after synchronous comparison. An
attempt blocks alternative output; success requires an observed exact +1 in
the same slot before canonical wear, cooldown and XP. No change to tool,
territory, shared stock, timing, grade, or XP rules.

The signed offline Java test uses the official 1.21.1 server bundle SHA
e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb.
Extract its inner version and dependency JARs into an isolated directory.
Use ORIGINS_BLACKGLASS_NATIVE_CP=/that/directory/* and point
ORIGINS_BLACKGLASS_STACK_INPUT at the stock or Fresh Beats archive. Run
python3 -B -m unittest test_blackglass_stack_delivery with the project
economy PYTHONPATH. Native set_count +1 can produce 65 if sent a full stack,
so the 1–63 predicate is required before mutation. Native NBT path equality
and exact generated component literals are also verified. The Python
inventory runner proves command boundary cases, not live gameplay.

Replace the single Blackglass provider only, never stack versions. This is
not a runtime mount or a native save atomicity guarantee. Parser acceptance
with other optional replacements does not supersede their pinned peer
digests: the independent Moltres Rivet reserve has an exact stock Blackglass
dependency and needs separate authorized composition before use.
