package origins.partybond.root;
import java.nio.file.Files;
import java.util.UUID;
import origins.partybond.root.GastlyFogCooldownLedger.Lane;
final class GastlyFogCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var temp=Files.createTempDirectory("origins-gastly-cooldown-test");
        try{
            var file=temp.resolve("pressure.txt");var world=UUID.randomUUID();var who=UUID.randomUUID();var mon=UUID.randomUUID();var other=UUID.randomUUID();
            var ledger=GastlyFogCooldownLedger.open(file,world,true);long now=(1L<<33)+100;
            var lens=ledger.reserve(who,mon,Lane.LENS,now);var shade=ledger.reserve(who,mon,Lane.SHADE,now);var fold=ledger.reserve(who,mon,Lane.FOLD,now);
            ok(lens!=null&&lens.until()==now+160&&shade!=null&&shade.until()==now+180&&fold!=null&&fold.until()==now+300);
            var reopened=GastlyFogCooldownLedger.open(file,world,false);
            ok(!reopened.ready(who,Lane.LENS,now+159)&&reopened.ready(who,Lane.LENS,now+160)&&!reopened.ready(who,Lane.FOLD,now+299));
            ok(reopened.reserve(who,other,Lane.LENS,now+160)!=null&&reopened.retains(fold,now+161)&&!reopened.retains(lens,now+161));
            Files.delete(file);try{GastlyFogCooldownLedger.open(file,world,true);throw new AssertionError();}catch(java.io.IOException expected){}
        }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}
        System.out.println("PASS F043 independent saved-world 160/180/300t owner/root/lane cooldown across reopen/specimen switch, no reset");
    }
}
