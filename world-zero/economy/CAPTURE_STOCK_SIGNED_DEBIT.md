# Strict signed actual native debit stock v9 (OFF)

Fresh schema `origins/capture-supply-ledger/9/cb094-v2-paid-native-debit`
extends the separate v8 physical miss-return credit lane. No previous
SQLite schema is migrated. Before the local one-attempt throw STARTED row,
the stock journal requires an exact independent `PaidDebitAuthority`
instance and its private, immutable, owner-only 0600 native receipt source
from the actual Cobblemon debit callback. Its HMAC key is distinct from all
stock, throw, barter, return, miss, shared lane and coordinator keys.

The exact canonical native debit payload must independently match the
reserved mode seat, actor/session, retained original entity/Pokemon,
paid reservation, original paid proof, count-one mode fingerprint,
actual projectile, saved world tick, main-hand hotbar slot and exact
physical full-inventory selected stack count before and after (one
unit decrement). Its SHA256 must equal the actual native independent
proof in the stock throw correlation. Two source reads must agree.
An absent source leaves the shared dispatch unresolved. An independently
authenticated but incompatible native debit (wrong original, selected
count, paid proof, etc.) is durably recorded, quarantines the shared scope,
and cannot be replaced by a later source.

The immutable raw native payload/tag and projectile/proof uniqueness
commit in the same local SQLite transaction as STARTED. Later stock
settlement, durable replay, wildlife paid token matching and exact missed
return all recheck the stored signed debit; no unverified digest-only
fallback. A distinct actual original mismatch remains quarantined even
after a legitimate signed native debit. No physical item addition,
native capture/return grant, registered worker, active host or migration.

Real SQLite synthetic rehearsal includes entire earned food/metal stock
harvest/craft/barter and exact throw, private actual-format spool HMAC
source, missing source refusals, cryptographically valid wrong-count
source held, durable reboot with original temporary test receipt removed,
tampered persisted tag refusal, exact native miss return and continuing
ordinary harvest. The independent wildlife native debit transport supplies
its own detached Java→Python evidence tests. No actual game launch.
