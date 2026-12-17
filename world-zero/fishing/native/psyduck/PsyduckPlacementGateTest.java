package origins.fishing;

public final class PsyduckPlacementGateTest {
    private static void expect(boolean auth,FrostpineBiteState bite,boolean exact,
                               double width,double height,boolean geometry,boolean occupied,
                               boolean pokemon,PsyduckPlacementGate.Status wanted) {
        var result=PsyduckPlacementGate.assess(new PsyduckPlacementGate.Facts(
            auth,bite,exact,width,height,geometry,occupied,pokemon));
        if (result!=wanted) throw new AssertionError(result+" != "+wanted);
    }

    public static void main(String[] args) {
        var ready=FrostpineBiteState.READY_TO_REEL;
        var prepared=PsyduckPlacementGate.Status.PREPARED_NOT_SETTLED;
        expect(true,ready,true,.8,1,true,false,false,prepared);
        expect(false,ready,true,.8,1,true,false,false,PsyduckPlacementGate.Status.AUTHORITY_MISSING);
        expect(true,FrostpineBiteState.WAITING,true,.8,1,true,false,false,PsyduckPlacementGate.Status.NO_NATIVE_BITE);
        expect(true,FrostpineBiteState.UNKNOWN,true,.8,1,true,false,false,PsyduckPlacementGate.Status.NO_NATIVE_BITE);
        expect(true,ready,false,.8,1,true,false,false,PsyduckPlacementGate.Status.SPECIES_OR_FORM_UNVERIFIED);
        expect(true,ready,true,Double.NaN,1,true,false,false,PsyduckPlacementGate.Status.SPECIES_OR_FORM_UNVERIFIED);
        expect(true,ready,true,1,1,true,false,false,PsyduckPlacementGate.Status.SPECIES_OR_FORM_UNVERIFIED);
        expect(true,ready,true,.8,1.41,true,false,false,PsyduckPlacementGate.Status.SPECIES_OR_FORM_UNVERIFIED);
        expect(true,ready,true,.8,1,false,false,false,PsyduckPlacementGate.Status.FOOTPRINT_UNVERIFIED);
        expect(true,ready,true,.8,1,true,true,false,PsyduckPlacementGate.Status.OCCUPIED);
        expect(true,ready,true,.8,1,true,false,true,PsyduckPlacementGate.Status.POKEMON_PRESENT);
        System.out.println("11 read-only Psyduck decisions (no settled action, allocation, spawn or reward)");
    }
}
