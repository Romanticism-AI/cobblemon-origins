package origins.qa.lifecycle;
import java.io.IOException;
import java.nio.file.Path;
import java.util.Set;
import java.util.UUID;
final class FabricSuccessorCombatLifecycleClosedTest {
    public static void main(String[] args)throws Exception{
        if(args.length>0){
            var a=Path.of(args[0]);
            if(!FabricPrivateLifecycle.successorArchive(a)||FabricPrivateLifecycle.expandedArchive(a)||FabricPrivateLifecycle.hostedArchive(a))
                throw new AssertionError("current serial archive alias");
        }
        var closed=FabricPrivateLifecycle.successorCombatCandidateOnly(false,null,null,null,null,null,null,null,null,null);
        if(closed.evidence().isCurrentFactory()||!closed.evidence().geometry().isEmpty())throw new AssertionError("OFF successor proof");
        closed.lifecycle().join().onPlayReady(null,null,null);closed.lifecycle().disconnect().onPlayDisconnect(null,null);
        try{
            FabricPrivateLifecycle.successorCombatCandidateOnly(true,null,null,null,Set.of(UUID.randomUUID()),
                UUID.randomUUID(),UUID.randomUUID(),new byte[32],event->{},null);
            throw new AssertionError("absent host admitted");
        }catch(IOException expected){}
        System.out.println("PASS successor typed map archive identity, OFF and missing host refusal");
    }
}
