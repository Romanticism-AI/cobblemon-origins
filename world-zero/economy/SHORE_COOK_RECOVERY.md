# Shore Cook durable recovery experiment (unregistered)

V4 is unchanged. The V4 Cook pack can lose payment if interrupted after its counted ingredient debit or if its reserved inventory placement fails. It must not guess a refund or decide an output is missing merely by looking for bread. The OFF experiment covers only **two exact River Pith Q1 → one Meltwater Trail Cake Q1 (model 423245)**. It is a fail-closed SQLite journal and typed host interface, not a native inventory implementation, proof of native persistence, or a second way to obtain XP or items.

- Persist the exact order, world, owner, session, reserved normal inventory slot and revision before asking the host to debit. Final genuine zero debits close an empty order. An incomplete/partial debit stays unresolved and issues nothing. Full exact durable paid evidence advances the same order to paid.
- A delivery attempt rechecks the same owner's live authenticated slot and saved native inventory revision. It writes a distinct token with SQLite EXTRA before exposing the nonreconstructible dispatch response to a host. An unresolved grant blocks further orders and attempts for that owner, including after restart. Other characters remain independent.
- Only a token-matched native durable decision can settle the grant. Exactly one actual successful insert settles it permanently. An empty current slot is **not** evidence that the Cake was never delivered. To retry, the host must independently prove it has irreversibly closed the old token without any output; the new attempt then receives a different token. Neither token nor order IDs are forgotten.

Host integration requirements: attest each order/debit and each grant/decision against authoritative persisted native state, use an owner-wide monotone revision across sessions, pin each token to the exact copy of its dispatch, and make the output decision atomic with inventory persistence. Delivery uses a durable at-most-once token protocol on the host, not client input or a scoreboard assertion. Explicitly fence all old dispatch work before certifying absence. The repository's ordinary datapack does not provide these guarantees; without that host, nothing calls this experiment and no uncertain payments are retried, refunded, or auto-credited. There is intentionally no XP producer here. Mounting this alongside the old provider would not be a valid integration.

```sh
python3 -B -m unittest discover -s world-zero/economy -p test_shore_cook_recovery.py -v
```

The test double supplies controlled native-shaped receipts; the journal and subprocess tests use real SQLite, concurrency and an abrupt process exit after the committed dispatch. These tests validate journal conservatism, not native tokens, inventory durability, ordinary in-game exploitability or client behavior.
