# Private Arrival/Class input witness (unregistered)

Pinned Java Edition 1.21.1 intermediary bytecode exposes two separate routes:

- Plain command C2S is class_7472. Its command accessor is comp_808. The
  play listener method_43667 receives that exact packet and supplies its
  captured Runnable to method_44337. That method checks illegal characters
  and chat visibility, then hands off to MinecraftServer.execute. The captured
  original-packet target is method_44356(class_7472), immediately before the
  native parse/execute method_58590.
- Signed command C2S is class_9449. Its listener is method_58580; message
  acknowledgements are validated there before it goes through the shared
  queue to method_58588 and native method_45010. This is not the plain
  command route and is deliberately unsupported here. Neither path is
  the ordinary player chat-message event. Native trigger uses objective
  argument, literal set, and integer; no signable chat argument is present.

The draft accepts only the plain original packet in the already-admitted
native session's exact private Archive or home class court. It requires an
independent trusted ingress witness for the currently executing plain
packet-bearing server-thread frame, then rechecks the same frame, actor,
world, handler, packet object, pseudonymous session and elapsed/world tick.
The draft has no code to produce that ingress witness today. A Java
constructed packet, method call, console command, admitted player alone,
or matching text cannot establish it. A future narrowly instrumented
observer must implement that proof without cancelling or changing vanilla
and must validate it with an authorized real client. This patch adds no hook,
registration, mixin, packet handler, command invocation or journal writer.

Archive vocabulary is exactly trigger owca_input set 1/10/20/30. Class
court vocabulary is exactly trigger owpa_pick set 10/1/2/3/4/5/6. Reserved
Guardian value 6 is named as a denial-attempt witness, never an adoption.
Only the fixed literal is returned with the private session pseudonyms.
No arbitrary command/chat text, account identifiers, address or signatures
are stored or output. Malformed, namespaced, signed, foreign, out-of-scope,
replayed, deferred or unproved inputs are not credited. Each accepted
sample is an attempt, not evidence that the command executed or succeeded.
Causality requires independently observed result, before/after state, actual
packet sequence, journal challenge scope and runtime authority. None is minted
by this candidate. No Minecraft server or real login was used.

The same check_abi.py verifies pinned plain/signed bytecode, the exact executor
handoff, trigger syntax and read-only candidate bytecode, then runs the eleven
fixed commands and synthetic negative binding and scope controls.
