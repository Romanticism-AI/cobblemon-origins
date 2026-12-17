# Private Arrival/Class operation composition (offline)

The domain is deliberately separate from Fabric callback registration and the
lifecycle-prefix writer. It cannot emit journal records, activate progression,
invoke commands, or establish authentication. Synthetic cases are test data,
not gameplay results. The qualified output is a one-operation correlation,
not a whole stage or any kind of signed evidence.

A future trusted runtime must:

1. Issue a private operation challenge for the exact admitted actor/session,
   native server/world/player/handler, chosen home and selected literal. Take
   the before sample in the original active packet executor frame. The
   typed allowlisted input retains opaque packet/executor lineage, and is
   consumed once globally across domain instances.
2. Transfer that lineage through the independently observed vanilla trigger
   dispatch to the **actual matching datapack operation**. Observe exact
   success/negative dispatch at source: realm choose/move, real class
   adoption, already-bound adoption rejection, or Guardian reserved branch.
   A position, before/after score delta, chat string, or command text is not
   this witness. The current runtime/source observer needed for this handoff
   does not exist yet. In particular, the packet helper is earlier than
   datapack tick consumption; caller timing guesses are not proof.
3. Take the after observation at a later native tick for the same live
   pseudonymous session, native actor and lineage. Native frame/actor
   equality is by object identity, not a player name or a realm score.
   A bounded per-actor stream must account for relevant activity without
   gaps (including unlisted player commands, changes from administration,
   disconnect and native mutation); matching before, intent, causal source
   and after sequence numbers must be consecutive. Unclassified or competing
   events must interrupt, not be hidden. A late result, reconnect, changed
   context, other packet, wrong source or already-used challenge cannot be
   recovered or promoted to success.

First adoption requires the verified unbound class/home/slot state. A fresh
native profile may have no score rows at pre-command time: never read absent
rows as observed zero. That case requires a separate observation of actual
three explicit zero values **inside the accepted adoption operation** after
its native initialization and before assignment. This is a same-lineage
prerequisite, not created by this contract. Reserved/reselected outcomes
require the **entire sampled profile and feet** to be unchanged and the
specific denial operation; unchanged telemetry alone is insufficient. Actual
legacy Guardian is not a valid newly adopted class.

The full player journal would still need authenticated real ingress, real
causal-source instrumentation, the menu intent, verified previous arrival for
the class case, correlation of first adoption with distinct second denial,
and an independently authorized complete signed stage. No full-journal
claim is possible from this module.

Standalone test: compile ArrivalClassSnapshot.java, PlainTriggerIntent.java,
ArrivalClassWitness.java and ArrivalClassWitnessTest.java with Java 21 and
run the latter main class. It does not touch Minecraft, players or the
journal, and includes positive shapes as well as no-source, wrong
operation/lineage, duplicate/reuse, rejoin, late, refusal and gap controls.
