package origins.partybond.root;
import java.nio.file.Files;
import java.util.*;
import origins.partybond.root.DwebbleRubbleCooldownLedger.Lane;
final class DwebbleRubbleCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{var temp=Files.createTempDirectory("origins-dwebble-cd");try{
        var w=UUID.randomUUID();var u=UUID.randomUUID();var mon=UUID.randomUUID();var f=temp.resolve("cooldown.txt");var l=DwebbleRubbleCooldownLedger.open(f,w,true);long t=(1L<<33)+100;
        var x=l.reserve(u,mon,Lane.FAN,t);ok(x!=null&&x.until()==t+180);var r=DwebbleRubbleCooldownLedger.open(f,w,false);ok(!r.ready(u,Lane.FAN,t+179)&&r.reserve(u,UUID.randomUUID(),Lane.FAN,t+180)!=null&&!r.retains(x,t+180));
        Files.delete(f);try{DwebbleRubbleCooldownLedger.open(f,w,true);throw new AssertionError();}catch(java.io.IOException expected){}
    }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}System.out.println("PASS F069 separate saved-world Rubble Fan180t cooldown across reopen/specimen switch");}
}
