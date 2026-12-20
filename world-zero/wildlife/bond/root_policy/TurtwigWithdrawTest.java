package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.TurtwigWithdraw.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class TurtwigWithdrawTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var server=new Object();var world=new Object();var p=new Object();
        var se=new Object();var party=new Object();var pk=new Object();var role=new Object();var room=new Object();var life=new Object();
        var bond=new Object();var foe=new Object();var base=new V(0,64,0);
        class H implements Host{
            boolean guardian=true,support=true,direct=true;double displacement;int damage=100;UUID hit=UUID.randomUUID();V feet=base;
            public Scope scope(UUID u0,int t){return new Scope(new Read(server,world,p,se,party,pk,t,u,u,u,pid,
                "cobblemon:turtwig",true,true,true,true),role,room,life,bond,true,feet,100);}
            public boolean currentGuardian(Scope s,int t){return guardian;}
            public Motion history(Scope s,int from,int t,V anchor){return new Motion(p,room,from,t,anchor==null?base:anchor,support,true,displacement);}
            public Incoming pendingDamage(Scope s,int t){return new Incoming(hit,new Object(),foe,p,room,t,damage,direct,true);}
            public boolean mitigateOnce(Cut c){return true;}
            void fresh(){hit=UUID.randomUUID();}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,server,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).protect(0).state()==State.OFF);
        h.guardian=false;check(a.begin(0,0).state()==State.REFUSED);h.guardian=true;
        check(a.protect(0).state()==State.BASE);h.fresh();check(a.protect(20).value()==8);
        check(a.begin(20,0).value()==22);check(a.finish(22,0).value()==62);
        h.fresh();check(a.protect(22).value()==10);check(a.protect(22).state()==State.REFUSED);
        h.damage=200;h.fresh();check(a.protect(23).state()==State.LOAM);
        h.damage=100;h.displacement=.51;h.fresh();check(a.protect(24).state()==State.BASE);
        h.displacement=0;h.fresh();check(a.protect(25).state()==State.LOAM);
        h.direct=false;h.fresh();check(a.protect(26).state()==State.REFUSED);
        check(a.begin(161,1).state()==State.REFUSED);check(a.begin(162,1).value()==164);
        h.support=false;check(a.finish(164,1).state()==State.REFUSED);
        System.out.println("PASS Turtwig independent anchored passives, threshold and nonstacking mitigation");
    }
}
