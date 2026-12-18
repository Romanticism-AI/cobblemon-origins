# Mage Burst: two private Level 2 choices

The exact Frostpine practice ray has a range-for-power choice, rather than
a second button that simply adds damage. **Long Focus** (A) extends the ray
from 18 to 22 half-block samples and drops nominal practice damage from
three to two. **Condensed Pulse** (B) uses only 13 samples, increasing
nominal damage to five. Both preserve the original 180-tick recovery, ray
obstruction, exact fixed lootless practice target, ordinary Mage admission,
and no player targets. Nominal power is not the actual Vanilla HP loss
after armor. This does not add a Pokémon ability or settle class balance.

Unchosen or noneligible profiles retain the existing base spell; the
private gate also must be enabled explicitly after the already reviewed
baked lane, class and talent gates. Reload and operator disarm restore
the OFF behavior. No choices, XP, talent costs, Bond, target registration,
new entities, realm availability or live packs change.

Build with the exact native-approved Frostpine source job and proof:

```sh
python3 world-zero/combat/mage_focus_talent_trial.py \
  --proof Frostpine-Hollow-Proof.json --job Frostpine-Hollow-Sparse-Job.json \
  --out Mage-Focus-Talent-Trial-OFF.zip
```

The private candidate replaces only the Drills package on a disposable
trial. Do not install it alongside stock or another overrides pack. The
unit tests verified exact diff, deterministic package, visibility
inheritance, target scope and unlocked branch guards. The official
Minecraft 1.21.1 parser audited it together with the canonical companions:
2,985 functions, 152,061 lines, zero rejects. No native players have tested
this upgraded candidate yet, and the parser did not launch a game.
