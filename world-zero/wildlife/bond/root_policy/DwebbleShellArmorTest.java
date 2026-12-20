package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.DwebbleShellArmor.*;
public final class DwebbleShellArmorTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var s=new Object();var w=new Object();var p=new Object();
        var se=new Object();var party=new Object();var pk=new Object();var role=new Object();var room=new Object();
        var life=new Object();var bond=new Object();var foe=new Object();
        class H implements Host{
            int start;UUID crouch=UUID.randomUUID(),hit=UUID.randomUUID();
            boolean guardian=true,ground=true,front=true,ordinary=true,barrier,commit=true;
            public Scope scope(UUID u0,int t){return new Scope(new Read(s,w,p,se,party,pk,t,u,u,u,pid,"cobblemon:dwebble",
                true,true,true,true),role,room,life,bond,true);}
            public boolean currentlyReservedGuardian(Scope s,int t){return guardian;}
            public Crouch exactCrouchWindow(Scope s,int t){return new Crouch(p,room,start,t,crouch,ground,true);}
            public Hit pendingIncoming(Scope s,int t){return new Hit(hit,new Object(),foe,p,room,t,true,front,ordinary,barrier,100);}
            public boolean reduceOnce(Reduction r){check(r.percent()==15);return commit;}
            void fresh(){hit=UUID.randomUUID();}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).crouch(0).state()==State.OFF);
        check(a.crouch(13).state()==State.REFUSED);h.guardian=false;check(a.crouch(14).state()==State.REFUSED);
        h.guardian=true;h.ground=false;check(a.crouch(14).state()==State.REFUSED);
        h.ground=true;check(a.crouch(14).value()==94);
        h.front=false;check(a.protect(15).state()==State.BASE);
        h.front=true;h.ordinary=false;h.fresh();check(a.protect(16).state()==State.BASE);
        h.ordinary=true;h.barrier=true;h.fresh();check(a.protect(17).state()==State.BASE);
        h.barrier=false;h.commit=false;h.fresh();check(a.protect(18).state()==State.REFUSED);
        h.commit=true;check(a.protect(18).state()==State.REFUSED);
        h.fresh();check(a.protect(19).value()==15);h.fresh();check(a.protect(20).state()==State.BASE);
        check(a.crouch(174).state()==State.REFUSED);
        h.start=174;h.crouch=UUID.randomUUID();check(a.crouch(188).value()==268);
        h.fresh();check(a.protect(268).state()==State.BASE);
        System.out.println("PASS Dwebble continuous crouch and exact one-hit own barrier exclusion");
    }
}
