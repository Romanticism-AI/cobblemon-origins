package origins.partybond.root;
import java.nio.file.Files;
import java.util.UUID;
import origins.partybond.root.CaterpieThreadLine.Skill;
final class CaterpieCooldownLedgerTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var temp=Files.createTempDirectory("origins-caterpie-cooldown-test");
        try{
            var file=temp.resolve("thread.txt");var world=UUID.randomUUID();var who=UUID.randomUUID();var mon=UUID.randomUUID();var other=UUID.randomUUID();
            var ledger=CaterpieCooldownLedger.open(file,world,true);long now=(1L<<33)+100;
            var string=ledger.reserve(who,mon,Skill.STRING,now);ok(string!=null&&string.until()==now+120&&ledger.ready(who,Skill.REEL,now));
            var reel=ledger.reserve(who,mon,Skill.REEL,now+5);ok(reel!=null&&reel.until()==now+305);
            var reopened=CaterpieCooldownLedger.open(file,world,false);
            ok(!reopened.ready(who,Skill.STRING,now+119)&&reopened.ready(who,Skill.STRING,now+120)&&!reopened.ready(who,Skill.REEL,now+120));
            ok(reopened.reserve(who,other,Skill.REEL,now+304)==null&&reopened.reserve(who,other,Skill.STRING,now+120)!=null);
            ok(reopened.retains(reel,now+121)&&!reopened.retains(string,now+121));
            Files.delete(file);try{CaterpieCooldownLedger.open(file,world,true);throw new AssertionError();}catch(java.io.IOException expected){}
        }finally{try(var files=Files.list(temp)){for(var p:files.toList())Files.deleteIfExists(p);}Files.deleteIfExists(temp);}
        System.out.println("PASS F037 independent saved-world 120/300t owner/root/skill cooldown across reopen/specimen switch, no reset");
    }
}
