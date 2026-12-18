package origins.fishing;

import java.util.Objects;
import java.util.UUID;

/** Optional same-frame authorization relay, not a spawner, delivery queue or award provider. */
final class F005ManagedHandoff {
    static final String SITE="lower_meltwater_pocket";
    static final String SPECIES="cobblemon:psyduck";
    static final int COOLDOWN=600;
    enum Status { OFF, NOT_SETTLED, WRONG_NATIVE_FRAME, COOLDOWN_OR_PENDING, RESERVATION_REFUSED,
                  HANDOFF_UNCERTAIN_BURNED, AUTHORIZATION_OFFERED_NOT_SPAWNED, PROVIDER_OUTCOME_SEPARATE }
    record Reservation(UUID deployment, UUID bobber, UUID actor, String site,long tick) {
        Reservation { Objects.requireNonNull(deployment); Objects.requireNonNull(bobber); Objects.requireNonNull(actor); }
        boolean same(ReelSettlement.Key key) {
            return SITE.equals(site) && bobber.equals(key.bobber()) && actor.equals(key.actor()) && tick==key.tick();
        }
    }
    interface Gateway {
        /** Read-only trusted same-frame check including exact wet geometry and local occupancy. */
        boolean canOffer(ReelSettlement.Key key);
        /** NONBLOCKING take-once of a previously durable, exclusive site lease. No tick fsync, mint, fallback,
         * force-load, retry or soft claim. Host must fence this world/site across reloads/restarts. */
        Reservation takePreviouslyCommitted(ReelSettlement.Key key);
        /** Synchronous offer only; receiver must not retain this frame or treat it as a spawn/reward receipt.
         * A future separately authorized native provider independently proves actual entity result. */
        void offer(ReelSettlement.Key key, Reservation reservation);
        default void offerExact(Offer offer) { offer(offer.key(),offer.lease()); }
    }
    /** Only the exact post-discard relay can mint this synchronous, one-use witness. */
    static final class Offer {
        private final ReelSettlement.Key key;
        private final Reservation lease;
        private ReelSettlement.Port port;
        private boolean used;
        private Offer(ReelSettlement.Key key,Reservation lease,ReelSettlement.Port port) {
            this.key=key; this.lease=lease; this.port=port;
        }
        ReelSettlement.Key key() { return key; }
        Reservation lease() { return lease; }
        synchronized boolean consume() {
            if(used||port==null) return false;
            used=true;
            return current();
        }
        synchronized boolean current() {
            var read=used&&port!=null?port.read():null;
            return read!=null && read.discarded(key) && port.authorized(key);
        }
        synchronized void expire() { port=null; }
    }
    private final boolean enabled;
    private Object server,world;
    private UUID deployment;
    private long blockedUntil=-1;
    private boolean pending;
    F005ManagedHandoff(boolean enabled) { this.enabled=enabled; }

    synchronized Status complete(ReelSettlement seam, ReelSettlement.Token token, ReelSettlement.Port port,Gateway host) {
        if(!enabled) return Status.OFF;
        if(seam==null || port==null || host==null || token==null) return Status.NOT_SETTLED;
        boolean taking=false;
        try {
            var key=seam.consumeExact(token,port);
            if(key==null) return Status.NOT_SETTLED;
            if(pending) return Status.COOLDOWN_OR_PENDING;
            var now=port.read();
            if(now==null || !key.same(now.key())) return Status.WRONG_NATIVE_FRAME;
            if(!now.discarded(key) || !port.authorized(key) || key.tick()<0 || key.tick()>Long.MAX_VALUE-COOLDOWN
                || (server!=null && (key.server()!=server || key.world()!=world)) || !host.canOffer(key))
                return Status.WRONG_NATIVE_FRAME;
            if(key.tick()<blockedUntil) return Status.COOLDOWN_OR_PENDING;
            // Set a local fence before invoking the host. Even a thrown or unavailable durable take
            // cannot be retried within the window; durable site exclusion still belongs to the host.
            server=key.server(); world=key.world(); blockedUntil=key.tick()+COOLDOWN; pending=true;
            try {
                taking=true;
                var reservation=host.takePreviouslyCommitted(key);
                if(reservation==null || !reservation.same(key)
                    || (deployment!=null && !deployment.equals(reservation.deployment()))) return Status.RESERVATION_REFUSED;
                deployment=reservation.deployment();
                var after=port.read();
                if(after==null || !after.discarded(key) || !port.authorized(key) || !host.canOffer(key))
                    return Status.HANDOFF_UNCERTAIN_BURNED;
                var offer=new Offer(key,reservation,port);
                try { host.offerExact(offer); }
                finally { offer.expire(); }
                return offer.used?Status.PROVIDER_OUTCOME_SEPARATE:Status.AUTHORIZATION_OFFERED_NOT_SPAWNED;
            } finally { pending=false; }
        } catch(RuntimeException | LinkageError refused) {
            return taking?Status.HANDOFF_UNCERTAIN_BURNED:Status.RESERVATION_REFUSED;
        }
    }
}
