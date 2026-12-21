package origins.partybond.root;
import java.nio.file.Files;
import java.util.*;
import origins.partybond.root.TaillowTwinCooldownLedger.Lane;
final class TaillowTwinCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{var temp=Files.createTempDirectory("origins-taillow-cd");try{
        var w=UUID.randomUUID();var u=UUID.randomUUID();var mon=UUID.randomUUID();var f=temp.resolve("cooldown.txt");var l=TaillowTwinCooldownLedger.open(f,w,true);long t=(1L<<33)+100;
        var x=l.reserve(u,mon,Lane.TWIN,t);ok(x!=null&&x.until()==t+280&&l.retains(x,t+5));var r=TaillowTwinCooldownLedger.open(f,w,false);ok(!r.ready(u,Lane.TWIN,t+279)&&r.reserve(u,UUID.randomUUID(),Lane.TWIN,t+280)!=null&&!r.retains(x,t+280));
        Files.delete(f);try{TaillowTwinCooldownLedger.open(f,w,true);throw new AssertionError();}catch(java.io.IOException expected){}
    }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}System.out.println("PASS F060 saved-world 280t Twin cooldown retains across exact second pulse/reopen/specimen switch");}
}
