package origins.partybond.root;
import java.nio.file.Files;
import java.util.*;
import origins.partybond.root.AxewNotchCooldownLedger.Lane;
final class AxewNotchCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{var temp=Files.createTempDirectory("origins-axew-cd");try{
        var w=UUID.randomUUID();var u=UUID.randomUUID();var mon=UUID.randomUUID();var f=temp.resolve("cooldown.txt");var l=AxewNotchCooldownLedger.open(f,w,true);long t=(1L<<33)+100;
        int[] values={80,160,300};int i=0;for(var lane:Lane.values()){var r=l.reserve(u,mon,lane,t);ok(r!=null&&r.until()==t+values[i++]);}
        var r=AxewNotchCooldownLedger.open(f,w,false);ok(!r.ready(u,Lane.CLAW,t+79)&&r.reserve(u,UUID.randomUUID(),Lane.CLAW,t+80)!=null&&!r.ready(u,Lane.CLEAVE,t+80));
        Files.delete(f);try{AxewNotchCooldownLedger.open(f,w,true);throw new AssertionError();}catch(java.io.IOException expected){}
    }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}System.out.println("PASS F063 saved-world 80/160/300t cooldown across reopen specimen switch");}
}
