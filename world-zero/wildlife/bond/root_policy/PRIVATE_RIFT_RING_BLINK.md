# F007 Rift Ring Blink effect (OFF, standalone)
The approved F007 effect is a four-block Blink at 25 seconds cooldown
without invulnerability, distinct from Teleport. This is a conservative
private candidate for the existing level 2–10 Articuno Mage Rift Ring. It uses a flat
forward sweep with dry support, loaded columns, body clearance and the
existing reviewed room boundary. The candidate never crosses a ledge,
water, wall, or an occupied collision volume. The host must attest the
current native ownership, Psychic affinity, exact ring instance, movement
permission and rooted Abra. Neither a scoreboard nor an item model ID is
native proof.

The same server account policy preserves cooldown if the equipped ring or
session changes during that server process. A sequence may be adjudicated
only once and failed checks don't spend cooldown. If the outcome of a
write is unknown, this lease fails closed. A future native host must
serialize one policy per account, persist cooldown across process restart,
and implement an actual atomic compare-and-move, including the final
collision and authority recheck. No callback is registered and no actual
native movement, authentication, item issuance, or live gear was tested.

```sh
python3 world-zero/wildlife/bond/root_policy/test_rift_ring_blink.py --catalog exact-catalog.json --jdk /path/to/jdk21/bin
```
