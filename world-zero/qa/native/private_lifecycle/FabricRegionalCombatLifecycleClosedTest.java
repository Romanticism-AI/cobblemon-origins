package origins.qa.lifecycle;
import java.io.IOException;
import java.nio.file.Path;
import java.util.Set;
import java.util.UUID;
final class FabricRegionalCombatLifecycleClosedTest {
    public static void main(String[] args)throws Exception{
        if(args.length>0){
            var a=Path.of(args[0]);
            if(!FabricPrivateLifecycle.regionalArchive(a)||FabricPrivateLifecycle.successorArchive(a)||FabricPrivateLifecycle.expandedArchive(a)
                ||FabricPrivateLifecycle.hostedArchive(a))throw new AssertionError("regional archive alias");
        }
        var closed=FabricPrivateLifecycle.regionalCombatCandidateOnly(false,null,null,null,null,null,null,null,null,null);
        if(closed.evidence().isCurrentFactory()||!closed.evidence().geometry().isEmpty())throw new AssertionError("OFF regional proof");
        if(FabricPrivateLifecycle.regionalGuardianSelectionOnly(false,null,null,null).refresh(null,null,0)!=GuardianSelectionLease.Outcome.OFF)
            throw new AssertionError("OFF regional Guardian");
        try{
            FabricPrivateLifecycle.regionalGuardianSelectionOnly(true,null,closed.evidence(),null);
            throw new AssertionError("foreign Guardian lifecycle accepted");
        }catch(IOException expected){}
        try{
            FabricPrivateLifecycle.regionalCombatCandidateOnly(true,null,null,null,Set.of(UUID.randomUUID()),
                UUID.randomUUID(),UUID.randomUUID(),new byte[32],event->{},null);
            throw new AssertionError("stage source alone admitted");
        }catch(IOException expected){}
        System.out.println("PASS exact regional staged archive distinct; OFF or missing real activated host and Guardian admission refused");
    }
}
