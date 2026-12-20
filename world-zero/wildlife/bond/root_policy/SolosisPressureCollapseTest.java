package origins.partybond.root;
import java.nio.file.Path;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.SolosisPressureCollapse.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class SolosisPressureCollapseTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var id=UUID.randomUUID();var other=UUID.randomUUID();
        var s=new Object();var w=new Object();var p=new Object();var ses=new Object();var party=new Object();var pk=new Object();
        var bond=new Object();var life=new Object();var room=new Object();var enemy=new Object();var friend=new Object();var c=new V(12,64,0);
        class H implements Host{
            Object body=enemy;boolean permit=true,dup,point=true;Collapse last;
            public Scope scope(UUID a,int t){return new Scope(new Read(s,w,p,ses,party,pk,t,u,u,u,pid,"cobblemon:solosis",
                true,true,true,true),PlayerClass.MAGE,true,bond,life,room,new V(0,64,0));}
            public Enemy first(Scope a,int t){return new Enemy(id,body,room,new V(13,64,0),true,true);}
            public Impact psyshockOnce(Shot x){check(x.percentB()==100);return Impact.ACTUAL_DIRECT_HIT;}
            public boolean validPoint(Scope a,V v,int t){return point;}
            public List<Enemy> radius(Scope a,V v,int t){
                var primary=first(a,t);var second=new Enemy(other,friend,room,c,true,true);
                var outside=new Enemy(UUID.randomUUID(),new Object(),room,new V(16,64,0),true,true);
                return dup?List.of(primary,primary):List.of(primary,second,outside);
            }
            public boolean collapseOnce(Collapse a){if(permit)last=a;return permit;}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).finish(0,0).state()==State.OFF);
        check(a.begin(0,0,Skill.PSYSHOCK,null).value()==5);check(a.finish(5,0).value()==1);
        check(a.begin(85,1,Skill.PSYSHOCK,null).value()==90);check(a.finish(90,1).value()==2);
        check(a.begin(90,2,Skill.COLLAPSE,c).value()==99);h.dup=true;check(a.finish(99,2).state()==State.REFUSED);
        h.dup=false;h.permit=false;check(a.begin(99,3,Skill.COLLAPSE,c).value()==108);check(a.finish(108,3).state()==State.REFUSED);
        h.permit=true;check(a.begin(108,4,Skill.COLLAPSE,c).value()==117);check(a.finish(117,4).value()==1);
        check(h.last.exact().size()==2&&h.last.exact().getFirst().percentB()==165&&h.last.exact().getLast().percentB()==95);
        check(a.finish(117,4).state()==State.REFUSED);
        check(a.begin(417,5,Skill.COLLAPSE,c).value()==426);check(a.finish(426,5).value()==0);
        var b=candidateOnly(true,roots,s,u,h,cat);
        check(b.begin(0,0,Skill.PSYSHOCK,null).value()==5);check(b.finish(5,0).value()==1);
        h.body=new Object();
        check(b.begin(5,1,Skill.COLLAPSE,c).value()==14);check(b.finish(14,1).value()==0);
        check(h.last.exact().getFirst().percentB()==95);
        System.out.println("PASS Solosis individually owned exact Pressure and atomic Collapse consumption");
    }
}
