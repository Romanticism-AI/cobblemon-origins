package origins.partybond.root;
import java.nio.file.Files;
import java.util.UUID;
final class WishCooldownLedgerTest {
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var temp=Files.createTempDirectory("origins-wish-cooldown-test");
        try{
            var file=temp.resolve("wish.txt");var world=UUID.randomUUID();var who=UUID.randomUUID();var mon=UUID.randomUUID();var other=UUID.randomUUID();
            var ledger=WishCooldownLedger.open(file,world,true);
            long now=(1L<<33)+100;
            ok(ledger.ready(who,now));var r=ledger.reserve(who,mon,now);
            ok(r!=null&&r.until()==now+340&&ledger.retains(r,now+40)&&!ledger.ready(who,now+339));
            ok(ledger.reserve(who,other,now+20)==null);
            var reopened=WishCooldownLedger.open(file,world,false);
            ok(!reopened.ready(who,now-1)&&!reopened.ready(who,now+339)&&reopened.retains(r,now+40));
            ok(reopened.reserve(who,other,now+339)==null&&reopened.ready(who,now+340));
            var newer=reopened.reserve(who,other,now+340);ok(newer!=null&&!reopened.retains(r,now+340)&&reopened.retains(newer,now+380));
            try{WishCooldownLedger.open(file,world,true);throw new AssertionError();}catch(java.io.IOException expected){}
            try{WishCooldownLedger.open(file,UUID.randomUUID(),false);throw new AssertionError();}catch(java.io.IOException expected){}
            Files.delete(file);
            try{WishCooldownLedger.open(file,world,true);throw new AssertionError();}catch(java.io.IOException expected){}
            try{WishCooldownLedger.open(file,world,false);throw new AssertionError();}catch(java.io.IOException expected){}
        }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}
        System.out.println("PASS F029 durable owner/root cooldown survives reopen and specimen switch; saved-world clock >2^33, rollback/early/missing/reinitialize refused");
    }
}
