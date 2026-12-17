package origins.qa.lifecycle;

import java.util.OptionalInt;
import static origins.qa.lifecycle.ArrivalClassSnapshot.*;
import static origins.qa.lifecycle.ArrivalClassSnapshot.Realm.*;
import static origins.qa.lifecycle.ArrivalClassSnapshot.Window.*;

final class ArrivalClassSnapshotTest {
    static final OptionalInt NONE=OptionalInt.empty(), ZERO=OptionalInt.of(0), ONE=OptionalInt.of(1);
    static final Session SESSION=new Session("1".repeat(32),"2".repeat(32));
    static final Scope ARCH=new Scope(ARCHIVE_UNBOUND,ARCHIVE);
    static final Scope PROTECTED=new Scope(HOME_ARRIVAL_PROTECTED,ARTICUNO);
    static final Scope COURT=new Scope(HOME_CLASS_COURT,ARTICUNO);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),HANDLER=new Object();
    static final int TICK=20;
    static final long TIME=45;
    static final Feet A=new Feet(-89.5,76,-100.5), H=new Feet(-1175.5,116,-501.5);
    static void need(boolean ok,String why){ if(!ok) throw new AssertionError(why); }
    static Frame frame(Feet feet) { return new Frame(SERVER,WORLD,ACTOR,HANDLER,TICK,TIME,SESSION,feet,true); }
    static Scores scores(OptionalInt realm,OptionalInt protect) {
        return new Scores(realm,protect,NONE,NONE,NONE,NONE,ONE,ONE);
    }
    public static void main(String[] args) {
        var a=frame(A); var h=frame(H);
        var archive=sample(ARCH,TICK,a,scores(ZERO,ZERO),a).orElseThrow();
        need(archive.scores().role().isEmpty() && archive.scores().classHome().isEmpty(),"missing scores were created/coerced");
        need(sample(ARCH,TICK,a,scores(NONE,ZERO),a).isEmpty(),"missing tag defaulted to zero");
        need(sample(ARCH,TICK,a,scores(ZERO,NONE),a).isEmpty(),"missing protection defaulted to zero");
        need(sample(ARCH,TICK,a,scores(ONE,ZERO),a).isEmpty(),"bound player admitted to unbound window");
        need(sample(ARCH,TICK,h,scores(ZERO,ZERO),h).isEmpty(),"Archive checked only profile");
        need(sample(ARCH,TICK,a,scores(ZERO,ONE),a).isEmpty(),"player protection unexpected at Archive");
        need(sample(ARCH,TICK+1,a,scores(ZERO,ZERO),a).isEmpty(),"stale caller tick accepted");
        for(var moved:new Frame[]{
            new Frame(new Object(),WORLD,ACTOR,HANDLER,TICK,TIME,SESSION,A,true),
            new Frame(SERVER,new Object(),ACTOR,HANDLER,TICK,TIME,SESSION,A,true),
            new Frame(SERVER,WORLD,new Object(),HANDLER,TICK,TIME,SESSION,A,true),
            new Frame(SERVER,WORLD,ACTOR,new Object(),TICK,TIME,SESSION,A,true),
            new Frame(SERVER,WORLD,ACTOR,HANDLER,TICK+1,TIME,SESSION,A,true),
            new Frame(SERVER,WORLD,ACTOR,HANDLER,TICK,TIME+1,SESSION,A,true),
            new Frame(SERVER,WORLD,ACTOR,HANDLER,TICK,TIME,SESSION,new Feet(A.x()+.001,A.y(),A.z()),true),
            new Frame(SERVER,WORLD,ACTOR,HANDLER,TICK,TIME,SESSION,A,false),
            new Frame(SERVER,WORLD,ACTOR,HANDLER,TICK,TIME,null,A,true),
            new Frame(SERVER,WORLD,ACTOR,HANDLER,TICK,TIME,new Session("1".repeat(32),"3".repeat(32)),A,true)})
            need(sample(ARCH,TICK,a,scores(ZERO,ZERO),moved).isEmpty(),"pre/post identity changed");
        need(sample(PROTECTED,TICK,h,scores(ONE,OptionalInt.of(80)),h).isPresent(),"real scoped state shape");
        need(sample(PROTECTED,TICK,h,scores(ONE,OptionalInt.of(81)),h).isEmpty(),"invalid protection range");
        need(sample(PROTECTED,TICK,h,scores(ONE,ZERO),h).isEmpty(),"expired protection mislabeled");
        need(sample(COURT,TICK,h,scores(ONE,ZERO),h).orElseThrow().scores().role().isEmpty(),"early undefined role rewritten");
        var role=new Scores(ONE,ZERO,ONE,OptionalInt.of(5),ONE,ONE,ONE,ONE);
        need(sample(COURT,TICK,h,role,h).orElseThrow().scores().role().getAsInt()==5,"known role lost");
        need(sample(COURT,TICK,h,new Scores(ONE,ZERO,OptionalInt.of(2),role.role(),ONE,ONE,ONE,ONE),h).isEmpty(),"cross-home profile accepted");
        need(sample(COURT,TICK,h,new Scores(ONE,ZERO,ONE,role.role(),ONE,ONE,ONE,ZERO),h).isEmpty(),"disabled class gate accepted");
        need(sample(COURT,TICK,h,new Scores(ONE,ZERO,ONE,role.role(),ONE,ONE,ZERO,ONE),h).isEmpty(),"disabled arrival gate accepted");
        need(sample(COURT,TICK,h,new Scores(ONE,ZERO,ONE,OptionalInt.of(7),ONE,ONE,ONE,ONE),h).isEmpty(),"malformed role accepted");
        need(sample(new Scope(HOME_CLASS_COURT,ZAPDOS),TICK,h,role,h).isEmpty(),"wrong realm accepted");
        var far=frame(new Feet(H.x()+40,H.y(),H.z()));
        need(sample(COURT,TICK,far,role,far).isEmpty(),"class observer read off court");
        try { new Session("full-name","not-a-session"); throw new AssertionError("accepted identifiable strings"); }
        catch(IllegalArgumentException expected) {}
        System.out.println("PASS: three exact windows, missing score semantics, disabled gates/cross-home/unsafe range and 10 mutation/authority controls; no stage result");
    }
}
