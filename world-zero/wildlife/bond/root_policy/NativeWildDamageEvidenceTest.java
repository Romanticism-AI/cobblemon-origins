package origins.partybond.root;

final class NativeWildDamageEvidenceTest{
    private static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args){
        var domain=NativeWildDamageEvidence.Domain.FIELD_ENTITY_ONLY;
        ok(!domain.captureWeakeningProven()&&!domain.battleHpProven()&&!domain.persistentPokemonHpProven()&&"Field HP".equals(domain.displayLabel()));
        // Pinned unowned wild native hit leaves nonlethal PokeData HP unchanged.
        for(int data=1;data<=100;data++){
            ok(NativeWildDamageEvidence.dataBoundary(20,10,data,data,100));
            ok(NativeWildDamageEvidence.dataBoundary(20,20,data,data,100));
            ok(NativeWildDamageEvidence.dataBoundary(20,0,data,0,100));
            ok(!NativeWildDamageEvidence.dataBoundary(20,10,data,data-1,100));
            ok(!NativeWildDamageEvidence.dataBoundary(20,0,data,data,100));
        }
        ok(!NativeWildDamageEvidence.dataBoundary(20,21,100,100,100));
        ok(!NativeWildDamageEvidence.dataBoundary(Float.NaN,0,1,0,100));
        ok(NativeWildDamageEvidence.observe(null,null,0,true)==null);
        ok(NativeWildDamageEvidence.settle(null,null)==null);
        System.out.println("PASS pinned unowned wild field HP/PokeData separation: nonlethal unchanged, terminal zero, anomalies and absent proof refused");
    }
}
