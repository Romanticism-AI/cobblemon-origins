package origins.fishing;

/** Scoped vanilla facts only; no custom catch, unlock, or reward entitlement. */
public enum FrostpineBiteState {
    UNKNOWN, WAITING, READY_TO_REEL;

    static FrostpineBiteState ofNativeValues(int countdown, boolean trackedBiteMirror) {
        if (countdown < 0 || countdown > 40 || (countdown > 0) != trackedBiteMirror) return UNKNOWN;
        return countdown > 0 ? READY_TO_REEL : WAITING;
    }
}
