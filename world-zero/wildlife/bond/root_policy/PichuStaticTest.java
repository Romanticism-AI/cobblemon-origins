package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PichuStatic.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class PichuStaticTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pkid=UUID.randomUUID();var mid=UUID.randomUUID();
        var s=new Object();var w=new Object();var p=new Object();var session=new Object();var party=new Object();var pk=new Object();
        var bond=new Object();var life=new Object();var room=new Object();var e=new Object();
        class H implements Host {
            Object body=e,fight=room;V aim=new V(1,0,0);Impact impact=Impact.ACTUAL_DIRECT_HIT;boolean permit=true;
            public Scope scope(UUID u0,int t){return new Scope(new Read(s,w,p,session,party,pk,t,u,u,u,pkid,"cobblemon:pichu",
                true,true,true,true),PlayerClass.MAGE,true,bond,life,fight,new V(0,64,0),aim);}
            public Enemy first(Scope s,int t){return new Enemy(mid,body,fight,new V(12,64,0),true,true);}
            public Impact sparkOnce(Shot shot){check(shot.percentB()==102);return impact;}
            public boolean shortoutOnce(Cone c){check(c.reach()==8&&c.fullAngle()==65);return permit;}
        }
        var h=new H();var r=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,r,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).finish(0,0).state()==State.OFF);
        check(a.begin(0,0,Skill.SPARK).value()==4);h.body=new Object();check(a.finish(4,0).state()==State.REFUSED);
        check(a.begin(4,1,Skill.SPARK).value()==8);h.impact=Impact.MISS;check(a.finish(8,1).state()==State.MISS);
        check(a.begin(87,2,Skill.SPARK).state()==State.REFUSED);
        h.impact=Impact.ACTUAL_DIRECT_HIT;check(a.begin(88,2,Skill.SPARK).value()==92);check(a.finish(92,2).value()==1);
        check(a.finish(92,2).state()==State.REFUSED);
        check(a.begin(172,3,Skill.SPARK).value()==176);check(a.finish(176,3).value()==2);
        check(a.begin(176,4,Skill.SHORTOUT).value()==184);h.permit=false;check(a.finish(184,4).state()==State.REFUSED);
        h.permit=true;check(a.begin(184,5,Skill.SHORTOUT).value()==192);check(a.finish(192,5).value()==149);
        check(a.begin(452,6,Skill.SHORTOUT).value()==460);check(a.finish(460,6).value()==105);
        var b=candidateOnly(true,r,s,u,h,cat);
        check(b.begin(0,0,Skill.SPARK).value()==4);check(b.finish(4,0).value()==1);
        check(b.begin(156,1,Skill.SHORTOUT).value()==164);check(b.finish(164,1).value()==105);
        check(b.begin(164,2,Skill.SPARK).value()==168);check(b.finish(168,2).value()==1);
        h.fight=null;check(b.begin(169,3,Skill.SHORTOUT).state()==State.REFUSED);
        System.out.println("PASS Pichu actual Spark hits and once-only bounded Static discharge");
    }
}
