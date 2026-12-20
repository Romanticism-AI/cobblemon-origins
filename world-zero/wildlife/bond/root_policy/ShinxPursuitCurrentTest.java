package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.ShinxPursuitCurrent.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class ShinxPursuitCurrentTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var e=UUID.randomUUID();var s=new Object();var w=new Object();
        var p=new Object();var session=new Object();var party=new Object();var pk=new Object();var bond=new Object();
        var life=new Object();var room=new Object();var mob=new Object();
        class H implements Host{
            double here,there=5.5,net=2;boolean voluntary=true,los=true;long wrong;Object victim=mob;Impact impact=Impact.ACTUAL_HIT;
            public Scope scope(UUID u0,int t){return new Scope(new Read(s,w,p,session,party,pk,t,u,u,u,pid,
                "cobblemon:shinx",true,true,true,true),PlayerClass.ROGUE,true,bond,life,room,new V(here,64,0),new V(here,64,0));}
            public Enemy exactAim(Scope a,Skill k,int t){return new Enemy(e,victim,room,new V(there,64,0),los,true);}
            public Progress approach(Scope a,Enemy o,long seq,int from,int t){return new Progress(p,room,seq+wrong,e,from,t,voluntary,net);}
            public Impact executeExactOnce(Attack a){return impact;}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).finish(0,0).state()==State.OFF);
        check(a.begin(0,0,Skill.SIGNAL).value()==3);h.los=false;check(a.finish(3,0).state()==State.REFUSED);
        h.los=true;check(a.begin(3,1,Skill.SIGNAL).value()==6);check(a.finish(6,1).value()==126);
        h.here=2;check(a.begin(7,2,Skill.PURSUIT).value()==14);
        h.victim=new Object();check(a.finish(14,2).state()==State.REFUSED);h.victim=mob;
        check(a.begin(14,3,Skill.PURSUIT).value()==21);h.impact=Impact.REFUSED;check(a.finish(21,3).state()==State.REFUSED);
        h.impact=Impact.ACTUAL_HIT;check(a.begin(21,4,Skill.PURSUIT).value()==28);check(a.finish(28,4).value()==170);
        check(a.finish(28,4).state()==State.REFUSED);
        check(a.begin(328,5,Skill.PURSUIT).value()==335);check(a.finish(335,5).value()==145);
        var b=candidateOnly(true,roots,s,u,h,cat);
        h.here=0;check(b.begin(0,0,Skill.SIGNAL).value()==3);check(b.finish(3,0).value()==123);
        h.here=2;h.voluntary=false;check(b.begin(10,1,Skill.PURSUIT).value()==17);check(b.finish(17,1).value()==145);
        var c=candidateOnly(true,roots,s,u,h,cat);
        h.here=0;h.voluntary=true;check(c.begin(0,0,Skill.SIGNAL).value()==3);check(c.finish(3,0).value()==123);
        h.here=2;check(c.begin(77,1,Skill.PURSUIT).value()==84);check(c.finish(84,1).value()==145);
        System.out.println("PASS Shinx exact visible mark, voluntary net approach and bounded pursuit");
    }
}
