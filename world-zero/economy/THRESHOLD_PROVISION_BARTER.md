# Threshold provisions barter: Zapdos ↔ Moltres (OFF)

The established raw barter can exchange authentic home Timber, Fiber and
Copper, but the verified crafting graph consumes these ingredients at
their corresponding regional recipe courts. An imported raw ingredient
does not put a corresponding class, profession or repair capability in
the recipient's hands. This optional second lane deals in two existing
portable foods, not a new recipe, shop stock source, Gold price,
unlimited vendor or money conversion.

| Offer | Native nutrition | Native saturation | Eat time | Actual paid source |
| --- | ---: | ---: | ---: | --- |
| Zapdos Rushwater Trail Ration Q2 | 3 | 0.6 | 32 ticks | 2 Q2 Siltbud |
| Moltres Cinder Cap Crumble Q3 | 3 | 1.4 | 48 ticks | 3 Q3 Sootcap |

Both sides explicitly opt into these exact terms at the two already
certified dry feet. Faster eating and stronger saturation are
different uses; equal nutrition is not a claim of equal market price,
rarity, quality cost or player time. A participant can refuse; a raw
barter opt-in is not approval for this food lane. Each offers one unit
from a genuine paid item stack, gets the other side's actual metadata
in an independently vacant normal slot, and retains both their own
ordinary issued tool and local repair-material reserve (two Fiber or
three Copper). No realm or recipe gate is bypassed and the original
all-realm raw barter and its historical receipt do not change.

An offline exact source compiler verifies all 36 possible delivery
paths for the designated existing OFF paid products. The signed
Minecraft 1.21.1 native ItemStack/NBT fixture independently proves
each immutable native unit fingerprint after setting count to one.
The full native food components, display and typed custom data must
match the corresponding pinned digest; a similar label/food,
component change, or marker INT instead of BYTE is not a substitute.
The host has to read that fingerprint from the actual canonical
native item, not accept an apparent SHA digest from a player.

The scope shares the retained SQLite journal with old raw barter:
same account locks, globally one-use nonce, one process-local
dispatch handle, exact both-owner native atomic confirmation and no
automatic retry after unknown dispatch. A raw lane cannot dispatch a
food plan merely by holding the same offer nonce. Keep both routes on
one verified database for a world; two separate SQLite copies are not
a cross-database replay defense. There is no host registration,
public command, sequential /clear workaround, native trader or proof
that vanilla player files can commit both sides atomically.

```sh
export PYTHONPATH=world-zero:world-zero/platform:world-zero/continental:world-zero/economy
ORIGINS_ARCHIVE_JOB=EXACT_THRESHOLD_ARCHIVE ORIGINS_PROVISION_BARTER_PACKS=EXACT_OPTIONAL_COOK_OUTPUTS \
  python3 -B -m unittest test_provision_barter test_private_barter_settlement test_private_barter
python3 -B world-zero/economy/verify_provision_barter_codec.py EXACT_OFFICIAL_SERVER_JAR
```

Nineteen tests include four new provision controls, confirmed swap
state and donor metadata in actual SQLite, reserve/spoof/foreign
terms refusals, and cross-lane nonce/owner locking. The standalone
native codec verifies the two real stack descriptors with no game
launch or item mutation. The trade itself remains unregistered.
