# Optional native wild-drop end observer

`WildDropEndObserver` is not in any Fabric metadata, bootstrap or reward path.
Its explicit private-server factory accepts only the exact normal shipped 1.8.4
jar loaded by Fabric, not an arbitrary file supplied as proof. A modified,
remapped or differently sourced jar fails closed. Opening and closing require
the server thread and every native observation checks it again.

The end snapshot requires PvW victory, one live player actor, one remaining
wild entity, original/specimen identity and fainting, a base form and exact
faced-opponent participation. The host boundary still has to attest the durable
reservation and original live player and wild entities being present in the
same active instance. The end event can occur after the wild entity is gone;
such endings are intentionally discarded rather than replacing missing
evidence. Battle IDs do not replace the server's encounter identity.

Verification: compile the isolated Java source with JDK 21, then run
`python world-zero/wildlife/verify_cobblemon_drop_abi.py /path/to/pinned.jar --javap /path/to/jdk21/bin/javap`.
No actual listener subscription, Minecraft player, combat, inventory operation
or bridge to outbox/staging is exercised by these offline checks.
