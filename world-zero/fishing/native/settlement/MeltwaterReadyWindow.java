package origins.fishing;

import java.util.UUID;

/** Immutable no-IO native identity/effective-deadline window; one site request per hook window. */
final class MeltwaterReadyWindow {
    private PrivateMeltwaterLeaseService.Frame published;
    private long deadline=-1;
    private boolean requested;
    PrivateMeltwaterLeaseService.Frame sample(UUID deployment,Object world,Object owner,Object hook,
            UUID admission,UUID actor,UUID bobber,long tick,int nativeLeft) {
        if(nativeLeft<1||nativeLeft>40||tick<0||tick>Long.MAX_VALUE-640) { revoke(); return null; }
        var next=new PrivateMeltwaterLeaseService.Frame(deployment,world,owner,hook,admission,actor,bobber,tick,nativeLeft);
        if(!next.shape()) { revoke(); return null; }
        if(published==null||!published.sameNative(next)) {
            // Replacing the admitted hook in the same tick revokes instead of publishing new authority.
            boolean replacedThisTick=published!=null&&tick<=published.tick();
            revoke();
            if(replacedThisTick) return null;
            deadline=next.lastTick();
        } else if(tick<published.tick()||tick>deadline) {
            revoke();
            return null;
        } else if(tick==published.tick()) {
            if(next.lastTick()<deadline) { revoke(); return null; }
            return published;
        }
        // Input can run before bobber tick and see the previous countdown. Never buy extra time.
        deadline=Math.min(deadline,next.lastTick());
        published=new PrivateMeltwaterLeaseService.Frame(deployment,world,owner,hook,admission,actor,bobber,tick,
            (int)(deadline-tick+1));
        return published;
    }
    boolean requestOnce() {
        if(requested||published==null) return false;
        requested=true;
        return true;
    }
    void revoke() { published=null; deadline=-1; requested=false; }
}
