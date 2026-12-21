package origins.partybond.root;
import java.nio.file.Files;
import java.util.UUID;
import origins.partybond.root.RioluStrikeCooldownLedger.Lane;
final class RioluStrikeCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var temp=Files.createTempDirectory("origins-riolu-cooldown-test");
        try{
            var file=temp.resolve("pressure.txt");var world=UUID.randomUUID();var who=UUID.randomUUID();var mon=UUID.randomUUID();var other=UUID.randomUUID();
            var ledger=RioluStrikeCooldownLedger.open(file,world,true);long now=(1L<<33)+100;
            var palm=ledger.reserve(who,mon,Lane.PALM,now);var wave=ledger.reserve(who,mon,Lane.WAVE,now);var hammer=ledger.reserve(who,mon,Lane.HAMMER,now);
            ok(palm!=null&&palm.until()==now+80&&wave!=null&&wave.until()==now+160&&hammer!=null&&hammer.until()==now+280);
            var reopened=RioluStrikeCooldownLedger.open(file,world,false);
            ok(!reopened.ready(who,Lane.PALM,now+79)&&reopened.ready(who,Lane.PALM,now+80)&&!reopened.ready(who,Lane.HAMMER,now+279));
            ok(reopened.reserve(who,other,Lane.PALM,now+80)!=null&&reopened.retains(hammer,now+81)&&!reopened.retains(palm,now+81));
            Files.delete(file);try{RioluStrikeCooldownLedger.open(file,world,true);throw new AssertionError();}catch(java.io.IOException expected){}
        }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}
        System.out.println("PASS F051 independent saved-world 80/160/280t owner/root/lane cooldown across reopen/specimen switch, no reset");
    }
}
