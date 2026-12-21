package origins.partybond.root;
import java.nio.file.Files;
import java.util.UUID;
import origins.partybond.root.LotadLilyCooldownLedger.Lane;
final class LotadLilyCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var temp=Files.createTempDirectory("origins-lotad-cooldown-test");
        try{
            var file=temp.resolve("pressure.txt");var world=UUID.randomUUID();var who=UUID.randomUUID();var mon=UUID.randomUUID();var other=UUID.randomUUID();
            var ledger=LotadLilyCooldownLedger.open(file,world,true);long now=(1L<<33)+100;
            var lens=ledger.reserve(who,mon,Lane.LILY,now);var shade=ledger.reserve(who,mon,Lane.RILL,now);var fold=ledger.reserve(who,mon,Lane.RETURN,now);
            ok(lens!=null&&lens.until()==now+180&&shade!=null&&shade.until()==now+120&&fold!=null&&fold.until()==now+300);
            var reopened=LotadLilyCooldownLedger.open(file,world,false);
            ok(!reopened.ready(who,Lane.LILY,now+179)&&reopened.ready(who,Lane.LILY,now+180)&&!reopened.ready(who,Lane.RETURN,now+299));
            ok(reopened.reserve(who,other,Lane.LILY,now+180)!=null&&reopened.retains(fold,now+181)&&!reopened.retains(lens,now+181));
            Files.delete(file);try{LotadLilyCooldownLedger.open(file,world,true);throw new AssertionError();}catch(java.io.IOException expected){}
        }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}
        System.out.println("PASS F045 independent saved-world 120/180/300t owner/root/lane cooldown across reopen/specimen switch, no reset");
    }
}
