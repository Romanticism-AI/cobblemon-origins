package origins.partybond.root;
import java.nio.file.Files;
import java.util.UUID;
import origins.partybond.root.DreepyCooldownLedger.Lane;
final class DreepyCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var temp=Files.createTempDirectory("origins-dreepy-cooldown-test");
        try{
            var file=temp.resolve("pressure.txt");var world=UUID.randomUUID();var who=UUID.randomUUID();var mon=UUID.randomUUID();var other=UUID.randomUUID();
            var ledger=DreepyCooldownLedger.open(file,world,true);long now=(1L<<33)+100;
            var outbound=ledger.reserve(who,mon,Lane.DRIFTLINE,now);ok(outbound!=null&&outbound.until()==now+160&&ledger.ready(who,Lane.RETURN_LANE,now));
            var inbound=ledger.reserve(who,mon,Lane.RETURN_LANE,now+5);ok(inbound!=null&&inbound.until()==now+225);
            var reopened=DreepyCooldownLedger.open(file,world,false);
            ok(!reopened.ready(who,Lane.DRIFTLINE,now+159)&&reopened.ready(who,Lane.DRIFTLINE,now+160)&&!reopened.ready(who,Lane.RETURN_LANE,now+160));
            ok(reopened.reserve(who,other,Lane.RETURN_LANE,now+224)==null&&reopened.reserve(who,other,Lane.DRIFTLINE,now+160)!=null);
            ok(reopened.retains(inbound,now+161)&&!reopened.retains(outbound,now+161));
            Files.delete(file);try{DreepyCooldownLedger.open(file,world,true);throw new AssertionError();}catch(java.io.IOException expected){}
        }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}
        System.out.println("PASS F040 independent saved-world 160/220t owner/root/lane cooldown across reopen/specimen switch, no reset");
    }
}
