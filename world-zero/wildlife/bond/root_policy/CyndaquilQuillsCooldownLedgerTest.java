package origins.partybond.root;
import java.nio.file.Files;
import java.util.*;
import static origins.partybond.root.CyndaquilQuillsCooldownLedger.Lane;
final class CyndaquilQuillsCooldownLedgerTest{
 static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var temp=Files.createTempDirectory("origins-cyndaquil-cd");try{
        var w=UUID.randomUUID();var a=UUID.randomUUID();var mon=UUID.randomUUID();var f=temp.resolve("cooldown.txt");var l=CyndaquilQuillsCooldownLedger.open(f,w,true);long t=(1L<<33)+100;
        var q=l.reserve(a,mon,Lane.QUILL,t);ok(q.until()==t+80&&!l.releaseMiss(q,t));
        var x=l.reserve(a,mon,Lane.BLAZE,t);ok(x.until()==t+240&&l.releaseMiss(x,t));
        var y=l.reserve(a,mon,Lane.BLAZE,t);ok(!y.attempt().equals(x.attempt())&&!l.releaseMiss(x,t)&&l.retains(y,t));
        var r=CyndaquilQuillsCooldownLedger.open(f,w,false);ok(!r.ready(a,Lane.BLAZE,t+239)&&r.ready(a,Lane.BLAZE,t+240)&&!r.releaseMiss(y,t+1));
    }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}
    System.out.println("PASS F067 durable shared Blaze 240t and Quill80t exact miss reservation rollback/unique attempt");
 }
}
