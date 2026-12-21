package origins.partybond.root;
import java.nio.file.Files;
import java.util.UUID;
import origins.partybond.root.MagnemitePolarCooldownLedger.Lane;
final class MagnemitePolarCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var temp=Files.createTempDirectory("origins-magnemite-cooldown-test");
        try{
            var file=temp.resolve("pressure.txt");var world=UUID.randomUUID();var who=UUID.randomUUID();var mon=UUID.randomUUID();var other=UUID.randomUUID();
            var ledger=MagnemitePolarCooldownLedger.open(file,world,true);long now=(1L<<33)+100;
            var pin=ledger.reserve(who,mon,Lane.PIN,now);var shock=ledger.reserve(who,mon,Lane.SHOCK,now);var bridge=ledger.reserve(who,mon,Lane.BRIDGE,now);var magnet=ledger.reserve(who,mon,Lane.MAGNET,now);
            ok(pin!=null&&pin.until()==now+80&&shock!=null&&shock.until()==now+80&&bridge!=null&&bridge.until()==now+300&&magnet!=null&&magnet.until()==now+140);
            var reopened=MagnemitePolarCooldownLedger.open(file,world,false);
            ok(!reopened.ready(who,Lane.PIN,now+79)&&reopened.ready(who,Lane.PIN,now+80)&&!reopened.ready(who,Lane.BRIDGE,now+299));
            ok(reopened.reserve(who,other,Lane.PIN,now+80)!=null&&reopened.retains(bridge,now+81)&&!reopened.retains(pin,now+81));
            Files.delete(file);try{MagnemitePolarCooldownLedger.open(file,world,true);throw new AssertionError();}catch(java.io.IOException expected){}
        }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}
        System.out.println("PASS F047 independent saved-world 80/140/300t owner/root/lane cooldown across reopen/specimen switch, no reset");
    }
}
