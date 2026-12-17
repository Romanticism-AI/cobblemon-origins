package origins.preflight;

import com.cobblemon.mod.common.api.battles.interpreter.BattleMessage;
import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import com.cobblemon.mod.common.api.battles.model.actor.ActorType;
import com.cobblemon.mod.common.battles.actor.PlayerBattleActor;
import com.cobblemon.mod.common.battles.interpreter.instructions.DamageInstruction;
import com.cobblemon.mod.common.battles.interpreter.instructions.MoveInstruction;
import com.cobblemon.mod.common.battles.pokemon.BattlePokemon;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.util.Locale;
import java.util.Set;
import java.util.UUID;

/** ABI-only contract for a future trusted observer immediately around the actual native setter.
 * No hooks, no registrations, no payload or external use, no gameplay. */
final class PostActionDamageCandidate {
    private static final Set<String> SIMPLE_MOVES = Set.of("tackle", "pound", "scratch");
    private final PokemonBattle battle;
    private final NativeMultiTopology.Expected expected;
    private final DamageSequence history = new DamageSequence();
    private Snapshot pending;

    PostActionDamageCandidate(PokemonBattle battle, NativeMultiTopology.Expected expected) {
        this.battle = battle;
        this.expected = expected;
    }

    private record Link(MoveInstruction move, BattlePokemon source, BattlePokemon target,
                        Pokemon affectedPokemon, UUID owner) {}
    private record Snapshot(DamageInstruction instruction, Link link, long sequence, int turn, int hp, int max) {}

    /** Future internal caller would pass the exact actual setter receiver; never a packet-derived target. */
    boolean beforeSetter(DamageInstruction damage, Pokemon setterReceiver, long sequence) {
        if (pending != null) {
            pending = null;
            return false;
        }
        try {
            var link = resolve(damage, setterReceiver);
            if (link == null) return false;
            pending = new Snapshot(damage, link, sequence, battle.getTurn(),
                    setterReceiver.getCurrentHealth(), link.target().getMaxHealth());
            return true;
        } catch (RuntimeException unavailableOrAmbiguous) {
            return false;
        }
    }

    /** Future caller must be in the same synchronous native setter invocation, immediately after it returns. */
    boolean afterSetter(DamageInstruction damage, Pokemon setterReceiver, long sequence) {
        var snap = pending;
        pending = null;
        if (snap == null || snap.instruction() != damage || snap.sequence() != sequence
                || snap.turn() != battle.getTurn()) return false;
        try {
            var now = resolve(damage, setterReceiver);
            return now != null && snap.link().equals(now) && snap.max() == now.target().getMaxHealth()
                    && history.observe(damage, sequence, snap.turn(), snap.hp(),
                        setterReceiver.getCurrentHealth(), snap.max());
        } catch (RuntimeException unavailableOrAmbiguous) {
            return false;
        }
    }

    private Link resolve(DamageInstruction damage, Pokemon receiver) {
        if (damage == null || receiver == null || battle.getEnded() || !battle.isPvW()
                || !"multi".equals(battle.getFormat().getBattleType().getName())
                || damage.getActor().getBattle() != battle) return null;
        var instructions = damage.getInstructionSet();
        if (!(instructions.getMostRecentCauser(damage) instanceof MoveInstruction move)
                || move.getInstructionSet() != instructions
                || !move.getSpreadTargets().isEmpty() || move.getMove() == null
                || !SIMPLE_MOVES.contains(move.getMove().getName().toLowerCase(Locale.ROOT))
                || !plainDamage(damage.getPrivateMessage()) || !plainDamage(damage.getPublicMessage())) return null;
        var caused = instructions.findInstructionsCausedBy(move).stream()
                .filter(DamageInstruction.class::isInstance).toList();
        if (caused.size() != 1 || caused.getFirst() != damage) return null;
        var from = move.getUserPokemon();
        var to = damage.getExpectedTarget();
        if (from == null || to == null || move.getTargetPokemon() != to || from == to
                || damage.getPublicMessage().battlePokemon(0,battle) != to
                || damage.getPrivateMessage().battlePokemon(0,battle) != to
                || to.getEffectedPokemon() != receiver || !expected.guardianPokemon().equals(to.getUuid())
                || !expected.guardianPokemon().equals(to.getOriginalPokemon().getUuid())
                || receiver.getOwnerUUID() != null || to.getOriginalPokemon().getOwnerUUID() != null
                || !(from.getActor() instanceof PlayerBattleActor player) || to.getActor().getType() != ActorType.WILD
                || player.getBattle() != battle || to.getActor().getBattle() != battle
                || player.getSide() != battle.getSide1() || to.getActor().getSide() != battle.getSide2()) return null;
        var guardEntity = to.getEntity();
        if (guardEntity == null || !expected.guardianEntity().equals(guardEntity.method_5667())
                || !battle.getBattleId().equals(guardEntity.getBattleId())
                || guardEntity.getPokemon() != to.getOriginalPokemon()
                || player.getSide().getActors().length != 2 || to.getActor().getSide().getActors().length != 2) return null;
        var owner = player.getUuid();
        var pokemon = expected.first().equals(owner) ? expected.firstPokemon()
                    : expected.second().equals(owner) ? expected.secondPokemon() : null;
        var entity = player.getEntity();
        if (pokemon == null || entity == null || !owner.equals(entity.method_5667())
                || !player.getPlayerUUIDs().equals(Set.of(owner))
                || !pokemon.equals(from.getUuid()) || !pokemon.equals(from.getOriginalPokemon().getUuid())
                || !owner.equals(from.getOriginalPokemon().getOwnerUUID())
                || player.getPokemonList().stream().filter(p -> p.getUuid().equals(pokemon)).count() != 1
                || player.getPokemonList().stream().noneMatch(p -> p == from)) return null;
        return new Link(move, from, to, receiver, owner);
    }

    /** Original native message is read only to reject any third field, not reconstructed or intercepted. */
    private static boolean plainDamage(BattleMessage msg) {
        return msg != null && "-damage".equals(msg.getId()) && msg.argumentAt(0) != null
                && msg.argumentAt(1) != null
                && msg.getRawMessage().matches("\\|-damage\\|[^|\\r\\n]+\\|[^|\\r\\n]+");
    }
}
