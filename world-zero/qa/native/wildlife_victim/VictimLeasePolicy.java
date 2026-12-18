package origins.wildlife;
import java.util.Objects;
import java.util.Optional;
import java.util.UUID;

public final class VictimLeasePolicy {
    private VictimLeasePolicy() {}
    /** Read-only shape of private_rogue_encounter_lease.Lease. No issuer in this package. */
    public record Lease(UUID encounter,UUID player,UUID entity,UUID specimen,UUID session,UUID serverEpoch,
                        String world,String realm,long started,long expires) {}
    /** Server-derived identifiers for the current actual player session and exact callback victim. */
    public record Scope(UUID player,UUID entity,UUID specimen,UUID session,UUID serverEpoch,
                        String world,String realm,long now) {}
    public static Optional<VictimObservation.Ticket> authorize(Lease a,Scope b) {
        if(a==null || b==null || a.encounter()==null || b.player()==null || b.entity()==null
            || b.specimen()==null || b.session()==null || b.serverEpoch()==null
            || !"minecraft:overworld".equals(b.world()) || !"articuno".equals(b.realm())
            || !Objects.equals(a.world(),b.world()) || !Objects.equals(a.realm(),b.realm())
            || !Objects.equals(a.player(),b.player()) || !Objects.equals(a.entity(),b.entity())
            || !Objects.equals(a.specimen(),b.specimen()) || !Objects.equals(a.session(),b.session())
            || !Objects.equals(a.serverEpoch(),b.serverEpoch()) || a.started()<0
            || b.now()<a.started() || b.now()>=a.expires()) return Optional.empty();
        long bounded=b.now()+Math.min(a.expires()-b.now(),100);
        return Optional.of(new VictimObservation.Ticket(a.encounter(),b.player(),b.entity(),b.specimen(),b.session(),b.serverEpoch(),bounded));
    }
    public static boolean matches(VictimObservation.Ticket current,VictimObservation.Accepted event,long now) {
        return current!=null && event!=null && event.observedTick()==now
            && current.lifecycle().equals(event.lifecycle()) && current.actor().equals(event.actor())
            && current.entity().equals(event.entity()) && current.pokemon().equals(event.pokemon())
            && current.session().equals(event.session()) && current.serverEpoch().equals(event.serverEpoch())
            && current.until()==event.until();
    }
}
