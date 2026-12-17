# Negative control only: uncertified wild battle observer

Build separately with `python build.py --loader /path/to/pinned-fabric-loader-0.20.1.jar --javac /path/to/jdk-21/bin/javac --out /new/qa.jar`.
This jar must not accompany a production build. Use only in an independently
authorized, disposable local Fabric server with exact Minecraft 1.21.1 and
Cobblemon 1.8.4, loopback, online mode, empty enforced whitelist, and no
candidate binding or reward addon. Never use an existing server save.

The probe registers only a Fabric server-start callback and inspects the native
Cobblemon declaration/provenance. It does not read or subscribe to
`BATTLE_ENDED`. It asks the ordinary observer factory to refuse an
uncertified host and expects `ORIGINS_WILD_BOOT_QA_OFF`. The negative host
has no target binding and attempting a lookup or observation throws.
Check zero players with the native `list` console command, then stop cleanly.
This does not demonstrate that an affirmative host can subscribe or that a
combat callback will be received.
