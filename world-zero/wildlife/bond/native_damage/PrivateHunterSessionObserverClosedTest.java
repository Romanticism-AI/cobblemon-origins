package origins.partybond.root;

import java.io.IOException;
import java.util.Set;
import java.util.UUID;

final class PrivateHunterSessionObserverClosedTest {
    public static void main(String[] args)throws ReflectiveOperationException,IOException{
        if(PrivateHunterSessionObserver.prepare(false,null,null,null,null,null)!=null)
            throw new AssertionError("off must stay closed");
        var called=new boolean[]{false};
        try {
            PrivateHunterSessionObserver.prepare(true,null,null,new UUID(1,2),Set.of(new UUID(3,4)),
                (s,w,d,r)->{called[0]=true;return new Object();});
            throw new AssertionError("missing server must refuse");
        }catch(IOException expected){if(called[0])throw new AssertionError("invalid native scope consulted approval");}
        System.out.println("typed Hunter observer OFF and missing native scope refused");
    }
}
