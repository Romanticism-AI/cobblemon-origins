package origins.partybond.root;
import java.nio.file.Files;
import java.util.UUID;
import origins.partybond.root.RookideeStrikeCooldownLedger.Lane;
final class RookideeStrikeCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var temp=Files.createTempDirectory("origins-rookidee-cooldown-test");
        try{
            var file=temp.resolve("pressure.txt");var world=UUID.randomUUID();var who=UUID.randomUUID();var mon=UUID.randomUUID();var other=UUID.randomUUID();
            var ledger=RookideeStrikeCooldownLedger.open(file,world,true);long now=(1L<<33)+100;
            var peck=ledger.reserve(who,mon,Lane.PECK,now);var rush=ledger.reserve(who,mon,Lane.RUSH,now);var trip=ledger.reserve(who,mon,Lane.TRIP,now);
            ok(peck!=null&&peck.until()==now+80&&rush!=null&&rush.until()==now+280&&trip!=null&&trip.until()==now+160);
            var reopened=RookideeStrikeCooldownLedger.open(file,world,false);
            ok(!reopened.ready(who,Lane.PECK,now+79)&&reopened.ready(who,Lane.PECK,now+80)&&!reopened.ready(who,Lane.TRIP,now+159));
            ok(reopened.reserve(who,other,Lane.PECK,now+80)!=null&&reopened.retains(trip,now+81)&&!reopened.retains(peck,now+81));
            Files.delete(file);try{RookideeStrikeCooldownLedger.open(file,world,true);throw new AssertionError();}catch(java.io.IOException expected){}
        }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}
        System.out.println("PASS F052 independent saved-world 80/280/160t owner/root/lane cooldown across reopen/specimen switch, no reset");
    }
}
