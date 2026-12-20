# Zapdos Blacksmith foundation and unavailable Signature Equipment

Riveted Oreguard (Aron F033) asks for Q2 Blacksmith practice in Zapdos. The reviewed Workshop only issues Zapdos Artisan and Alchemist practice; it initializes the Blacksmith score but cannot increment it. The equipment pilot also refuses its reserved Guardian role. The quote now reports and refuses both blockers before examining materials on either path. The closed proposal remains in the design catalog; Articuno and Moltres continue to support exact optional common-only and rare-substitution quotes. No rates, drops, class assignment, or Lv3/6/10 admission are changed.

The separate **OFF** foundation experiment adds one actual source-level paid Q1 order at the signed Zapdos Workshop (672.5, 79, 290.5): 1 Lockbank Silt Clay Q1 and 1 Stormfern Fiber Q1 create the trial Sluice Casting Mold Q1. This mold is a uniquely tagged brick with no new resource pack model, no market/salvage/cashout rule, no equip effect, and no other recipe consumes it. Its concrete player benefit is **one paid local Blacksmith practice**, not global XP or Gold. It consumes none of the protective Stormfern Wrap reserve. A second order cannot pay or earn again. The trial uses the existing signed court and fresh click, grounded actor, exact net input predicates, independent vacant slot, counted payment before insertion, and receipt before practice. It does not attempt refunds or claim crash atomicity.

Stormfern Fiber uses the exact canonical issued model 423231. Lockbank uses the separately authored sparse issuer for model 423250 and exact `lockbank_silt_clay` provenance. That issuer requires character level 3 and remains an independent private lane. Do not infer current integrated clay supply or call this a mounted training fix. The foundation does not activate the issuer, equipment, class, or Level 10 progression, and it cannot itself make the Aron quote payable. Exact current Shore Cook continues to bind its original paid Workshop peer, so replacing Workshop with this alternate cannot be called approved runtime composition. Offline combined parsing is syntax/reference validation only.

```sh
python3 world-zero/economy/zapdos_blacksmith_foundation.py \
  --paid-workshop /path/to/ORIGINS-Workshop-Paid-Delivery-OFF.zip \
  --graph world-zero/profession_chains.json --out /path/to/Zapdos-Blacksmith-Foundation-OFF.zip
ORIGINS_EXACT_PAID_WORKSHOP=/path/to/ORIGINS-Workshop-Paid-Delivery-OFF.zip \
  python3 -B -m unittest discover -s world-zero/economy -p test_zapdos_blacksmith_foundation.py -v
```
