package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.SandileDuneMark.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class SandileDuneMarkTest{
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var id=UUID.randomUUID();var s=new Object();var w=new Object();
        var p=new Object();var se=new Object();var party=new Object();var pk=new Object();var bond=new Object();var life=new Object();
        var room=new Object();var mob=new Object();
        class H implements Host{
            V me=new V(0,64,2),face=new V(1,0,0);Object body=mob;Impact impact=Impact.ACTUAL_HIT;Attack last;
            public Scope scope(UUID a,int t){return new Scope(new Read(s,w,p,se,party,pk,t,u,u,u,pid,"cobblemon:sandile",
                true,true,true,true),PlayerClass.ROGUE,true,bond,life,room,me,me);}
            public Enemy exactAim(Scope s,int t){return new Enemy(id,body,room,new V(0,64,0),face,true,true);}
            public Impact executeExactOnce(Attack x){last=x;return impact;}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).finish(0,0).state()==State.OFF);
        check(a.begin(0,0).value()==5);check(a.finish(5,0).value()==105&&h.last.percentB()==120);
        h.me=new V(0,64,-2);check(a.begin(85,1).value()==90);
        h.impact=Impact.REFUSED;check(a.finish(90,1).state()==State.REFUSED);
        h.impact=Impact.ACTUAL_HIT;check(a.begin(90,2).value()==95);check(a.finish(95,2).value()==155);
        check(a.finish(95,2).state()==State.REFUSED);
        h.me=new V(-2,64,0);check(a.begin(175,3).value()==180);check(a.finish(180,3).value()==120);
        var b=candidateOnly(true,roots,s,u,h,cat);
        h.me=new V(0,64,2);check(b.begin(0,0).value()==5);check(b.finish(5,0).state()==State.MARKED);
        h.me=new V(0,64,-2);h.body=new Object();
        check(b.begin(85,1).value()==90);check(b.finish(90,1).value()==120);
        var c=candidateOnly(true,roots,s,u,h,cat);
        check(c.begin(0,0).value()==5);check(c.finish(5,0).state()==State.MARKED);
        h.me=new V(0,64,2);check(c.begin(100,1).value()==105);check(c.finish(105,1).value()==120);
        System.out.println("PASS Sandile exact target opposite flank and once-only Dune Mark");
    }
}
