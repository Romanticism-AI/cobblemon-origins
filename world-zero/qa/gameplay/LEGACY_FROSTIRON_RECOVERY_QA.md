# Legacy Frostiron recovery: portable synthetic QA (not run)

The historical 865e rehearsal has no legacy `origins_forge` datapack. The
separate, previously tested Hangingwater **supervised training** fixture uses
different packs/tags and forbids seeded inventory. Do not install this
fixture there or use that test's approval for this one.

Dry check from this directory:

```sh
python3 -B build_legacy_frostiron_fixture.py "$NEW_ZIP"
node --check legacy_frostiron_recovery_native.mjs
node legacy_frostiron_recovery_native.mjs "$PINNED_SERVER_JAR" "$NEW_ZIP" --check-pins-only
```

The fixture has one synthetic Articuno court, no seams, and the actual
unchanged forge compiler functions. SHA-256:
`d3bdbd123aeb8242dfe1e586564e1291bd6c9985dbe59430bc820c2d79672ca1`.
The official Vanilla Java 1.21.1 parser accepted its 29 functions / 274
lines (zero rejected), and repeated builds were byte-identical.

Only with **separate explicit authorization for this exact disposable
fixture** and no other Java server, use the locked Mineflayer dependencies
(`npm ci`) and substitute
`--accept-eula-for-this-legacy-frostiron-synthetic-fixture` for
`--check-pins-only`. The runner uses a new flat loopback world, never an
existing world. Setup places the sole ordinary player at one synthetic
forge, assigns qualified test scores and gives the exact legacy model+tag
pick at 1 use, one of each correctly tagged ore grade, one counterfeit
model, and inert cobblestone filler. These are fixture stocks, not natural
harvest or earned player qualification.

The ordinary player uses `/trigger owzf_work set 8` with all slots filled:
no authentic stock debit, paying grade or wear change. The fixture removes
only its own last cobblestone filler. The same trigger must spend Q1 + Q2,
leave Q3 and the counterfeit, deliver exactly one Q1 and no Q2/Q3, then
deny replay without altering stock. Ordinary order 5 must spend the
one Q1 ingot and change wear 1→9. A further order 8 must deny a healthy pick.
Every inventory observation uses a read-only `clear … 0` count. Clean exit,
all dimensions saved, and disposable-world removal are mandatory.

This test does not verify real terrain, mining, earned qualification,
client authentication, Fabric/Cobblemon, or production behavior. There is
no runtime receipt yet.
