package origins.partybond.root;
import java.nio.file.Files;
import java.util.UUID;
import origins.partybond.root.PichuStaticCooldownLedger.Lane;
final class PichuStaticCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var temp=Files.createTempDirectory("origins-pichu-cooldown-test");
        try{
            var file=temp.resolve("pressure.txt");var world=UUID.randomUUID();var who=UUID.randomUUID();var mon=UUID.randomUUID();var other=UUID.randomUUID();
            var ledger=PichuStaticCooldownLedger.open(file,world,true);long now=(1L<<33)+100;
            var spark=ledger.reserve(who,mon,Lane.SPARK,now);var nuzzle=ledger.reserve(who,mon,Lane.NUZZLE,now);var shortout=ledger.reserve(who,mon,Lane.SHORTOUT,now);
            ok(spark!=null&&spark.until()==now+80&&nuzzle!=null&&nuzzle.until()==now+120&&shortout!=null&&shortout.until()==now+260);
            var reopened=PichuStaticCooldownLedger.open(file,world,false);
            ok(!reopened.ready(who,Lane.SPARK,now+79)&&reopened.ready(who,Lane.SPARK,now+80)&&!reopened.ready(who,Lane.SHORTOUT,now+259));
            ok(reopened.reserve(who,other,Lane.SPARK,now+80)!=null&&reopened.retains(shortout,now+81)&&!reopened.retains(spark,now+81));
            Files.delete(file);try{PichuStaticCooldownLedger.open(file,world,true);throw new AssertionError();}catch(java.io.IOException expected){}
        }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}
        System.out.println("PASS F050 independent saved-world 80/120/260t owner/root/lane cooldown across reopen/specimen switch, no reset");
    }
}
