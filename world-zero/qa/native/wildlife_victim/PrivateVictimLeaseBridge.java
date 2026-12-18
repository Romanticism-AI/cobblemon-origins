package origins.wildlife;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import java.util.Objects;
import java.util.Optional;
import net.minecraft.class_3222;

/** Read-only adapter for an existing trusted private host; no registration or issuer. */
public final class PrivateVictimLeaseBridge implements NativeVictimAfterDamage.Authority {
    public record Current(VictimLeasePolicy.Lease lease, VictimLeasePolicy.Scope live) {}
    public interface Host {
        /** Return negative off the authorized private server thread or during reload. */
        long currentPrivateServerTick();
        /** Resolve ONLY on the server thread from these exact native objects, real play
         * session/epoch, current realm/room and current managed reservation. Deny before
         * return for disconnect, replacement, realm/position mismatch or untrusted lease. */
        Optional<Current> current(class_3222 actualActor, PokemonEntity actualVictim);
        /** Atomically compare current lifecycle/epoch/session/identity and record only the bounded
         * observation. A reload or revoke winning this comparison must leave storage unchanged.
         * Implementations may serialize the compare and write on the private server thread. */
        void observeIfUnchanged(VictimObservation.Accepted accepted);
    }
    private final Host host;
    public PrivateVictimLeaseBridge(Host host) {this.host=Objects.requireNonNull(host);}
    @Override public long currentServerTick(){return host.currentPrivateServerTick();}
    @Override public Optional<VictimObservation.Ticket> currentTicket(class_3222 actor,PokemonEntity victim,long tick) {
        if(tick<0 || currentServerTick()!=tick) return Optional.empty();
        return host.current(actor,victim).filter(c -> c.live()!=null && c.live().now()==tick
            && actor.method_5667().equals(c.live().player()) && victim.method_5667().equals(c.live().entity())
            && victim.getPokemon().getUuid().equals(c.live().specimen()))
            .flatMap(c->VictimLeasePolicy.authorize(c.lease(),c.live()));
    }
    @Override public void recordIfStillCurrent(class_3222 actor,PokemonEntity victim,VictimObservation.Accepted event) {
        if(event==null) return;
        long now=currentServerTick();
        if(now!=event.observedTick()) return;
        currentTicket(actor,victim,now).filter(t->VictimLeasePolicy.matches(t,event,now))
            .ifPresent(t->host.observeIfUnchanged(event));
    }
}
