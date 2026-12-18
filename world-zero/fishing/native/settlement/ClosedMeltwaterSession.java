package origins.fishing;

import java.util.Objects;
import java.util.UUID;

/** Exact connection/player/handler identity. No score, packet, config or UUID alone admits. */
final class ClosedMeltwaterSession {
    private final UUID deployment;
    private long serial,joinTick;
    private Object player,handler,channel;
    private UUID incarnation;
    private boolean retired;
    ClosedMeltwaterSession(UUID deployment) { this.deployment=Objects.requireNonNull(deployment); }
    void observeJoin(Object p,Object h,Object c,boolean genuineSecure,long tick) {
        if(retired||!genuineSecure||p==null||h==null||c==null||tick<0) return;
        // Fabric JOIN precedes Vanilla's player map insertion. Stage only; no admission yet.
        if(player!=null||serial==Long.MAX_VALUE) return;
        player=p; handler=h; channel=c; joinTick=tick;
    }
    void advance(Object p,Object h,Object c,boolean genuineManaged,long tick) {
        if(retired||player==null||incarnation!=null) return;
        if(tick<joinTick||tick-joinTick>2) { clear(); return; }
        if(!genuineManaged||p!=player||h!=handler||c!=channel) return;
        incarnation=new UUID(deployment.getMostSignificantBits(),deployment.getLeastSignificantBits()^++serial);
        if(incarnation.equals(new UUID(0,0))) retire();
    }
    UUID current(Object p,Object h,Object c,boolean genuineSecure) {
        return !retired&&genuineSecure&&player==p&&handler==h&&channel==c?incarnation:null;
    }
    boolean leave(Object h,Object c) {
        if(handler==null||handler!=h||channel!=c) return false;
        clear(); return true;
    }
    private void clear() { player=null; handler=null; channel=null; incarnation=null; }
    void retire() { retired=true; clear(); }
}
