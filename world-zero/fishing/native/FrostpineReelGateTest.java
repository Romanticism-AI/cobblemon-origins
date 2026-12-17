package origins.fishing;

import java.util.ArrayList;
import java.util.UUID;

/** Pure contract tests; cannot launch Minecraft or fabricate native authorization. */
public final class FrostpineReelGateTest {
    private static final FrostpineReelGate.Cell WET = new FrostpineReelGate.Cell(-1288,104,-442);

    private static FrostpineReelGate.Reel reel(int negative, FrostpineReelGate.Cell cell, Object bob, UUID uuid) {
        return new FrostpineReelGate.Reel(negative!=1,negative!=2,negative!=3,negative!=4,negative!=5,
            negative!=6,negative!=7,negative!=8,negative!=9,cell,bob,uuid);
    }

    private static void require(FrostpineReelGate.Decision actual, FrostpineReelGate.Decision wanted) {
        if (actual!=wanted) throw new AssertionError(actual+" != "+wanted);
    }

    private static void bite(FrostpineBiteState actual,FrostpineBiteState wanted) {
        if (actual!=wanted) throw new AssertionError(actual+" != "+wanted);
    }

    private static void nativeBiteCases() {
        bite(FrostpineBiteState.ofNativeValues(0,false),FrostpineBiteState.WAITING);
        for (int tick=1;tick<=40;tick++)
            bite(FrostpineBiteState.ofNativeValues(tick,true),FrostpineBiteState.READY_TO_REEL);
        bite(FrostpineBiteState.ofNativeValues(0,true),FrostpineBiteState.UNKNOWN);
        bite(FrostpineBiteState.ofNativeValues(20,false),FrostpineBiteState.UNKNOWN);
        bite(FrostpineBiteState.ofNativeValues(41,true),FrostpineBiteState.UNKNOWN);
        bite(FrostpineBiteState.ofNativeValues(-1,false),FrostpineBiteState.UNKNOWN);
        var gate = new FrostpineReelGate();
        var id = UUID.randomUUID();
        var floatIdentity = new Object();
        var invalidOwner = gate.evaluate(reel(6,WET,floatIdentity,id),FrostpineBiteState.READY_TO_REEL);
        require(invalidOwner.action(),FrostpineReelGate.Decision.PASS);
        bite(invalidOwner.nativeBite(),FrostpineBiteState.UNKNOWN);
        var manual = gate.evaluate(reel(0,WET,floatIdentity,id),FrostpineBiteState.WAITING);
        require(manual.action(),FrostpineReelGate.Decision.CANCEL_AND_DISCARD);
        bite(manual.nativeBite(),FrostpineBiteState.WAITING); // A successful suppression is NOT catch eligibility.
        var replay = gate.evaluate(reel(0,WET,floatIdentity,id),FrostpineBiteState.READY_TO_REEL);
        require(replay.action(),FrostpineReelGate.Decision.CANCEL);
        bite(replay.nativeBite(),FrostpineBiteState.UNKNOWN);
        var genuineBite = gate.evaluate(reel(0,WET,new Object(),UUID.randomUUID()),FrostpineBiteState.READY_TO_REEL);
        require(genuineBite.action(),FrostpineReelGate.Decision.CANCEL_AND_DISCARD);
        bite(genuineBite.nativeBite(),FrostpineBiteState.READY_TO_REEL);
        var inaccessible = gate.evaluate(reel(0,WET,new Object(),UUID.randomUUID()),null);
        require(inaccessible.action(),FrostpineReelGate.Decision.CANCEL_AND_DISCARD);
        bite(inaccessible.nativeBite(),FrostpineBiteState.UNKNOWN);
    }

    public static void main(String[] args) {
        nativeBiteCases();
        var gate = new FrostpineReelGate();
        var id = UUID.randomUUID();
        var bob = new Object();
        for (int i=1;i<=9;i++) require(gate.decide(reel(i,WET,bob,id)),FrostpineReelGate.Decision.PASS);
        require(gate.decide(reel(0,null,bob,id)),FrostpineReelGate.Decision.PASS);
        require(gate.decide(reel(0,WET,null,id)),FrostpineReelGate.Decision.PASS);
        require(gate.decide(reel(0,WET,bob,null)),FrostpineReelGate.Decision.PASS);
        require(gate.decide(reel(0,WET,bob,new UUID(0,0))),FrostpineReelGate.Decision.PASS);
        require(gate.decide(reel(0,new FrostpineReelGate.Cell(-1286,104,-442),bob,id)),FrostpineReelGate.Decision.PASS);
        require(gate.decide(reel(0,new FrostpineReelGate.Cell(-1288,105,-442),bob,id)),FrostpineReelGate.Decision.PASS);
        require(gate.decide(reel(0,WET,bob,id)),FrostpineReelGate.Decision.CANCEL_AND_DISCARD);
        require(gate.decide(reel(0,WET,bob,id)),FrostpineReelGate.Decision.CANCEL);
        require(gate.decide(reel(0,WET,new Object(),id)),FrostpineReelGate.Decision.CANCEL);
        require(gate.decide(reel(0,WET,bob,UUID.randomUUID())),FrostpineReelGate.Decision.CANCEL);
        require(gate.decide(reel(6,WET,bob,id)),FrostpineReelGate.Decision.PASS); // Wrong owner never consumed.
        require(gate.decide(reel(0,new FrostpineReelGate.Cell(-1289,104,-442),bob,id)),FrostpineReelGate.Decision.PASS);
        var retained = new ArrayList<Object>();
        var pool = new FrostpineReelGate();
        for (int i=0;i<128;i++) {
            var own = new Object();
            retained.add(own);
            require(pool.decide(reel(0,FrostpineReelGate.POOL.get(i%5),own,UUID.randomUUID())),
                FrostpineReelGate.Decision.CANCEL_AND_DISCARD);
        }
        require(pool.decide(reel(0,WET,new Object(),UUID.randomUUID())),FrostpineReelGate.Decision.CANCEL);
        require(pool.decide(reel(3,WET,new Object(),UUID.randomUUID())),FrostpineReelGate.Decision.PASS);
        if (retained.size()!=128) throw new AssertionError("unit keep-alive");
        System.out.println("Reel decisions passed: exact cells, native prerequisites, duplicates, other anglers, saturation and independent bite witnesses (no server)");
    }
}
