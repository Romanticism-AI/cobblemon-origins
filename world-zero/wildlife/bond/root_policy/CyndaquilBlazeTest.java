package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.CyndaquilBlaze.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class CyndaquilBlazeTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var s=new Object();var w=new Object();var p=new Object();
        var ses=new Object();var party=new Object();var pk=new Object();var bond=new Object();var life=new Object();var room=new Object();
        var end=new V(0,64,0);var start=new V(0,64,3);
        class H implements Host{
            UUID step=UUID.randomUUID(),hit=UUID.randomUUID();boolean base=true,frontal=true,outside;int hp=39,bonus;
            Commit result=Commit.MISS;
            public Scope scope(UUID a,int t){return new Scope(new Read(s,w,p,ses,party,pk,t,u,u,u,pid,"cobblemon:cyndaquil",
                true,true,true,true),PlayerClass.ROGUE,true,bond,life,room,end,new V(1,0,0),hp,100,outside);}
            public Step settledStep(Scope s,int t){return new Step(step,p,room,t,start,end,base,true,true);}
            public Telegraph settledAttack(Scope s,Step d,int t){return new Telegraph(hit,new Object(),p,room,t,d.id(),frontal,true,true,false);}
            public Commit quillsOnce(Quills q){check(q.basePercentB()==85&&q.range()==3&&q.fullAngle()==70);bonus=q.bonusFirstHitPercentB();return result;}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).observeStep(0).state()==State.OFF);
        h.base=false;check(a.observeStep(0).state()==State.REFUSED);
        h.base=true;check(a.observeStep(0).value()==6);
        h.frontal=false;check(a.observeAttack(5).state()==State.REFUSED);
        h.frontal=true;check(a.observeAttack(6).value()==106);
        check(a.beginQuills(6,1).value()==9);check(a.finishQuills(9,1).state()==State.MISS&&h.bonus==18);
        h.result=Commit.ACTUAL_HIT;check(a.beginQuills(89,2).value()==92);check(a.finishQuills(92,2).value()==103);
        h.outside=true;check(a.beginQuills(172,3).value()==175);check(a.finishQuills(175,3).value()==85);
        check(a.beginQuills(255,4).value()==258);check(a.finishQuills(258,4).value()==93);
        h.step=UUID.randomUUID();h.hit=UUID.randomUUID();check(a.observeStep(499).value()==505);
        check(a.observeAttack(506).state()==State.REFUSED);
        var b=candidateOnly(true,roots,s,u,h,cat);
        h.hp=40;check(b.beginQuills(0,0).value()==3);check(b.finishQuills(3,0).value()==85);
        System.out.println("PASS Cyndaquil scoped front evasion, first hit only Blaze and shared cooldown");
    }
}
