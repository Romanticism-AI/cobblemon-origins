package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.OnixFaultline.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class OnixFaultlineTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var id=UUID.randomUUID();var s=new Object();var w=new Object();
        var p=new Object();var se=new Object();var party=new Object();var pk=new Object();var bond=new Object();var life=new Object();
        var room=new Object();var body=new Object();var role=new Object();var a=new V(-3,64,0);var b=new V(3,64,0);
        class H implements Host{
            boolean allowed=true,reverse,verified=true,ordinary=true,guardian=true;Object mob=body;
            UUID event=UUID.randomUUID(),hit=UUID.randomUUID();double x;Tier tier=Tier.NORMAL;Damage last;
            public Scope scope(UUID u0,int t){return new Scope(new Read(s,w,p,se,party,pk,t,u,u,u,pid,
                "cobblemon:onix",true,true,true,true),role,life,bond,room,true,new V(0,64,0));}
            public boolean currentReservedGuardian(Scope z,int t){return guardian;}
            public boolean visibleSupportedSegment(Scope z,V a,V b,int t){return allowed;}
            Enemy enemy(){return new Enemy(id,mob,room,tier,true);}
            public Trip exactTrip(Scope z,long line,int t){return new Trip(event,line,enemy(),t,new V(x,64,reverse?1:-1),new V(x,64,reverse?-1:1),verified);}
            public boolean applyCrossingOnce(Damage d){last=d;return true;}
            public Incoming pendingDamage(Scope z,int t){return new Incoming(hit,new Object(),enemy(),p,t,10,ordinary);}
            public boolean mitigateOnce(Protection o){return o.percent()==18;}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var z=candidateOnly(true,roots,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).cross(0).state()==State.OFF);
        h.guardian=false;check(z.begin(0,0,a,b).state()==State.REFUSED);h.guardian=true;
        check(z.begin(0,0,a,b).value()==8);check(z.finish(8,0).value()==128);
        h.reverse=true;check(z.cross(8).state()==State.REFUSED);h.reverse=false;
        h.x=3.01;check(z.cross(8).state()==State.REFUSED);h.x=3;
        h.verified=false;check(z.cross(8).state()==State.REFUSED);h.verified=true;
        check(z.cross(8).state()==State.CROSSED&&h.last.basePercent()==55&&h.last.threatPercent()==180&&h.last.slow()==16);
        h.event=UUID.randomUUID();check(z.cross(9).state()==State.REFUSED);
        h.mob=new Object();check(z.protect(9).state()==State.BASE);
        h.mob=body;h.hit=UUID.randomUUID();h.ordinary=false;check(z.protect(10).state()==State.REFUSED);
        h.ordinary=true;check(z.protect(10).value()==18);h.hit=UUID.randomUUID();check(z.protect(11).state()==State.BASE);
        check(z.begin(248,1,a,b).value()==256);check(z.finish(256,1).value()==376);
        h.tier=Tier.NO_CONTROL;check(z.cross(257).state()==State.CROSSED&&h.last.slow()==0);
        h.hit=UUID.randomUUID();check(z.protect(337).state()==State.BASE);
        System.out.println("PASS Onix exact finite directional crossing and one attacker-only defense");
    }
}
