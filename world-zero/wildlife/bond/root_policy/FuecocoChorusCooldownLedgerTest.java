package origins.partybond.root;
import java.nio.file.Files;
import java.util.*;
import origins.partybond.root.FuecocoChorusCooldownLedger.Lane;
final class FuecocoChorusCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{var temp=Files.createTempDirectory("origins-fuecoco-cd");try{
        var w=UUID.randomUUID();var u=UUID.randomUUID();var mon=UUID.randomUUID();var f=temp.resolve("cooldown.txt");var l=FuecocoChorusCooldownLedger.open(f,w,true);long t=(1L<<33)+100;
        var x=l.reserve(u,mon,Lane.SYLLABLE,t);ok(x!=null&&x.until()==t+80);var r=FuecocoChorusCooldownLedger.open(f,w,false);ok(!r.ready(u,Lane.SYLLABLE,t+79)&&r.reserve(u,UUID.randomUUID(),Lane.SYLLABLE,t+80)!=null&&!r.retains(x,t+80));
        for(var lane:Lane.values())if(lane!=Lane.SYLLABLE)ok(r.reserve(u,mon,lane,t+80).until()==t+80+lane.cd);
        Files.delete(f);try{FuecocoChorusCooldownLedger.open(f,w,true);throw new AssertionError();}catch(java.io.IOException expected){}
    }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}System.out.println("PASS F071 separate saved-world Syllable80t cooldown across reopen/specimen switch");}
}
