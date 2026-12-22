package origins.partybond.root;
import java.nio.file.*;
import java.util.UUID;
import static origins.partybond.root.NacliPurifyCooldownLedger.Lane;
final class NacliPurifyCooldownLedgerTest{
 static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    Path dir=Files.createTempDirectory("nacli-purify-");try{
        var path=dir.resolve("clock");var world=UUID.randomUUID();var caster=UUID.randomUUID();var target=UUID.randomUUID();var other=UUID.randomUUID();var pet=UUID.randomUUID();long now=(1L<<33)+7;
        var l=NacliPurifyCooldownLedger.open(path,world,true);var r=l.reserve(caster,target,pet,Lane.PURIFY,now);ok(r!=null&&l.retains(r,now));
        ok(!l.ready(caster,target,Lane.PURIFY,now+239)&&l.ready(caster,target,Lane.PURIFY,now+240));
        ok(l.ready(caster,other,Lane.PURIFY,now)&&l.ready(other,target,Lane.PURIFY,now)&&!l.ready(caster,caster,Lane.PURIFY,now));
        l=NacliPurifyCooldownLedger.open(path,world,false);ok(l.reserve(caster,target,UUID.randomUUID(),Lane.PURIFY,now+239)==null&&l.retains(r,now));
        ok(l.reserve(caster,other,pet,Lane.PURIFY,now)!=null);
        Files.delete(dir.resolve("clock.lock"));try{NacliPurifyCooldownLedger.open(path,world,false);throw new AssertionError();}catch(java.io.IOException expected){}
    }finally{try(var f=Files.list(dir)){for(var p:f.toList())Files.deleteIfExists(p);}Files.delete(dir);}
    System.out.println("PASS F077 separate caster/recipient durable 240t pair ICD, restart >2^33, no specimen reset");
 }
}
