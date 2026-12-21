package origins.partybond.root;
import java.nio.file.Files;
import java.util.UUID;
import origins.partybond.root.JoltikThreadCooldownLedger.Lane;
final class JoltikThreadCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var temp=Files.createTempDirectory("origins-joltik-cooldown-test");
        try{
            var file=temp.resolve("pressure.txt");var world=UUID.randomUUID();var who=UUID.randomUUID();var mon=UUID.randomUUID();var other=UUID.randomUUID();
            var ledger=JoltikThreadCooldownLedger.open(file,world,true);long now=(1L<<33)+100;
            var outbound=ledger.reserve(who,mon,Lane.THREAD,now);ok(outbound!=null&&outbound.until()==now+180&&ledger.ready(who,Lane.VOLT,now));
            var inbound=ledger.reserve(who,mon,Lane.VOLT,now+5);ok(inbound!=null&&inbound.until()==now+265);
            var reopened=JoltikThreadCooldownLedger.open(file,world,false);
            ok(!reopened.ready(who,Lane.THREAD,now+179)&&reopened.ready(who,Lane.THREAD,now+180)&&!reopened.ready(who,Lane.VOLT,now+180));
            ok(reopened.reserve(who,other,Lane.VOLT,now+264)==null&&reopened.reserve(who,other,Lane.THREAD,now+180)!=null);
            ok(reopened.retains(inbound,now+181)&&!reopened.retains(outbound,now+181));
            Files.delete(file);try{JoltikThreadCooldownLedger.open(file,world,true);throw new AssertionError();}catch(java.io.IOException expected){}
        }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}
        System.out.println("PASS F044 independent saved-world 180/260t owner/root/lane cooldown across reopen/specimen switch, no reset");
    }
}
