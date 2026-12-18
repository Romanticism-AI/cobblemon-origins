package origins.wildlife;
import java.util.UUID;
import java.util.Objects;
import java.util.Optional;

/** Reference scope checks only. No Minecraft identity is obtained through this value model. */
public final class VictimObservation {
    private VictimObservation() {}
    public record Ticket(UUID lifecycle, UUID actor, UUID entity, UUID pokemon, UUID session, UUID serverEpoch, long until) {}
    public record Snapshot(UUID actor, UUID entity, UUID pokemon, long tick) {}
    public record Accepted(UUID lifecycle, UUID actor, UUID entity, UUID pokemon, UUID session, UUID serverEpoch, long observedTick, long until) {}
    public static Optional<Accepted> verify(Ticket ticket, Snapshot hit) {
        if(ticket==null || hit==null || ticket.lifecycle()==null || ticket.session()==null || ticket.serverEpoch()==null || hit.actor()==null || hit.entity()==null
           || hit.pokemon()==null || hit.tick()<0 || ticket.until()<=hit.tick()
           || ticket.until()-hit.tick()>100 || !Objects.equals(ticket.actor(),hit.actor())
           || !Objects.equals(ticket.entity(),hit.entity()) || !Objects.equals(ticket.pokemon(),hit.pokemon()))
            return Optional.empty();
        return Optional.of(new Accepted(ticket.lifecycle(),hit.actor(),hit.entity(),hit.pokemon(),ticket.session(),ticket.serverEpoch(),hit.tick(),ticket.until()));
    }
}
