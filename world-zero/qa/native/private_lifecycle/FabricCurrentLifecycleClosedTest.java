package origins.qa.lifecycle;

import java.nio.file.Path;
import java.util.Set;
import java.util.UUID;
final class FabricCurrentLifecycleClosedTest {
    public static void main(String[] args) throws Exception {
        if(args.length!=1)throw new AssertionError("exact current rehearsal required");
        Path current=Path.of(args[0]);
        if(FabricPrivateLifecycle.hostedArchive(current))throw new AssertionError("current archive aliases historical");
        var disabled=FabricPrivateLifecycle.currentCandidateOnly(false,null,null,null,null,null,null,null,null);
        disabled.join().onPlayReady(null,null,null);
        disabled.disconnect().onPlayDisconnect(null,null);
        if(disabled.profileAdmission().current(null,null,null,null,0)!=null)throw new AssertionError("OFF admitted");
        boolean refused=false;
        try{FabricPrivateLifecycle.currentCandidateOnly(true,null,current,null,Set.of(UUID.randomUUID()),
            UUID.randomUUID(),UUID.randomUUID(),new byte[32],event->{});}
        catch(java.io.IOException expected){refused=true;}
        if(!refused)throw new AssertionError("missing native host accepted");
        System.out.println("Current lifecycle typed factory OFF, historical separation and absent host refused; no server.");
    }
}
