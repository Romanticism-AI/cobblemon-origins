package origins.qa.lifecycle;
import java.io.IOException;
import java.nio.file.Path;
import java.util.Set;
import java.util.UUID;
final class FabricExpandedCombatLifecycleClosedTest {
    public static void main(String[] args)throws Exception{
        if(args.length>0){
            var expanded=Path.of(args[0]);
            if(!FabricPrivateLifecycle.expandedArchive(expanded)||FabricPrivateLifecycle.hostedArchive(expanded))
                throw new AssertionError("expanded archive alias or wrong bytes");
        }
        var closed=FabricPrivateLifecycle.expandedCombatCandidateOnly(false,null,null,null,null,null,null,null,null,null);
        if(closed.evidence().isCurrentFactory()||!closed.evidence().geometry().isEmpty())throw new AssertionError("OFF expanded proof");
        closed.lifecycle().join().onPlayReady(null,null,null);
        closed.lifecycle().disconnect().onPlayDisconnect(null,null);
        boolean refused=false;
        try{FabricPrivateLifecycle.expandedCombatCandidateOnly(true,null,null,null,Set.of(UUID.randomUUID()),
            UUID.randomUUID(),UUID.randomUUID(),new byte[32],event->{},null);}
        catch(IOException expected){refused=true;}
        if(!refused)throw new AssertionError("expanded absent host admitted");
        System.out.println("Expanded typed combat lifecycle OFF: separate geometry identity and absent-host refusal; no registration.");
    }
}
