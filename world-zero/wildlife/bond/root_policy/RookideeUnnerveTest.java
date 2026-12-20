package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.RookideeUnnerve.*;
public final class RookideeUnnerveTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var x=UUID.randomUUID();var y=UUID.randomUUID();
        var server=new Object();var w=new Object();var p=new Object();var session=new Object();var party=new Object();var pk=new Object();
        var bond=new Object();var life=new Object();var room=new Object();var xa=new Object();var ya=new Object();
        class H implements Host {
            Object live=life,actor=xa;UUID mob=x,cast=UUID.randomUUID(),hit=UUID.randomUUID();boolean damage=true,ordinary=true,permit=true;
            public Scope scope(UUID a,int t){return new Scope(new Read(server,w,p,session,party,pk,t,u,u,u,pid,
                "cobblemon:rookidee",true,true,true,true),PlayerClass.WARRIOR,true,bond,live,room);}
            Enemy target(){return new Enemy(mob,actor,room,true,true,true);}
            public Strike provenStrike(Scope s,int t){return new Strike(cast,hit,p,target(),t,true,damage);}
            public Incoming pendingIncoming(Scope s,int t){return new Incoming(hit,new Object(),target(),p,t,ordinary,true,10);}
            public boolean mitigateOnce(Defense d){check(d.percent()==14);return permit;}
            void fresh(){hit=UUID.randomUUID();}
            void newCast(){fresh();cast=UUID.randomUUID();}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var policy=candidateOnly(true,roots,server,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).protect(0).state()==State.OFF);
        check(policy.strike(0).state()==State.TRACKED);check(policy.strike(1).state()==State.REFUSED);
        h.fresh();check(policy.strike(1).state()==State.REFUSED);
        h.newCast();h.actor=ya;h.mob=y;check(policy.strike(2).state()==State.TRACKED);
        h.newCast();h.actor=xa;h.mob=x;h.damage=false;check(policy.strike(3).state()==State.REFUSED);
        h.damage=true;check(policy.strike(3).value()==63);
        h.actor=ya;h.mob=y;h.fresh();check(policy.protect(4).state()==State.BASE);
        h.actor=new Object();h.mob=x;h.fresh();check(policy.protect(5).state()==State.BASE);
        h.actor=xa;h.ordinary=false;h.fresh();check(policy.protect(6).state()==State.REFUSED);
        h.ordinary=true;h.permit=false;h.fresh();check(policy.protect(7).state()==State.REFUSED);
        h.permit=true;check(policy.protect(7).state()==State.REFUSED);
        h.fresh();check(policy.protect(8).value()==14);h.fresh();check(policy.protect(9).state()==State.BASE);
        h.newCast();check(policy.strike(202).state()==State.REFUSED);check(policy.strike(203).state()==State.TRACKED);
        h.newCast();check(policy.strike(304).state()==State.TRACKED);
        h.newCast();check(policy.strike(305).value()==365);
        h.live=new Object();h.fresh();check(policy.protect(306).state()==State.BASE);
        System.out.println("PASS Rookidee exact same-target distinct Flying casts and one ordinary hit protection");
    }
}
