package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.NumelMagmaPin.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class NumelMagmaPinTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var s=new Object();var w=new Object();var p=new Object();var room=new Object();
        var session=new Object();var party=new Object();var pk=new Object();var bond=new Object();var life=new Object();var center=new V(12,64,0);
        class H implements Host{
            UUID cast=UUID.randomUUID();int duration=11;boolean stationary=true,complete=true,point=true;Object live=life;
            public Scope scope(UUID u0,int t){return new Scope(new Read(s,w,p,session,party,pk,t,u,u,u,pid,"cobblemon:numel",
                true,true,true,true),PlayerClass.MAGE,true,bond,live,room,new V(0,64,0));}
            public Prep exactSettledPrep(Scope a,int t){return new Prep(cast,p,room,t-duration,t,true,stationary,complete);}
            public boolean visibleValidPoint(Scope a,V x,int t){return point;}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).prepared(0).state()==State.OFF);
        h.duration=10;check(a.prepared(11).state()==State.REFUSED);
        h.duration=11;h.stationary=false;check(a.prepared(11).state()==State.REFUSED);
        h.stationary=true;check(a.prepared(11).value()==151);
        check(a.begin(11,0,new V(12.01,64,0)).state()==State.REFUSED);
        check(a.begin(11,0,center).value()==18);h.point=false;check(a.finish(18,0).state()==State.REFUSED);
        h.point=true;check(a.begin(18,1,center).value()==25);check(a.finish(25,1).value()==225);
        check(a.finish(25,1).state()==State.REFUSED);
        check(a.begin(164,2,center).state()==State.REFUSED);
        check(a.begin(165,2,center).value()==172);check(a.finish(172,2).value()==332);
        check(a.view(172).size()==2&&a.view(225).size()==1);
        check(a.prepared(225).state()==State.REFUSED);h.cast=UUID.randomUUID();check(a.prepared(225).value()==365);
        h.live=new Object();check(a.view(226).isEmpty());
        check(a.begin(312,3,center).value()==319);check(a.finish(319,3).value()==479);
        System.out.println("PASS Numel stationary exact Heat and bounded virtual pin lifetime");
    }
}
