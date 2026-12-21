package origins.partybond.root;
import java.nio.file.Files;
import java.util.*;
import origins.partybond.root.TurtwigRazorCooldownLedger.Lane;
final class TurtwigRazorCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{var temp=Files.createTempDirectory("origins-turtwig-cd");try{
        var w=UUID.randomUUID();var u=UUID.randomUUID();var mon=UUID.randomUUID();var f=temp.resolve("cooldown.txt");var l=TurtwigRazorCooldownLedger.open(f,w,true);long t=(1L<<33)+100;
        var x=l.reserve(u,mon,Lane.RAZOR,t);ok(x!=null&&x.until()==t+100);var r=TurtwigRazorCooldownLedger.open(f,w,false);ok(!r.ready(u,Lane.RAZOR,t+99)&&r.reserve(u,UUID.randomUUID(),Lane.RAZOR,t+100)!=null&&!r.retains(x,t+100));
        Files.delete(f);try{TurtwigRazorCooldownLedger.open(f,w,true);throw new AssertionError();}catch(java.io.IOException expected){}
    }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}System.out.println("PASS F061 saved-world Razor Leaf100t reserved cooldown survives reopen/specimen switch");}
}
