package origins.partybond.root;
import java.nio.file.Files;
import java.util.UUID;
import origins.partybond.root.ShinxPursuitCooldownLedger.Lane;
final class ShinxPursuitCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var temp=Files.createTempDirectory("origins-shinx-cooldown-test");
        try{
            var file=temp.resolve("pressure.txt");var world=UUID.randomUUID();var who=UUID.randomUUID();var mon=UUID.randomUUID();var other=UUID.randomUUID();
            var ledger=ShinxPursuitCooldownLedger.open(file,world,true);long now=(1L<<33)+100;
            var rake=ledger.reserve(who,mon,Lane.RAKE,now);var pursuit=ledger.reserve(who,mon,Lane.PURSUIT,now);var signal=ledger.reserve(who,mon,Lane.SIGNAL,now);
            ok(rake!=null&&rake.until()==now+80&&pursuit!=null&&pursuit.until()==now+300&&signal!=null&&signal.until()==now+160);
            var reopened=ShinxPursuitCooldownLedger.open(file,world,false);
            ok(!reopened.ready(who,Lane.RAKE,now+79)&&reopened.ready(who,Lane.RAKE,now+80)&&!reopened.ready(who,Lane.SIGNAL,now+159));
            ok(reopened.reserve(who,other,Lane.RAKE,now+80)!=null&&reopened.retains(signal,now+81)&&!reopened.retains(rake,now+81));
            var tech=reopened.reserve(who,other,Lane.STATIC,now+81);ok(tech!=null&&!reopened.ready(who,Lane.STATIC,now+81)&&reopened.releaseMiss(tech,now+81)&&reopened.ready(who,Lane.STATIC,now+81)&&!reopened.releaseMiss(tech,now+81));var second=reopened.reserve(who,other,Lane.STATIC,now+81);ok(second!=null&&!second.attempt().equals(tech.attempt())&&!reopened.releaseMiss(tech,now+81)&&reopened.retains(second,now+81));
            Files.delete(file);try{ShinxPursuitCooldownLedger.open(file,world,true);throw new AssertionError();}catch(java.io.IOException expected){}
        }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}
        System.out.println("PASS F056 independent saved-world 80/300/160t owner/root/lane cooldown arake reopen/specimen switch, no reset");
    }
}
