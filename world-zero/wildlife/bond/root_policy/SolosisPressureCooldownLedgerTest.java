package origins.partybond.root;
import java.nio.file.Files;
import java.util.*;
import origins.partybond.root.SolosisPressureCooldownLedger.Lane;
final class SolosisPressureCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{var temp=Files.createTempDirectory("origins-solosis-cd");try{
        var w=UUID.randomUUID();var u=UUID.randomUUID();var mon=UUID.randomUUID();var f=temp.resolve("cooldown.txt");var l=SolosisPressureCooldownLedger.open(f,w,true);long t=(1L<<33)+100;
        int[] values={80,160,200,300};int i=0;for(var lane:Lane.values()){var r=l.reserve(u,mon,lane,t);ok(r!=null&&r.until()==t+values[i++]);}
        var r=SolosisPressureCooldownLedger.open(f,w,false);ok(!r.ready(u,Lane.PSYSHOCK,t+79)&&r.reserve(u,UUID.randomUUID(),Lane.PSYSHOCK,t+80)!=null&&!r.ready(u,Lane.COLLAPSE,t+80));
        Files.delete(f);try{SolosisPressureCooldownLedger.open(f,w,true);throw new AssertionError();}catch(java.io.IOException expected){}
    }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}System.out.println("PASS F058 saved-world 80/160/200/300t cooldown lanes across reopen/specimen-switch, no reset");}
}
