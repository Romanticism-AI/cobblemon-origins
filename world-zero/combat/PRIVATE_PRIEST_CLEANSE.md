# Cleansing Pulse · Stillwing voluntary exercise (OFF)

A distinct utility candidate, not a balance approval or part of the live
Priest kit. It removes **only Vanilla Slowness**, from one different living
Adventure ally who explicitly consents at the exact Articuno Stillwing court.
There is no healing, group aura, auto-party consent, PvP, native Pokémon
effect, XP, item, or completion reward. Ordinary Priest Aid and Sanctuary
Drill are untouched, including their own consent and cooldowns.

| Player command | Private court behavior |
|---|---|
| `/trigger owpc_use set 1` | Opt in for one Slowness cleanse for up to 400 active ticks. |
| `/trigger owpc_use set 2` | Withdraw. Pending withdrawals resolve before casts in the same tick. |
| `/trigger owpc_use set 3` | Aim at a visible, consenting ally and attempt one cleanse. Another Priest can be the recipient; the caster cannot. |

The current same-home realm, canonical class, exact court, three-block range,
grounding, Adventure, life and arrival protection are verified. Leaving the
court, switching mode, disarming or losing an entry prerequisite clears
eligibility/consent. Death and disconnect counters prevent borrowed consent
after a return. Scope is rechecked at the application, and the actual current
entity NBT must show Slowness in the native effect list. The current
compiler only selects the eligible player under the caster's native eye
ray with line of sight, even when multiple allies have opted in. Walls,
looking away, and looking at an ineligible status do not consume
consent or cooldown. The ray and scope are checked again before applying.
A lethal-tick actor is refused, and queued inputs do not persist after
logout. A missing target or failed native effect clear never spends
consent or the provisional 160-tick cooldown. The selected ally's
one-shot consent is consumed only after the exact `effect clear` succeeds.
There is no automatic phase, mount, production integration or live pack.

```sh
python world-zero/combat/private_priest_cleanse.py EXACT_ARRIVAL_PROOF.json PRIVATE_CLEANSE.zip
ORIGINS_ARRIVAL_PROOF=EXACT_ARRIVAL_PROOF.json python -m unittest discover \
  -s world-zero/combat -p test_private_priest_cleanse.py
```

The optional **historical** Vanilla protocol scenario predates aimed selection and only accepts the reviewed Stage20
hosted inner rehearsal `865e134a…2f6`, the byte-exact compiled cleanse
pack, and explicit authorization for this disposable fixture:

```sh
bash world-zero/qa/gameplay/test_priest_cleanse.sh REHEARSAL.zip RECEIPT.json \
  PINNED_JAVA_1.21.1_SERVER.jar EXACT_ARRIVAL_PROOF.json --accept-eula-for-this-fixture
```

Three unprivileged bots use ordinary Articuno class selection and play
triggers. The fixture operator only positions them in the court and
sets harmless Vanilla training effects; historical resolution comes from
player inputs and real effect NBT. The scenario checks no consent,
wrong debuff, self opt-in, two targets, second-Priest receipt, withdrawal,
early recast and post-cooldown recast; Weakness and physical health must
remain unchanged. It also checks no XP, clean disarm and shutdown. The
test uses local Vanilla, not authenticated Cobblemon or production.

The focused Vanilla 1.21.1 run passed on the exact reviewed archive and
cleanse pack (`a28f9f7b…6256`). Native NBT confirmed that the other Priest
lost only Slowness and kept Weakness; the caster's Slowness and the withdrawn
Rogue's Slowness persisted. Natural cooldown expiry and a fresh opt-in later
allowed only the Rogue's cleanse. Both successful casts consumed one consent.
All three players stayed at 20 HP / 0 XP. Private and canonical entry/class
gates were disarmed, shutdown was clean, and the original ZIP hash did not
change. The known recipe-book decode was excluded; no unexpected protocol
partial reads were recorded. This is not visual, PvP, authenticated native
Cobblemon, Bond, or production balance evidence.

The exact historical compiler is selected explicitly with
`--historical-replay` in that wrapper and is covered by a byte-hash
regression. Current aimed, lethal-tick and offline-intent paths have
compiler/codec checks only; no current client cast, native Cobblemon,
or production install is verified.
