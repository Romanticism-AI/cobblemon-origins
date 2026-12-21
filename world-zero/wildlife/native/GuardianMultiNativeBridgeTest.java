package origins.nativeproof;

import java.time.Instant;

final class GuardianMultiNativeBridgeTest {
    public static void main(String[] args){
        var f=new GuardianMultiNativeBridge.DispatchFence();
        var a=new Object();var b=new Object();
        if(!f.consume(a,"a".repeat(32))||f.consume(a,"b".repeat(32))||f.consume(b,"a".repeat(32))
            ||!f.consume(b,"b".repeat(32))||f.consume(new Object(),"malformed"))
            throw new AssertionError("one exact plan/run native registry fence");
        var end=Instant.ofEpochSecond(100);
        if(!GuardianMultiEvidence.terminalFresh(end,end)
            ||!GuardianMultiEvidence.terminalFresh(end,end.plusMillis(1999))
            ||GuardianMultiEvidence.terminalFresh(end,end.plusSeconds(2))
            ||GuardianMultiEvidence.terminalFresh(end,end.minusMillis(1)))
            throw new AssertionError("exact immediate terminal window");
        var directory=new GuardianMultiNativeBridge.RunDirectory();
        Object ownerA=new Object(),ownerB=new Object(),ownerC=new Object(),sessionA=new Object(),sessionB=new Object(),sessionC=new Object();
        if(!directory.register(ownerA,sessionA,"a".repeat(32))||!directory.register(ownerB,sessionB,"b".repeat(32))
            ||!directory.register(ownerA,sessionA,"a".repeat(32))||directory.owner(sessionA)!=ownerA||directory.owner(sessionB)!=ownerB
            ||directory.register(ownerC,sessionC,"a".repeat(32))||directory.register(ownerC,sessionA,"c".repeat(32))
            ||directory.register(ownerA,sessionC,"c".repeat(32))||directory.owner(sessionC)!=null)
            throw new AssertionError("two concurrent exact original runs, no cross-owner/session reuse");
        directory.remove(sessionA);
        if(directory.owner(sessionA)!=null||directory.owner(sessionB)!=ownerB
            ||!directory.register(ownerC,sessionC,"c".repeat(32)))
            throw new AssertionError("independent cleanup cannot retire another group");
        System.out.println("PASS: one-shot native registry plan/run fence and immediate terminal-window refusal (pure)");
    }
}
