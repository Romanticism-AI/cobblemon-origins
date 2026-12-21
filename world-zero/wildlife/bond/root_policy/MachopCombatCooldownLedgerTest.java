package origins.partybond.root;
import java.nio.file.Files;
import java.util.UUID;
import origins.partybond.root.MachopCombatCooldownLedger.Lane;
final class MachopCombatCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var temp=Files.createTempDirectory("origins-machop-cooldown-test");
        try{
            var file=temp.resolve("pressure.txt");var world=UUID.randomUUID();var who=UUID.randomUUID();var mon=UUID.randomUUID();var other=UUID.randomUUID();
            var ledger=MachopCombatCooldownLedger.open(file,world,true);long now=(1L<<33)+100;
            var lens=ledger.reserve(who,mon,Lane.FOCUS,now);var shade=ledger.reserve(who,mon,Lane.LOW_KICK,now);var fold=ledger.reserve(who,mon,Lane.GUARD_BREAK,now);
            ok(lens!=null&&lens.until()==now+160&&shade!=null&&shade.until()==now+140&&fold!=null&&fold.until()==now+280);
            var reopened=MachopCombatCooldownLedger.open(file,world,false);
            ok(!reopened.ready(who,Lane.FOCUS,now+159)&&reopened.ready(who,Lane.FOCUS,now+160)&&!reopened.ready(who,Lane.GUARD_BREAK,now+279));
            ok(reopened.reserve(who,other,Lane.FOCUS,now+160)!=null&&reopened.retains(fold,now+161)&&!reopened.retains(lens,now+161));
            Files.delete(file);try{MachopCombatCooldownLedger.open(file,world,true);throw new AssertionError();}catch(java.io.IOException expected){}
        }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}
        System.out.println("PASS F046 independent saved-world 140/160/280t owner/root/lane cooldown across reopen/specimen switch, no reset");
    }
}
