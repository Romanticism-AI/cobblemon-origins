package origins.partybond.root;
import java.nio.file.Files;
import java.util.UUID;
import origins.partybond.root.RowletQuillCooldownLedger.Lane;
final class RowletQuillCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var temp=Files.createTempDirectory("origins-rowlet-cooldown-test");
        try{
            var file=temp.resolve("pressure.txt");var world=UUID.randomUUID();var who=UUID.randomUUID();var mon=UUID.randomUUID();var other=UUID.randomUUID();
            var ledger=RowletQuillCooldownLedger.open(file,world,true);long now=(1L<<33)+100;
            var stake=ledger.reserve(who,mon,Lane.STAKE,now);ok(stake!=null&&stake.until()==now+140);var dart=ledger.reserve(who,mon,Lane.DART,now);var fan=ledger.reserve(who,mon,Lane.FAN,now);var ret=ledger.reserve(who,mon,Lane.RETURN,now);
            ok(dart!=null&&dart.until()==now+80&&fan!=null&&fan.until()==now+160&&ret!=null&&ret.until()==now+280);
            var reopened=RowletQuillCooldownLedger.open(file,world,false);
            ok(!reopened.ready(who,Lane.DART,now+79)&&reopened.ready(who,Lane.DART,now+80)&&!reopened.ready(who,Lane.RETURN,now+279));
            ok(reopened.reserve(who,other,Lane.DART,now+80)!=null&&reopened.retains(ret,now+81)&&!reopened.retains(dart,now+81));
            Files.delete(file);try{RowletQuillCooldownLedger.open(file,world,true);throw new AssertionError();}catch(java.io.IOException expected){}
        }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}
        System.out.println("PASS F053 independent saved-world 140/80/160/280t owner/root/lane cooldown across reopen/specimen switch, no reset");
    }
}
