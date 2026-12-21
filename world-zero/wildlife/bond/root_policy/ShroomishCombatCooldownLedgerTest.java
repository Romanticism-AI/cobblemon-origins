package origins.partybond.root;
import java.nio.file.Files;
import java.util.UUID;
import origins.partybond.root.ShroomishCombatCooldownLedger.Lane;
final class ShroomishCombatCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{var temp=Files.createTempDirectory("origins-shroomish-test");try{
        var w=UUID.randomUUID();var u=UUID.randomUUID();var mon=UUID.randomUUID();var file=temp.resolve("cooldown.txt");var l=ShroomishCombatCooldownLedger.open(file,w,true);long t=(1L<<33)+100;
        int[] values={200,160,120,240,320,160};int i=0;for(var lane:Lane.values()){var r=l.reserve(u,mon,lane,t);ok(r!=null&&r.until()==t+values[i++]);}
        var r=ShroomishCombatCooldownLedger.open(file,w,false);ok(!r.ready(u,Lane.STUN,t+199)&&r.reserve(u,UUID.randomUUID(),Lane.STUN,t+200)!=null&&!r.ready(u,Lane.BLOOM,t+200));
        Files.delete(file);try{ShroomishCombatCooldownLedger.open(file,w,true);throw new AssertionError();}catch(java.io.IOException expected){}
    }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}
    System.out.println("PASS F057 independent saved-world 200/160/120/240/320/160t lanes across reopen, specimen switch, no reset");}
}
