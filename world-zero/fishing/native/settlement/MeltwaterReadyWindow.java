package origins.fishing;

import java.util.UUID;
import java.util.function.Predicate;

/** Immutable no-IO native identity/effective-deadline window; one site request per hook window. */
final class MeltwaterReadyWindow {
    private PrivateMeltwaterLeaseService.Frame published;
    private long deadline=-1, observedTick=-1, observedWorldTick=-1;
    private boolean requested;
    private PrivateMeltwaterLeaseService.Frame attempted;
    PrivateMeltwaterLeaseService.Frame sample(UUID deployment,Object world,Object owner,Object hook,
            UUID admission,UUID actor,UUID bobber,long tick,int nativeLeft) {
        return sample(deployment,world,owner,hook,admission,actor,bobber,tick,nativeLeft,-1);
    }
    PrivateMeltwaterLeaseService.Frame sample(UUID deployment,Object world,Object owner,Object hook,
            UUID admission,UUID actor,UUID bobber,long tick,int nativeLeft,long worldTick) {
        if(worldTick<observedWorldTick || worldTick< -1 || worldTick>Long.MAX_VALUE-640) {
            revokeAt(tick); return null;
        }
        if(published!=null&&published.hasWorldTick()&&worldTick-published.worldTick()!=tick-published.tick()) {
            revokeAt(tick); return null;
        }
        if(nativeLeft<1||nativeLeft>40||tick<0||tick>Long.MAX_VALUE-640) { revokeAt(tick); return null; }
        Object epoch=published==null?new Object():published.readyWindow();
        var next=new PrivateMeltwaterLeaseService.Frame(deployment,world,owner,hook,admission,actor,bobber,epoch,tick,nativeLeft,worldTick);
        if(!next.shape()) { revokeAt(tick); return null; }
        // Keep the latest accepted tick across revocation. Repeated callbacks may not
        // immediately reopen a revoked or replaced opportunity in that tick.
        if(tick<observedTick || (published==null&&tick==observedTick)) { revoke(); return null; }
        long previousTick=observedTick;
        observedTick=tick;
        observedWorldTick=worldTick;
        if(published==null||!published.sameNative(next)) {
            if(published!=null) {
                revoke();
                if(tick==previousTick) return null;
                epoch=new Object();
            }
            deadline=next.lastTick();
        } else if(tick>deadline) {
            revoke();
            return null;
        } else if(tick==published.tick()) {
            if(next.lastTick()<deadline) { revoke(); return null; }
            return published;
        }
        // Input can run before bobber tick and see the previous countdown. Never buy extra time.
        deadline=Math.min(deadline,next.lastTick());
        published=new PrivateMeltwaterLeaseService.Frame(deployment,world,owner,hook,admission,actor,bobber,epoch,tick,
            (int)(deadline-tick+1),worldTick);
        return published;
    }
    /** One accepted handoff per READY window; a busy queue is not an accepted handoff. */
    boolean tryRequest(Predicate<PrivateMeltwaterLeaseService.Frame> enqueue) {
        var frame=published;
        if(requested||frame==null||frame==attempted) return false;
        attempted=frame; // Never retry a rejected handoff in the same native tick.
        if(!enqueue.test(frame)) return false;
        requested=true;
        return true;
    }
    void revokeAt(long tick) {
        // Before the first actual READY sample there is no authority to revoke.
        // Thereafter a native observation loss fences its own tick, not just
        // the older tick of the last positive sample.
        if(observedTick>=0 && tick>=observedTick && tick<=Long.MAX_VALUE-640) observedTick=tick;
        revoke();
    }
    void revoke() { published=null; attempted=null; deadline=-1; requested=false; }
}
