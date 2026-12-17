package origins.preflight;

import java.util.IdentityHashMap;

/** In-process QA state, not a receipt or a source of trusted samples. */
final class DamageSequence {
    private final IdentityHashMap<Object, Boolean> seen = new IdentityHashMap<>();
    private final Thread thread = Thread.currentThread();
    private long last = -1;
    private int lastTurn = -1;

    boolean observe(Object nativeIdentity, long sequence, int turn, int before, int after, int max) {
        if (Thread.currentThread() != thread || nativeIdentity == null || sequence < 0
                || sequence <= last || turn < 1 || turn < lastTurn || seen.containsKey(nativeIdentity)
                || seen.size() >= 1024) return false;
        seen.put(nativeIdentity, true);
        last = sequence;
        lastTurn = turn;
        // This narrow slice excludes faint: that uses a separate native setter path.
        return max > 0 && before <= max && before > after && after > 0;
    }
}
