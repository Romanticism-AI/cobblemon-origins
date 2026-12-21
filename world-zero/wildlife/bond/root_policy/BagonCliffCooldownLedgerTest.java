package origins.partybond.root;
import java.nio.file.Files;
import java.util.*;
import origins.partybond.root.BagonCliffCooldownLedger.Lane;
final class BagonCliffCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{var temp=Files.createTempDirectory("origins-bagon-cd");try{
        var w=UUID.randomUUID();var u=UUID.randomUUID();var mon=UUID.randomUUID();var f=temp.resolve("cooldown.txt");var l=BagonCliffCooldownLedger.open(f,w,true);long t=(1L<<33)+100;
        var x=l.reserve(u,mon,Lane.STRIKE,t);ok(x!=null&&x.until()==t+120);var r=BagonCliffCooldownLedger.open(f,w,false);ok(!r.ready(u,Lane.STRIKE,t+119)&&r.reserve(u,UUID.randomUUID(),Lane.STRIKE,t+120)!=null&&!r.retains(x,t+120));
        Files.delete(f);try{BagonCliffCooldownLedger.open(f,w,true);throw new AssertionError();}catch(java.io.IOException expected){}
    }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}System.out.println("PASS F064 separate saved-world Cliff Strike120t cooldown across reopen/specimen switch");}
}
