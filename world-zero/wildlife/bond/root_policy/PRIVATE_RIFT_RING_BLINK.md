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

## Typed native reference (still unregistered)
The separate NativeRiftRingBlink gateway compiles against independently
reconstructed exact Mojang/Fabric/Cobblemon reference inputs. It reads
the real equipped offhand identity, already trusted native rooted ownership,
level/realm, current grounded Adventure pose and actual native swept
terrain via the existing typed Tide Slide checker. ItemStack identity
is only a consistency check after an independent server issuance, Psychic
Bond and room/movement permit. A legacy model ID or diagnostic tag cannot
issue a permit. Before requesting movement it repeats native state and
path checks. The external compare-and-move implementation, real equipment
ledger, active Bond ledger, signed room authority and restart-persistent
cooldown remain absent. The closed factory test refuses without authority;
no callbacks are registered or game launched. The same compile reference
rebuilds the historical fishing classes without altering their class digests.

A distinct candidate factory can now select the concrete same-world native
position writer after the same final independent permit and path checks.
It uses the pinned Java 1.21.1 server player
[`requestTeleport(DDD)V`](https://maven.fabricmc.net/docs/yarn-1.21.1%2Bbuild.3/net/minecraft/server/network/ServerPlayerEntity.html#requestTeleport(double,double,double))
(intermediary method_5859) and immediately rereads the world and exact
server position. Because the native API is void, a mismatch or exception
is ambiguous and invalidates that private policy instance instead of
allowing another movement attempt. It neither writes invulnerability nor
registers input. Both closed factories refuse missing authority. Exact
typed compilation passed; this does not establish native packet delivery,
real position changes, live permissions or the genuine permit provider.
