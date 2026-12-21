package origins.partybond.root;
import java.nio.file.Files;
import java.util.UUID;
import origins.partybond.root.OddishDirectCooldownLedger.Lane;
final class OddishDirectCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var temp=Files.createTempDirectory("origins-oddish-cooldown-test");
        try{
            var file=temp.resolve("pressure.txt");var world=UUID.randomUUID();var who=UUID.randomUUID();var mon=UUID.randomUUID();var other=UUID.randomUUID();
            var ledger=OddishDirectCooldownLedger.open(file,world,true);long now=(1L<<33)+100;
            var absorb=ledger.reserve(who,mon,Lane.ABSORB,now);var acid=ledger.reserve(who,mon,Lane.ACID,now);
            ok(absorb!=null&&absorb.until()==now+100&&acid!=null&&acid.until()==now+140);
            var reopened=OddishDirectCooldownLedger.open(file,world,false);
            ok(!reopened.ready(who,Lane.ABSORB,now+99)&&reopened.ready(who,Lane.ABSORB,now+100)&&!reopened.ready(who,Lane.ACID,now+139));
            ok(reopened.reserve(who,other,Lane.ABSORB,now+100)!=null&&reopened.retains(acid,now+101)&&!reopened.retains(absorb,now+101));
            Files.delete(file);try{OddishDirectCooldownLedger.open(file,world,true);throw new AssertionError();}catch(java.io.IOException expected){}
        }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}
        System.out.println("PASS F049 independent saved-world 100/140t owner/root/lane cooldown across reopen/specimen switch, no reset");
    }
}
