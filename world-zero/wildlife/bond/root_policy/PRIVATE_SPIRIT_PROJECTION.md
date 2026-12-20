# Spirit: dormant private damage-type proposal

Spirit relabels part of the physical amount of **one** already admitted
direct class hit. This does not grant a Bond, active class skill, damage,
a proc, or a reward and does not use the species' first type as a fallback.
There is no registered callback, mod initializer, datapack, command,
stat scaling, PvP change, or integration with any active talent.

The pure projection takes the existing pre-mitigation all-physical amount
as integer milli-damage (1 HP = 1,000 units). A private experiment must
explicitly choose 1–2,500 basis points (maximum 25%, not a balance ruling).
For input *d* and rate *b*, elemental = floor(d × b / 10,000); physical =
d − elemental. Remainders stay physical. For example, 10,003 units at the
cap gives 7,503 physical and 2,500 units of the one attested element.
Zero conversion leaves the original unchanged. No extra raw damage;
eventual post-mitigation outcomes could differ by type. A future
consumer must use one atomic typed damage calculation, not deal two hits
or attribute this projection as its own event.

## Trust and refusal

- The existing pinned RootBondPolicy must reaccept the exact twice-read
  native specimen, ownership, standard rooted form and current admission
  linkage. Eligibility alone gives no active skill mapping and no element.
- A future server-owned registry must attest exactly one **current** bound
  element on that exact specimen and binding handle, including verifying
  that the element is admissible. A type listed by the species, client
  arguments, scoreboard tags, or a synthetic fixture cannot attest this.
- Both observations must agree on the same current server tick, role,
  authenticated session, world, private encounter instance, admitted
  attacker, explicitly controlled PvE receiver, binding and native
  action. Player, uncontrolled, mixed/pretyped, healing, DoT, counter,
  proc, missing/ambiguous/stale/replaced samples fail closed.
- The experimental instance binds one server thread, one admitted
  player/session and one controlled receiver. Host action identities must
  be unique, unforgeable and stable, with a strict monotonic sequence;
  duplicate identities and older sequences are rejected. A valid hit rounded down to zero conversion still consumes its
  action identity and sequence. After 1,024
  adjudicated hits, fail closed rather than evict. There is no
  re-arm/reset on this instance; a future host must never open a second
  ledger for the same native session/encounter or reissue prior actions.
  Denial yields no projection, not a damage cancellation request.

The current NativeRootBondEligibility only reports native root eligibility;
it has no binding ledger or verified element. The post-action HP witnesses
are not a synchronous, trusted pre-mitigation action hook. Consequently
there is **no host** in this candidate and no real-session claim. The
admission, element and action observations here are synthetic tests of a
package-private boundary. Approval of Spirit's design direction is not
approval of the test cap, balance, or activation.

```sh
python3 world-zero/wildlife/bond/root_policy/test_spirit_projection.py \
  --catalog /path/to/exact-stage-II-0.22-catalog.json --jdk /path/to/jdk21/bin
```

This starts only the isolated Java test program, never Minecraft.
