package origins.wildlife;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import java.util.Objects;
import java.util.Optional;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.minecraft.class_1282;
import net.minecraft.class_1309;
import net.minecraft.class_3222;

/** Minecraft 1.21.1 intermediary, Fabric API 0.116.19, Cobblemon 1.8.4.
 * Deliberately unregistered; emits no effects, commands, reward or gameplay changes. */
public final class NativeVictimAfterDamage implements ServerLivingEntityEvents.AfterDamage {
    public interface Authority {
        /** Current tick on the server thread, or negative if this context cannot be trusted. */
        long currentServerTick();
        /** Fail closed unless exact victim object is in reviewed territory, actual Swinub
         * identity is accepted, player is opted in and eligible, and actor/victim match one
         * current, nonrevoked lifecycle lease. Never infer from tags, proximity or a score alone. */
        Optional<VictimObservation.Ticket> currentTicket(class_3222 actor, PokemonEntity exactVictim, long tick);
        /** Atomically recheck lifecycle and ownership/room policy before recording.
         * Must bound storage and treat repeated events as refreshes, never as rewards. */
        void recordIfStillCurrent(class_3222 actor, PokemonEntity victim, VictimObservation.Accepted event);
    }
    private final Authority authority;
    public NativeVictimAfterDamage(Authority authority) { this.authority=Objects.requireNonNull(authority); }
    @Override public void afterDamage(class_1309 victim,class_1282 damage,float base,float taken,boolean blocked) {
        if (!(victim instanceof PokemonEntity p) || damage==null || blocked || !Float.isFinite(taken)
                || taken<=0 || !(damage.method_5529() instanceof class_3222 actor)
                || damage.method_5526()!=actor || !p.method_5805() || !actor.method_5805()
                || actor.method_7325() || actor.method_7337() || actor.method_37908()!=p.method_37908()
                || p.getBattleId()!=null || p.isBattleClone() || !p.isUncatchable()
                || !p.method_5752().contains("owzw.local") || !p.method_5752().contains("owzw.valid")) return;
        var pokemon=p.getPokemon();
        if (!"cobblemon:swinub".equals(pokemon.getSpecies().getResourceIdentifier().toString()) || pokemon.getLevel()!=3) return;
        if(pokemon.getOwnerUUID()!=null || !"NONE".equals(pokemon.getOriginalTrainerType().name())) return;
        long tick=authority.currentServerTick();
        if(tick<0) return;
        var hit=new VictimObservation.Snapshot(actor.method_5667(),p.method_5667(),pokemon.getUuid(),tick);
        authority.currentTicket(actor,p,tick).flatMap(t -> VictimObservation.verify(t,hit))
            .ifPresent(event -> authority.recordIfStillCurrent(actor,p,event));
    }
}
