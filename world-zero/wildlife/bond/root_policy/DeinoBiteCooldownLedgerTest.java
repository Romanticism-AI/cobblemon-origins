package origins.partybond.root;
import java.nio.file.Files;
import java.util.*;
import static origins.partybond.root.DeinoBiteCooldownLedger.Lane;
final class DeinoBiteCooldownLedgerTest{
 static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var temp=Files.createTempDirectory("origins-deino-cd");try{
        var w=UUID.randomUUID();var u=UUID.randomUUID();var z=UUID.randomUUID();var a=UUID.randomUUID();var b=UUID.randomUUID();var root=UUID.randomUUID();var f=temp.resolve("cooldown.txt");var l=DeinoBiteCooldownLedger.open(f,w,true);long t=(1L<<33)+100;
        var x=l.reserve(u,a,Lane.READ,t);ok(x!=null&&x.until()==t+200&&!l.ready(u,Lane.READ,a,t+199)&&l.ready(u,Lane.READ,b,t)&&l.ready(z,Lane.READ,a,t));
        ok(l.reserve(u,b,Lane.READ,t)!=null&&l.reserve(z,a,Lane.READ,t)!=null&&l.retains(x,t));
        var p=l.reserve(u,root,Lane.PROBE,t);ok(p.until()==t+80&&!l.ready(u,Lane.PROBE,UUID.randomUUID(),t+79));
        var y=l.reserve(u,root,Lane.CLAMP,t);ok(y.until()==t+160);
        var r=DeinoBiteCooldownLedger.open(f,w,false);ok(!r.ready(u,Lane.READ,a,t+199)&&r.ready(u,Lane.READ,a,t+200)&&r.ready(u,Lane.CLAMP,root,t+160));
    }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}
    System.out.println("PASS F068 durable exact owner/target 200t independent Read, 80/160t shared specimen cooldown");
 }
}
