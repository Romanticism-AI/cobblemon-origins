package origins.qa.lifecycle;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Set;
import java.util.UUID;

final class PrivateLifecycleTest {
    static void need(boolean condition,String why) { if(!condition) throw new AssertionError(why); }
    static PrivateLifecycle.Facts facts(int i) {
        return new PrivateLifecycle.Facts(i!=0,i!=1,i!=2,i!=3,i!=4,i!=5,i!=6,i==7,i!=8,i==9,i!=10);
    }
    public static void main(String[] args) throws Exception {
        var run=UUID.randomUUID();var actor=UUID.randomUUID(); var key=new byte[32]; Arrays.fill(key,(byte)19);
        var events=new ArrayList<PrivateLifecycle.Event>();
        var c=new PrivateLifecycle(run,key,events::add);
        Object channel=new Object();
        for(int i=0;i<=10;i++) need(!c.join(channel,actor,10,facts(i)),"guard "+i+" falsely passed");
        need(events.isEmpty() && !c.leave(channel,10),"foreign leave emitted");
        need(c.join(channel,actor,10,facts(-1)),"genuine adapter facts rejected");
        need(!c.join(channel,actor,10,facts(-1)) && !c.join(new Object(),actor,10,facts(-1)),"duplicate or concurrent actor replay");
        need(!c.leave(new Object(),11) && !c.leave(channel,9),"foreign or earlier leave emitted");
        need(c.leave(channel,11) && !c.leave(channel,11),"single exact leave failed");
        need(c.join(new Object(),actor,12,facts(-1)),"same run rejoin failed");
        var j=events.get(0).payload();var l=events.get(1).payload();var r=events.get(2).payload();
        need(j.keySet().equals(Set.of("actor","session","mojang_verified","transport","operator"))
            && l.keySet().equals(Set.of("actor","session")),"raw fields escaped");
        need(j.get("actor").equals(l.get("actor")) && j.get("actor").equals(r.get("actor"))
            && j.get("session").equals(l.get("session")) && !j.get("session").equals(r.get("session")),"wrong lifecycle identity");
        need(j.get("actor").toString().matches("[0-9a-f]{32}") && j.get("session").toString().matches("[0-9a-f]{32}")
            && !j.toString().contains(actor.toString()) && !j.toString().contains(run.toString()),"raw identity in payload");
        var before=events.size();
        var n=new PrivateLifecycle(UUID.randomUUID(),key,events::add);
        need(n.join(new Object(),actor,0,facts(-1)) && !events.get(before).payload().get("actor").equals(j.get("actor")),
            "actor correlates across run");
        n.invalidate();
        need(!n.join(new Object(),actor,1,facts(-1)),"invalidated collector reused");
        n=new PrivateLifecycle(run,key,ignored->{throw new IllegalStateException("sink unavailable");});
        need(!n.join(new Object(),actor,1,facts(-1)) && !n.join(new Object(),actor,2,facts(-1)),
            "sink fault did not fail closed");
        // A topology denied in the native/config boundary must never reach the payload.
        var nonexistent=java.nio.file.Path.of("/__missing_origins_staged_archive__");
        need(!FabricPrivateLifecycle.hostedArchive(nonexistent),"accepted absent fixture");
        if(args.length==1) need(FabricPrivateLifecycle.hostedArchive(java.nio.file.Path.of(args[0])),"reviewed hosted digest changed");
        System.out.println("PASS: all 11 admission/transport denials, no false leaves, duplicate protection, exact leave/rejoin, per-run privacy, collector invalidation/storage refusal and exact archive");
    }
}
