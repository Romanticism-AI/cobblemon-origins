package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.RowletOvergrow.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class RowletOvergrowTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var u=UUID.randomUUID();var pid=UUID.randomUUID();var id=UUID.randomUUID();var s=new Object();var w=new Object();var p=new Object();
        var session=new Object();var party=new Object();var pk=new Object();var bond=new Object();var life=new Object();var room=new Object();
        class H implements Host{
            int health=45,pct;boolean hostile=true,hit=true;Impact impact=Impact.ACTUAL_DIRECT_HIT;
            Object body=new Object();UUID cast=UUID.randomUUID(),event=UUID.randomUUID();
            public Scope scope(UUID a,int t){return new Scope(new Read(s,w,p,session,party,pk,t,u,u,u,pid,"cobblemon:rowlet",
                 true,true,true,true),PlayerClass.HUNTER,true,bond,life,room,new V(0,64,0),health,100);}
            public Enemy first(Scope a,int t){return new Enemy(id,body,room,new V(13,64,0),true,true,hostile);}
            public BowHit exactBowHit(Scope a,int t){return new BowHit(cast,event,p,first(a,t),t,hit);}
            public Impact leafDartOnce(Shot shot){pct=shot.percentB();return impact;}
            void fresh(){cast=UUID.randomUUID();event=UUID.randomUUID();}
        }
        var h=new H();var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);
        var a=candidateOnly(true,roots,s,u,h,cat);
        check(candidateOnly(false,null,null,null,null,null).bowHit(0).state()==State.OFF);
        check(a.bowHit(0).state()==State.REFUSED);h.health=44;h.hostile=false;check(a.bowHit(0).state()==State.REFUSED);
        h.hostile=true;check(a.bowHit(0).state()==State.TRACKED);h.event=UUID.randomUUID();check(a.bowHit(1).state()==State.REFUSED);
        h.fresh();h.hit=false;check(a.bowHit(1).state()==State.REFUSED);
        h.hit=true;check(a.bowHit(1).value()==121);
        check(a.begin(1,0).value()==6);h.impact=Impact.REFUSED;check(a.finish(6,0).state()==State.REFUSED);
        h.impact=Impact.ACTUAL_DIRECT_HIT;check(a.begin(6,1).value()==11);check(a.finish(11,1).value()==137);
        check(a.finish(11,1).state()==State.REFUSED);check(a.begin(91,2).value()==96);check(a.finish(96,2).value()==112);
        h.fresh();check(a.bowHit(240).state()==State.REFUSED);check(a.bowHit(241).state()==State.TRACKED);
        h.fresh();check(a.bowHit(242).value()==362);
        check(a.begin(357,3).value()==362);check(a.finish(362,3).value()==112);
        System.out.println("PASS Rowlet exact low-life distinct bow hits and timed Leaf Dart");
    }
}
