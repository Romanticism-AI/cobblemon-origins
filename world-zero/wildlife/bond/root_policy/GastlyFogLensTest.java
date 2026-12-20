package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import java.util.List;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.GastlyFogLens.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class GastlyFogLensTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var owner=UUID.randomUUID();var pkid=UUID.randomUUID();var server=new Object();var w=new Object();
        var p=new Object();var ses=new Object();var party=new Object();var pk=new Object();var life=new Object();
        var bond=new Object();var room=new Object();var base=new V(0,64,0);var c=new V(10,64,0);
        class H implements Host{
            Object actor=p,live=life;UUID cast=UUID.randomUUID();int launch=8;
            boolean actual=true,direct=true,allowed=true,settle=true;double z=2.5;Fold fold;
            public Scope scope(UUID u,int t){return new Scope(new Read(server,w,p,ses,party,pk,t,owner,owner,owner,pkid,
                "cobblemon:gastly",true,true,true,true),PlayerClass.MAGE,true,bond,live,room,base,base);}
            public boolean validVisibleLensPoint(Scope s,V pos,int tick){return allowed;}
            public Trace completedTrace(Scope s,int t){return new Trace(cast,actor,room,t,launch,actual,direct,
                List.of(new V(8,64,z),new V(12,64,z)));}
            public boolean resolveFoldOnce(Fold f){if(settle)fold=f;return settle;}
            void fresh(){cast=UUID.randomUUID();}
        }
        var h=new H();var r=RootBondPolicy.readExact(Path.of(args[0]));var catalog=Path.of(args[1]);
        var f=candidateOnly(true,r,server,owner,h,catalog);
        check(candidateOnly(false,null,null,null,null,null).completed(0).state()==State.OFF);
        check(f.begin(0,0,Skill.LENS,new V(13,64,0)).state()==State.REFUSED);
        check(f.begin(0,0,Skill.LENS,c).value()==8);check(f.finish(8,0).value()==148);
        h.launch=7;check(f.completed(9).state()==State.REFUSED);
        h.launch=9;h.actor=new Object();check(f.completed(9).state()==State.REFUSED);
        h.actor=p;h.actual=false;check(f.completed(9).state()==State.REFUSED);
        h.actual=true;h.direct=false;check(f.completed(9).state()==State.REFUSED);
        h.direct=true;h.z=2.51;check(f.completed(9).state()==State.REFUSED);
        h.z=2.5;check(f.completed(9).state()==State.REFUSED);
        h.fresh();check(f.completed(9).value()==1);check(f.completed(9).state()==State.REFUSED);
        h.fresh();check(f.completed(10).value()==2);h.fresh();check(f.completed(10).state()==State.FULL);
        check(f.begin(10,1,Skill.FOLD,null).value()==21);
        h.settle=false;check(f.finish(21,1).state()==State.REFUSED);
        check(f.begin(21,2,Skill.FOLD,null).value()==32);h.settle=true;check(f.finish(32,2).value()==155);
        check(h.fold.radius()==3&&h.fold.center().equals(c)&&f.completed(32).state()==State.REFUSED);
        check(f.begin(331,3,Skill.FOLD,null).state()==State.REFUSED);
        check(f.begin(332,3,Skill.FOLD,null).value()==343);check(f.finish(343,3).value()==85&&h.fold.radius()==2);
        check(f.begin(344,4,Skill.LENS,c).value()==352);check(f.finish(352,4).value()==492);
        h.live=new Object();h.launch=354;check(f.completed(354).state()==State.REFUSED);
        System.out.println("PASS Gastly exact successful trace and two-charge Fold");
    }
}
