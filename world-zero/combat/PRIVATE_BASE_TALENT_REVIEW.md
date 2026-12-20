# Base-class talent review V2 (OFF)
Five selectable roles; reserved Guardian is not an adoptable class.
Historical alpha progression starts at level 1 with no earned point;
level 2..10 earns 9 points. Four historical A/B choices at levels 2,4,7,10
leave five points banked in the old ledger. Existing five exact practice
pairs are untouched. The separate pure V1-candidate resolver fills the
fifteen unnamed legacy role-tier pairs with thirty numerical alternatives.
The separate V2 review adds five prerequisite-linked A/B tiers at 3,5,6,8,9
for each role: fifty new alternatives, ninety options total including the
ten original practice options. All NEW coefficients and conditions remain
unapproved proposals, not binding native effects.

A V2 transition requires exact prior ledger, no prior V2 adoption, verified
authority and sequence; rejects replay, re-selection, cross-world profile,
wrong role, arbitrary XP, or spending outside the exact point budget. No
runtime/class/equipment provider is enabled; effect receipts still require
a real native host and one-effect adjudication.

Run strict Node tests and generate the offline comparison UI:
```sh
node world-zero/combat/test_private_base_talent_proposals.mjs
node world-zero/combat/test_private_base_talent_v2.mjs
node world-zero/combat/export_skill_tree_review.mjs ABSENT.html
node world-zero/combat/test_skill_tree_review.cjs ABSENT.html
```
The UI shows all five classes and supports level/choice/point preview,
never player save writes. Its DOM test is simulated; no game client.
