package origins.partybond.root;
import java.nio.file.Files;
import java.util.UUID;
import origins.partybond.root.CroagunkCooldownLedger.Lane;
final class CroagunkCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var temp=Files.createTempDirectory("origins-croagunk-cooldown-test");
        try{
            var file=temp.resolve("pressure.txt");var world=UUID.randomUUID();var who=UUID.randomUUID();var mon=UUID.randomUUID();var other=UUID.randomUUID();
            var ledger=CroagunkCooldownLedger.open(file,world,true);long now=(1L<<33)+100;
            var string=ledger.reserve(who,mon,Lane.PRESSURE,now);ok(string!=null&&string.until()==now+200&&ledger.ready(who,Lane.VENT,now));
            var reel=ledger.reserve(who,mon,Lane.VENT,now+5);ok(reel!=null&&reel.until()==now+305);
            var reopened=CroagunkCooldownLedger.open(file,world,false);
            ok(!reopened.ready(who,Lane.PRESSURE,now+199)&&reopened.ready(who,Lane.PRESSURE,now+200)&&!reopened.ready(who,Lane.VENT,now+200));
            ok(reopened.reserve(who,other,Lane.VENT,now+304)==null&&reopened.reserve(who,other,Lane.PRESSURE,now+200)!=null);
            ok(reopened.retains(reel,now+201)&&!reopened.retains(string,now+201));
            var drain=reopened.reserve(who,other,Lane.DRAIN,now+202);var sweep=reopened.reserve(who,other,Lane.SWEEP,now+202);
            ok(drain!=null&&drain.until()==now+402&&sweep!=null&&sweep.until()==now+342&&!reopened.ready(who,Lane.DRAIN,now+401)
                &&reopened.ready(who,Lane.SWEEP,now+342));
            Files.delete(file);try{CroagunkCooldownLedger.open(file,world,true);throw new AssertionError();}catch(java.io.IOException expected){}
        }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}
        System.out.println("PASS F039 independent saved-world 140/200/300t owner/root/lane cooldown across reopen/specimen switch, no reset");
    }
}
