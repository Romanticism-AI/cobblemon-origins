# Workshop atomic native exchange (OFF review)
The exact current Workshop pack b9c1df91… has 15 paid grade recipes for Frostiron Brace, Stormfern Wrap, Reedlock Poultice, Blackglass Rivet, and Cistern Fitting. The existing reviewed command layer debits before output. Its separate debits can still lose a first ingredient if a later debit unexpectedly fails. Bounded execution of actual generated commands reproduces this for each of the three multi-ingredient recipes. This is a failure injection, not a live player-loss report.

The proposed native projection compares all 41 persistent slots, selected hotbar, exact native output fingerprint, least-eligible grade debit order (Articuno exact grade), capacity, native court/eligibility, and repair reserve. It preserves old practice/rank and global XP/first-paid progression, without issuing new items or altering the recipe pack. Fresh enrollment only. A write-ahead SQLite journal durably fences a nonce and a single unresolved owner transaction before a single host invocation, records exact after-state verified in one authoritative player file, and refuses ambiguous restart rather than retrying. No sequential /clear compensation. The native Java boundary compiles against official pinned Minecraft intermediary and projects detached real native stacks. The same-file durable host and cross-process authenticated registration/freeze are **not implemented or installed**; journal tests use explicit synthetic local atomic JSON host, not real player.dat. No claim of crash-atomic gameplay or activated economy.

Frostiron Brace additionally requires one unique same-grade real smelt receipt binding two commercial Ore to one Ingot, an exact earned level-six commercial profile and previously issued native Moraine Pick serial. Native training fingerprint fails closed. Receipt fixtures test policy only, not actual authority, delivery or trade custody. No commercial issuer is registered here.

Replay:
```sh
PYTHONPATH=world-zero:world-zero/economy:world-zero/continental:world-zero/platform:world-zero/qa:world-zero/zapdos \
ORIGINS_WORKSHOP_CAS_REVIEW=/path/to/atomic-cook-exchange-29-OFF.zip \
ORIGINS_WORKSHOP_GRAPH=world-zero/profession_chains.json \
python -m unittest discover -s world-zero/economy -p test_workshop_native_cas.py -v
python world-zero/economy/native/workshop/verify_workshop_native_projection.py /path/to/pinned-inputs
```
No server/EULA, installation, live writes, or balance approval.
