package origins.partybond.root;
import java.nio.file.*;
import java.util.UUID;
import static origins.partybond.root.SouthernDirectCooldownLedger.Lane;
final class SouthernDirectCooldownLedgerTest{
 private static void ok(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    Path home=Files.createTempDirectory("southern-direct-clock-");
    try{
        var path=home.resolve("clock");var world=UUID.randomUUID();var owner=UUID.randomUUID();var a=UUID.randomUUID();var b=UUID.randomUUID();long now=(1L<<33)+10;
        var l=SouthernDirectCooldownLedger.open(path,world,true);
        for(var k:Lane.values()){
            ok(l.ready(owner,k,now));var receipt=l.reserve(owner,a,k,now);ok(receipt!=null&&receipt.until()==now+k.cd);
            ok(l.retains(receipt,now)&&l.reserve(owner,b,k,now)==null);
        }
        l=SouthernDirectCooldownLedger.open(path,world,false);
        for(var k:Lane.values())ok(!l.ready(owner,k,now+k.cd-1)&&l.ready(owner,k,now+k.cd));
        ok(!l.ready(owner,Lane.CHOMP,now-1));
        try{SouthernDirectCooldownLedger.open(path,UUID.randomUUID(),false);throw new AssertionError();}catch(java.io.IOException expected){}
        Files.delete(home.resolve("clock.lock"));
        try{SouthernDirectCooldownLedger.open(path,world,false);throw new AssertionError();}catch(java.io.IOException expected){}
        ok(!Files.exists(home.resolve("clock.lock")));
    } finally{try(var f=Files.list(home)){for(var p:f.toList())Files.deleteIfExists(p);}Files.delete(home);}
    System.out.println("PASS F072–F076 saved world clock seventy-five independent lanes, reopen >2^33, no specimen or missing sentinel reset");
 }
}
