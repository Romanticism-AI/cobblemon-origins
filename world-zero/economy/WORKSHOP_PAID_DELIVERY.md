# Scoped Workshop conservation, proposed OFF

The exact integrated current provider a239db36… issues its actual recipe or
downgrade output **before** charging inputs. The mixed-grade transaction can
return on an incomplete later debit without removing that output. The direct
Articuno and sorting branches do not positively check the returned debit at
all, so the Articuno boundary can also keep the later craft practice and XP
on that refusal. Even absent a separately induced native failure, an
interrupted command prefix exists in which output has arrived and costs have
not been executed. The defensive tests reproduce these properties from the
real emitted commands with a controlled refused debit/prefix boundary.
They do **not** claim ordinary players can induce that failure in the
current default Minecraft instance and do not attempt a native reproduction.

The explicit replacement keeps all 15 paid recipe/quality variants and all
eight Q2/Q3-to-Q1 conversion paths, exact prices, scope, tier/quality/mastery
gates, present repair reserves, the Workshop inspection menu, and the
existing once-paid profession XP/first discovery. It selects one
independently empty normal inventory slot before payment. Every direct
native clear must positively report exactly its stated quantity; the existing
mixed-grade debit counters must settle fully. Only after all costs pass is
the internal recipe-bound one-shot paid flag set, and only its own delivery
can consume it and attempt one fixed, still-empty native slot replacement.
An item is not dropped on the ground or delivered to nearby players. If the
native insertion is not confirmed, no practice/rank/XP is credited. The
existing paid XP after a proper delivery remains unchanged. Sampled old
archive bytes are never rewritten.

This is deliberately **conservation, not a crash-recovery or automatic
refund implementation**. A real interruption or unexpected debit/delivery
failure after some materials were removed can leave those materials
consumed without an output. We don't convert that uncertainty into a mint,
refund, later XP, or permission to replay. Ordinary full-stock and
short-input controls are required *before* any debit. Real robust service
would need an independently reviewed atomic inventory commit/receipt or
exact grade-preserving, non-replaying escrow and refund protocol. Never
co-install with the prior Workshop pack. The current service/repair and
separate Shore Cook provider are not modified. No server, native transaction,
new EULA, or production activation was performed.

```sh
python3 -B world-zero/economy/workshop_paid_delivery.py EXACT_INTEGRATED_WORKSHOP ABSENT_PAID_DELIVERY_OFF.zip
ORIGINS_INTEGRATED_WORKSHOP=EXACT_INTEGRATED_WORKSHOP python3 -B world-zero/economy/test_workshop_paid_delivery.py -v
```

The complete current Integrated Candidate pack set with this replacement,
plus the standard Field Signs parser-only substitute, passed the official
Mojang 1.21.1 Java parser: **5,166 functions, 310,522 lines, 23,723 static
references, 0 rejects**. Seven defensive source/economy test groups passed
including the published old/new payment order, exact all-realm grades, all
eight sorts, unchanged reserve/court functions, and interleaved two-account
repeated craft/payment and once-only first-recipe XP. Output SHA-256:
**52e5c08c8d05143eb0f50f862f82952ba5ddc3cbf1133511344a2732c0df4421**.
