package origins.fishing;

/** Read-only preparation outcome. There is intentionally no value that permits spawning. */
final class PsyduckPlacementGate {
    enum Status {
        AUTHORITY_MISSING, NO_NATIVE_BITE, SPECIES_OR_FORM_UNVERIFIED, FOOTPRINT_UNVERIFIED,
        OCCUPIED, POKEMON_PRESENT, PREPARED_NOT_SETTLED
    }
    record Facts(boolean authorizedExactReel, FrostpineBiteState bite, boolean exactStandardF005,
                 double nativeWidth, double nativeHeight, boolean exactBowlAndPlacement,
                 boolean footprintOccupied, boolean localPokemonPresent) {}

    static Status assess(Facts f) {
        if (f==null || !f.authorizedExactReel) return Status.AUTHORITY_MISSING;
        if (f.bite!=FrostpineBiteState.READY_TO_REEL) return Status.NO_NATIVE_BITE;
        if (!f.exactStandardF005 || !Double.isFinite(f.nativeWidth) || !Double.isFinite(f.nativeHeight)
                || f.nativeWidth<=0 || f.nativeWidth>.90 || f.nativeHeight<=0 || f.nativeHeight>1.40)
            return Status.SPECIES_OR_FORM_UNVERIFIED;
        if (!f.exactBowlAndPlacement) return Status.FOOTPRINT_UNVERIFIED;
        if (f.footprintOccupied) return Status.OCCUPIED;
        if (f.localPokemonPresent) return Status.POKEMON_PRESENT;
        return Status.PREPARED_NOT_SETTLED;
    }
}
