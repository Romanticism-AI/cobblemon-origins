package origins.partybond.root;
import java.nio.file.Files;
import java.util.UUID;
import origins.partybond.root.MareepCombatCooldownLedger.Lane;
final class MareepCombatCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var temp=Files.createTempDirectory("origins-mareep-cooldown-test");
        try{
            var file=temp.resolve("pressure.txt");var world=UUID.randomUUID();var who=UUID.randomUUID();var mon=UUID.randomUUID();var other=UUID.randomUUID();
            var ledger=MareepCombatCooldownLedger.open(file,world,true);long now=(1L<<33)+100;
            var cotton=ledger.reserve(who,mon,Lane.COTTON,now);var wool=ledger.reserve(who,mon,Lane.WOOL,now);var solo=ledger.reserve(who,mon,Lane.SOLO_FLEECE,now);
            ok(cotton!=null&&cotton.until()==now+120&&wool!=null&&wool.until()==now+100&&solo!=null&&solo.until()==now+200);
            var reopened=MareepCombatCooldownLedger.open(file,world,false);
            ok(!reopened.ready(who,Lane.WOOL,now+99)&&reopened.ready(who,Lane.WOOL,now+100)&&!reopened.ready(who,Lane.SOLO_FLEECE,now+199));
            ok(reopened.reserve(who,other,Lane.WOOL,now+100)!=null&&reopened.retains(solo,now+101)&&!reopened.retains(wool,now+101));
            Files.delete(file);try{MareepCombatCooldownLedger.open(file,world,true);throw new AssertionError();}catch(java.io.IOException expected){}
        }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}
        System.out.println("PASS F048 independent saved-world 100/120/200t owner/root/lane cooldown across reopen/specimen switch, no reset");
    }
}
