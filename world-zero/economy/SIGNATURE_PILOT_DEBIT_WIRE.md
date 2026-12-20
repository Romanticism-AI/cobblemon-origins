# Sealed pilot debit wire (closed/off)

Native Java serializes the proven output of the existing pilot debit
observer, rather than accepting caller-declared transaction success.
The same strict ASCII receipt is consumed by the Python workshop escrow
controller. Each receipt binds the exact allowed recipe/path/grade,
world, owner, session, serial, order, payment, reserved slot, previous
and next consecutive retained save generations/digests, and ordered
concrete charged slots. No other family/path or arbitrary fields can
be imported. A bool, unrelated typed object, second receipt format,
metadata with no native observation, or malformed framing is refused.

The escrow independently requotes the exact canonical recipe and compares
every scope value and physical charge against that receipt before storing
its native-wire digest. Replay stays in one SQLite identity domain across
orders, serials, payments, save pairs and alternate title routes. Rows
created by the earlier pre-wire experiment are refused on open, not
implicitly converted to proof; a separate SQLite trigger refuses their
use by the plain genesis controller.

The wire is a representation of observations from the closed host, not a
network authentication mechanism, a standalone signed certificate, or an
authorization token. A forged but syntactically correct byte sequence must
not be accepted from an arbitrary producer. No public upload/packet seam,
player-save authenticator, inventory writer, or production host is
registered. This is an integration contract with an offline test.

The native official Minecraft 1.21.1 ItemStack reader produced the
same golden fixture accepted by Python:
`0401430e284a3a9ccd2ef056dbecf796f971e90e2cdcc2a231cdcbeff5ffcc71`.
Use the normal native verifier with `--official-names-fixture`, and
the Python suites from `SIGNATURE_PAID_ENTITLEMENT.md`.
