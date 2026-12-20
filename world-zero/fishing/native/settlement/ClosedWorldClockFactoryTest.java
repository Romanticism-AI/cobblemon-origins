package origins.fishing;

import java.io.IOException;
import java.util.UUID;

/** Closed factory refusal checks; neither Minecraft nor Fabric events are started. */
final class ClosedWorldClockFactoryTest {
    public static void main(String[] args) throws Exception {
        var key=new UUID(1,2);
        if(MeltwaterClosedHost.prepareWorldClockCandidate(false,null,null,key,key,null,null,null,false,null)!=null)
            throw new AssertionError("V2 must remain OFF without the explicit path");
        if(MeltwaterClosedHost.prepare(false,null,null,key,key,null,null,null,false,null)!=null)
            throw new AssertionError("V1 must not auto-start");
        try {
            MeltwaterClosedHost.prepareWorldClockCandidate(true,null,null,key,key,null,null,null,true,null);
            throw new AssertionError("offline trust alone must not prepare the V2 host");
        } catch(IOException expected) {
            if(!expected.getMessage().contains("cutover custody")) throw expected;
        }
        System.out.println("PASS closed V1/V2 OFF and V2 independent cutover required; no runtime");
    }
}
