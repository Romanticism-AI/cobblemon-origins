# Front Guard: private Level 2 tradeoff

This candidate attaches a concrete effect to one of the already selected
Level 2 branches, in the verified baked Frostpine practice only. It is
off after boot, and must replace the existing private Drills pack in a
reviewed fixture. Never co-install both packs with the same namespace.
Other roles, the inert target and hit behavior remain unchanged. No
selection or points are given. The normal talent menu still has no
effects by default.

| Branch | Resistance I | Action recovery |
|---|---:|---:|
| Baseline | 40 ticks | 180 ticks |
| A: Braced Guard | 60 ticks | 180 ticks |
| B: Ready Guard | 40 ticks | 160 ticks on successful self guard |

The two candidates trade coverage per use for earlier recovery. The hook
revalidates the real level and point ledger at each use and never supplies
a missing selection. Disarming the parent cancels the candidate gate; the
narrow talent arm requires the actual baked lane and enabled talent
registry. The normal role behavior is retained whenever the candidate is
off or no qualifying branch was selected. Values are for private testing,
not approved Alpha balance or native battle guarantees.

```sh
python3 world-zero/combat/front_guard_talent_trial.py --proof FROSTPINE-PROOF.json \
  --job FROSTPINE-SPARSE.json --out Front-Guard-Talent-Trial-OFF.zip
ORIGINS_HUNTS=PATH_TO_HUNTS python3 -m unittest discover -s world-zero/combat -p test_front_guard_talent_trial.py
```
