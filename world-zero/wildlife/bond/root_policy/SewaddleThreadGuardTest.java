package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.SewaddleThreadGuard.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class SewaddleThreadGuardTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var a=UUID.randomUUID();var b=UUID.randomUUID();var c=UUID.randomUUID();var server=new Object();var w=new Object();
        var room=new Object();var ally=new Object();var as=new Object();var attacker=new Object();
        class H implements Host{
            final UUID u,pid=UUID.randomUUID();final Object p=new Object(),session=new Object(),party=new Object(),pk=new Object(),
                role=new Object(),bond=new Object(),life=new Object();
            boolean guardian=true,consent=true,direct=true;double range=8;UUID hit=UUID.randomUUID();int damage=100,reductions;
            H(UUID u){this.u=u;}
            public Scope scope(UUID a,int t){return new Scope(new Read(server,w,p,session,party,pk,t,u,u,u,pid,"cobblemon:sewaddle",
                true,true,true,true),role,room,life,bond,true,new V(0,64,0));}
            public boolean currentReservedGuardian(Scope caster,int t){return guardian;}
            public Ally recipient(Scope caster,UUID id,int t){return new Ally(c,ally,room,as,new V(range,64,0),true,true,true,consent,100);}
            public Hit pending(Scope owner,Ally a,int t){return new Hit(hit,new Object(),attacker,ally,room,t,damage,direct,true);}
            public boolean applyExactOnce(Reduction d){reductions++;return true;}
        }
        var h=new H(a);var j=new H(b);var shared=Registry.forServer(server);
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var catalog=Path.of(args[1]);
        var x=candidateOnly(true,roots,shared,a,h,catalog);var y=candidateOnly(true,roots,shared,b,j,catalog);
        check(candidateOnly(false,null,null,null,null,null).protect(0,c).state()==State.OFF);
        h.guardian=false;check(x.begin(0,0,c).state()==State.REFUSED);h.guardian=true;
        h.range=8.1;check(x.begin(0,0,c).state()==State.REFUSED);h.range=8;
        check(x.begin(0,0,c).value()==4);check(y.begin(0,0,c).value()==4);
        check(x.finish(4,0).value()==84);check(y.finish(4,0).state()==State.REFUSED);
        h.direct=false;check(x.protect(5,c).state()==State.REFUSED);
        h.direct=true;h.range=40;check(x.protect(6,c).value()==7&&h.reductions==1);
        check(x.protect(6,c).state()==State.BASE);
        check(y.begin(6,1,c).value()==10);check(y.finish(10,1).value()==90);
        j.damage=20;j.hit=h.hit;check(y.protect(11,c).state()==State.REFUSED);j.hit=UUID.randomUUID();
        check(y.protect(12,c).value()==4);
        h.range=8;check(x.begin(164,1,c).value()==168);check(x.finish(168,1).value()==248);
        h.consent=false;h.hit=UUID.randomUUID();check(x.protect(169,c).state()==State.REFUSED);
        h.consent=true;check(x.protect(170,c).state()==State.BASE);
        System.out.println("PASS Sewaddle globally nonstacking Thread Guard and capped exact reduction");
    }
}
