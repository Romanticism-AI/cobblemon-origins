package origins.partybond.root;
import java.nio.file.Files;
import java.util.UUID;
import origins.partybond.root.FletchlingRallyLedger.Lane;
final class FletchlingRallyLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var temp=Files.createTempDirectory("origins-fletchling-cooldown-test");
        try{
            var file=temp.resolve("pressure.txt");var world=UUID.randomUUID();var who=UUID.randomUUID();var mon=UUID.randomUUID();var other=UUID.randomUUID();
            var ledger=FletchlingRallyLedger.open(file,world,true);long now=(1L<<33)+100;
            var initial=ledger.reserve(who,mon,Lane.RALLY,now);ok(initial!=null&&initial.until()==now+240);
            var reopened=FletchlingRallyLedger.open(file,world,false);
            ok(!reopened.ready(who,Lane.RALLY,now+239)&&reopened.ready(who,Lane.RALLY,now+240));
            ok(reopened.reserve(who,other,Lane.RALLY,now+239)==null&&reopened.reserve(who,other,Lane.RALLY,now+240)!=null);
            ok(!reopened.retains(initial,now+241));
            var peck=reopened.reserve(who,other,Lane.PECK,now+241);var pass=reopened.reserve(who,other,Lane.PASS,now+241);var gale=reopened.reserve(who,other,Lane.GALE,now+241);
            ok(peck!=null&&peck.until()==now+341&&pass!=null&&pass.until()==now+541&&gale!=null&&gale.until()==now+401);
            ok(!reopened.ready(who,Lane.GALE,now+400)&&reopened.ready(who,Lane.GALE,now+401)&&reopened.ready(who,Lane.PECK,now+341));
            Files.delete(file);try{FletchlingRallyLedger.open(file,world,true);throw new AssertionError();}catch(java.io.IOException expected){}
        }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}
        System.out.println("PASS F042 independent saved-world 100/160/240/300t owner/root/lane cooldown across reopen/specimen switch, no reset");
    }
}
