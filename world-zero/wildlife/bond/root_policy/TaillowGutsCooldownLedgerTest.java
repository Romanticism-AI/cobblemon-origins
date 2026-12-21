package origins.partybond.root;
import java.nio.file.Files;
import java.util.*;
import origins.partybond.root.TaillowGutsCooldownLedger.Lane;
final class TaillowGutsCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{var temp=Files.createTempDirectory("origins-taillow-guts-cd");try{
        var w=UUID.randomUUID();var u=UUID.randomUUID();var mon=UUID.randomUUID();var f=temp.resolve("cooldown.txt");var l=TaillowGutsCooldownLedger.open(f,w,true);long t=(1L<<33)+100;
        var x=l.reserve(u,mon,Lane.GUTS,t);ok(x!=null&&x.until()==t+440&&l.retains(x,t+80));var r=TaillowGutsCooldownLedger.open(f,w,false);ok(!r.ready(u,Lane.GUTS,t+439)&&r.reserve(u,UUID.randomUUID(),Lane.GUTS,t+440)!=null&&!r.retains(x,t+440));
        Files.delete(f);try{TaillowGutsCooldownLedger.open(f,w,true);throw new AssertionError();}catch(java.io.IOException expected){}
    }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}System.out.println("PASS F060 separate saved-world Guts ICD440 survives reopen/specimen switch");}
}
