# Named talent and private practice integration V7 — OFF

The old menu offered only A/B. This replacement retains every existing
choice, button, XP threshold, point charge and scope, and adds accurate
English preview names for nine independently documented class/level
pairs. Undefined choice names/effects remain explicitly unresolved.
The menu does not activate a talent.

The exact V6 successor 10fc64e558fa1c1e0f01ba9a5022f1e7f2354dd63ac573b5c76f13a368ea0df9
has 22 members: only the named Talents and combined Drills replacements
and two optional Priest/Rogue private practice members differ; 18 V6
members remain byte exact. Warrior/Hunter/Mage Level 2 choices reuse
the reviewed private triad, while Rogue/Priest Level 4 reuse scoped
Stillwing practice. They are default OFF, not unrestricted combat.
Prior historical triad has real unprivileged Vanilla practice evidence;
this new integration has not undergone native gameplay. Guardian still
requires its separately authenticated private approval and native effects.

All 5,204 functions / 23,837 static references checked together with core.
The full V7 official parser was killed by memory limits. A separate
official parser pass decoded the exact four new/changed members
(91 function files / 934 lines, zero rejects). The byte-identical
18 other members and core had the previous completed V6 syntax audit;
the current entire set's static references were independently rechecked.
This is a compositional syntax proof, not a full-run or native client
claim.

```sh
python3 -B world-zero/qa/build_integrated_talent_practice_review.py V6 TRIAD PRIEST ROGUE CORE OUT
python3 -B world-zero/qa/verify_talent_practice_delta.py V6 V7 CORE MOJANG_1_21_1_SERVER.jar
```

V8 5553c8bf1638d31d331c620171a40fc1ad7bd13f0cea5060e322da5f666c9693
adds one exact aimed Stillwing Priest Cleanse member, keeps all 22 V7
members byte-identical, and retains separate one-shot consent and
actual Slowness/line-of-sight conditions. Eight regressions passed.
Together with the exact core, 5,219 functions / 23,864 static references;
the official changed-member parser decoded 15 functions / 121 lines,
zero rejects. The other 22 rely on the corresponding exact retained
V6/V7 parser evidence, not a new full parse or gameplay.
