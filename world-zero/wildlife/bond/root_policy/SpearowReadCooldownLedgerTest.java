package origins.partybond.root;
import java.nio.file.Files;
import java.util.*;
import origins.partybond.root.SpearowReadCooldownLedger.Lane;
final class SpearowReadCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{var temp=Files.createTempDirectory("origins-spearow-cd");try{
        var w=UUID.randomUUID();var u=UUID.randomUUID();var mon=UUID.randomUUID();var f=temp.resolve("cooldown.txt");var l=SpearowReadCooldownLedger.open(f,w,true);long t=(1L<<33)+100;
        int[] values={80,160,200,240,280,160};int i=0;for(var lane:Lane.values()){var r=l.reserve(u,mon,lane,t);ok(r!=null&&r.until()==t+values[i++]);}
        var r=SpearowReadCooldownLedger.open(f,w,false);ok(!r.ready(u,Lane.PECK,t+79)&&r.reserve(u,UUID.randomUUID(),Lane.PECK,t+80)!=null&&!r.ready(u,Lane.READ,t+80));
        Files.delete(f);try{SpearowReadCooldownLedger.open(f,w,true);throw new AssertionError();}catch(java.io.IOException expected){}
    }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}System.out.println("PASS F059 saved-world 80/160/200/240/280/160t cooldown lanes across reopen/specimen-switch, no reset");}
}
