# Stillwing voluntary Priest aid exercise (OFF)

This is a separate private exercise, not a new approved skill or a complete
Priest kit. The existing self-only Sanctuary Drill is unchanged. The optional
pack is not included or armed by normal ORIGINS builds. It is scoped to the
exact reviewed Stillwing Sanctuary court and the canonical Arrival/Class
gates. The in-game instructions are visible only to eligible players at that
court after a private operator explicitly arms the add-on.

| Player input | Effect |
|---|---|
| `/trigger owpy_use set 1` | A non-Priest volunteers to receive aid for at most 600 active ticks at this court. |
| `/trigger owpy_use set 2` | Withdraw immediately. |
| `/trigger owpy_use set 3` | An eligible Priest attempts aid to one unique wounded volunteer within three blocks. |

The caster and recipient must be living, grounded Adventure players with
the same exact Articuno home/profile at the court, outside arrival
protection. There is no enrollment by a target tag, auto-party membership
or healing of monsters. Leaving the court, switching mode, disarming,
or losing a prerequisite clears consent. Meeting the stored death and
leave counters is required too: a death or leave/rejoin cannot reuse the
old opt-in. Health and max health are read from the actual entity. No
wounded candidate or multiple candidates gets an explicit refusal without
cooldown. A unique candidate is revalidated before vanilla Instant Health I
(up to four health points, no PvP damage). The accepted caster has a
200-active-tick cooldown. No inventory modification, battle result, XP,
currency, item rewards, Bond or affinities are awarded.

## Compile and verify

```sh
python world-zero/combat/private_priest_aid.py EXACT_ARRIVAL_PROOF.json PRIVATE_AID.zip
ORIGINS_ARRIVAL_PROOF=EXACT_ARRIVAL_PROOF.json python -m unittest discover \
  -s world-zero/combat -p test_private_priest_aid.py
```

Only with authorization for a disposable private Vanilla fixture, run:

```sh
bash world-zero/qa/gameplay/test_priest_ally_aid.sh REHEARSAL.zip RECEIPT.json \
  PINNED_JAVA_1.21.1_SERVER.jar EXACT_ARRIVAL_PROOF.json --accept-eula-for-this-fixture
```

That scenario uses three unprivileged real bot connections and class menus,
native injury from controlled falls, volunteered/withdrawn consent,
spectator/outside-court controls, ambiguity, one ally heal while a separate
wounded player remains unchanged, cooldown and real death/protection.
It writes no target tags, owner data or health and uses no fake cast result.
World and addon hashes are recorded separately. It is an offline-auth
Vanilla test only, not a real identity or Cobblemon claim.

The focused Minecraft 1.21.1 run passed: both Rogue volunteers had 16
health after genuine four-point falls. No opt-in or ambiguous opt-in left
both at 16 and cooldown at zero. After one withdrew, only the remaining
volunteer returned to 20; the nearby wounded observer stayed at 16.
The native heal started the 200-tick cooldown (197 when read). A fresh
wounded volunteer was refused while recovering. Real death erased
that player's consent, and the protected home respawn could not opt in.
The fixture disarmed and shut down cleanly with no XP granted.

## Same-tick consent

An eligible recipient's queued withdrawal takes priority across the whole
court before opted-in recipients are refreshed or anyone casts. The target
check also rejects a queued withdrawal directly. A denied cast does not spend
recovery. The level-four candidate inherits this rule; its explicit historical
replay option reproduces only the immutable older test fixture.


## Optional Frostpine field lane

Export with `--frostpine-field` instead of mounting a second aid pack.
This is the same command namespace and must not be co-installed with the
court or level-four addon. It is off on load. The field offer reuses the
actual bounded Frostpine drills lane and the exact authored block witnesses;
both the canonical drills gate and the separate aid gate must be armed.
The normal player must be a grounded, unprotected Adventure actor in the
lane. Releasing consent denies same-tick aid, and only a successful heal
charges cooldown. It does not apply to a live Pokémon battle or grant gear,
XP, Bond, or loot.

To reproduce the isolated field pass against the reviewed Vanilla rehearsal,
run the normal `qa/gameplay/test_priest_ally_aid.sh` command with the final
`--frostpine-field` flag. This profile uses controlled native falls and
operator staging, not an ordinary journey or authenticated Cobblemon.
