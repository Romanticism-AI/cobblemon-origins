package origins.partybond.root;
import java.nio.file.Files;
import java.util.UUID;
import origins.partybond.root.ScytherCutCooldownLedger.Lane;
final class ScytherCutCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var temp=Files.createTempDirectory("origins-scyther-cooldown-test");
        try{
            var file=temp.resolve("pressure.txt");var world=UUID.randomUUID();var who=UUID.randomUUID();var mon=UUID.randomUUID();var other=UUID.randomUUID();
            var ledger=ScytherCutCooldownLedger.open(file,world,true);long now=(1L<<33)+100;
            var cross=ledger.reserve(who,mon,Lane.CROSS,now);var carve=ledger.reserve(who,mon,Lane.CARVE,now);var counter=ledger.reserve(who,mon,Lane.COUNTER,now);
            ok(cross!=null&&cross.until()==now+80&&carve!=null&&carve.until()==now+280&&counter!=null&&counter.until()==now+100);
            var reopened=ScytherCutCooldownLedger.open(file,world,false);
            ok(!reopened.ready(who,Lane.CROSS,now+79)&&reopened.ready(who,Lane.CROSS,now+80)&&!reopened.ready(who,Lane.COUNTER,now+99));
            ok(reopened.reserve(who,other,Lane.CROSS,now+80)!=null&&reopened.retains(counter,now+81)&&!reopened.retains(cross,now+81));
            var tech=reopened.reserve(who,other,Lane.TECHNICIAN,now+81);ok(tech!=null&&!reopened.ready(who,Lane.TECHNICIAN,now+81)&&reopened.releaseMiss(tech,now+81)&&reopened.ready(who,Lane.TECHNICIAN,now+81)&&!reopened.releaseMiss(tech,now+81));var second=reopened.reserve(who,other,Lane.TECHNICIAN,now+81);ok(second!=null&&!second.attempt().equals(tech.attempt())&&!reopened.releaseMiss(tech,now+81)&&reopened.retains(second,now+81));
            Files.delete(file);try{ScytherCutCooldownLedger.open(file,world,true);throw new AssertionError();}catch(java.io.IOException expected){}
        }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}
        System.out.println("PASS F054 independent saved-world 80/280/100t owner/root/lane cooldown across reopen/specimen switch, no reset");
    }
}
