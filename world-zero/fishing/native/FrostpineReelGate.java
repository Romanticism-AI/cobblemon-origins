package origins.fishing;

import java.lang.ref.WeakReference;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/** Private reel decisions; never an item, creature or experience award. */
final class FrostpineReelGate {
    record Cell(int x, int y, int z) {}
    static final List<Cell> POOL = List.of(new Cell(-1288,104,-442), new Cell(-1287,104,-442),
        new Cell(-1288,104,-441), new Cell(-1287,104,-441), new Cell(-1286,104,-441));
    enum Decision { PASS, CANCEL, CANCEL_AND_DISCARD }
    record Reel(boolean armed, boolean exactPlayer, boolean exactWorld, boolean actualRod,
                boolean liveCurrentFloat, boolean ownedByCaller, boolean unhooked,
                boolean wet, boolean exactSourceWaterPool, Cell at, Object bobber, UUID bobberId) {}
    record Observation(Decision action, FrostpineBiteState nativeBite) {}
    private record Seen(WeakReference<Object> bobber, UUID id) {}
    private final List<Seen> seen = new ArrayList<>();

    /** Scope once per float; ordinary reels still suppress stock retrieval only in the private trial.
     * The bite classification is not permission to catch. Pass/replay decisions have no witness. */
    Observation evaluate(Reel r, FrostpineBiteState bite) {
        var action = decide(r);
        var witness = action==Decision.CANCEL_AND_DISCARD && bite!=null ? bite : FrostpineBiteState.UNKNOWN;
        return new Observation(action,witness);
    }

    /** Caller must be on the single server thread and attest the native object identities. */
    Decision decide(Reel r) {
        if (r==null || !r.armed || !r.exactPlayer || !r.exactWorld || !r.actualRod
                || !r.liveCurrentFloat || !r.ownedByCaller || !r.unhooked
                || !r.wet || !r.exactSourceWaterPool || r.at==null || !POOL.contains(r.at)
                || r.bobber==null || r.bobberId==null
                || (r.bobberId.getMostSignificantBits()==0 && r.bobberId.getLeastSignificantBits()==0))
            return Decision.PASS;
        seen.removeIf(row -> row.bobber().get()==null);
        for (Seen row : seen)
            if (row.bobber().get()==r.bobber || row.id().equals(r.bobberId)) return Decision.CANCEL;
        if (seen.size()>=128) return Decision.CANCEL; // Scoped only, never fall through to loot when saturated.
        seen.add(new Seen(new WeakReference<>(r.bobber),r.bobberId));
        return Decision.CANCEL_AND_DISCARD;
    }
}
