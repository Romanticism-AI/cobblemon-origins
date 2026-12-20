package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.BuizelTidePursuit.*;
import static origins.partybond.root.PidgeyKeenEye.V;

public final class BuizelTidePursuitTest {
    static final UUID OWNER=new UUID(9,1),PET_ID=new UUID(9,2),FOE_ID=new UUID(9,3),OTHER=new UUID(9,4);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),BOND=new Object(),REV=new Object(),ROOM=new Object(),FOE=new Object(),GEOM=new Object(),CHANGED=new Object();
    static final V START=new V(0,65,0);
    static Target target(double x,double y,double z,boolean visible){
        return new Target(FOE_ID,FOE,ROOM,new V(x,y,z),.4,true,true,visible);
    }
    static Frame frame(int tick,Target t,UUID owner,boolean wet,PlayerClass role){
        return new Frame(new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,owner,PET_ID,
            "cobblemon:buizel",true,true,true,true),role,true,PET_ID,BOND,ROOM,REV,START,.3,1.8,true,wet,t);
    }
    static final class Ground implements Host {
        Frame a,b,c;int reads,commits;boolean wall,stale,dirty,unloaded,dryStart,wetGap,refuse,uncertain;
        Trace last;
        void set(Frame f){a=f;b=f;c=f;reads=0;}
        public Frame current(UUID owner,int tick){eq(OWNER,owner);return ++reads==1?a:reads==2?b:c;}
        public Sample sweptAttestation(Frame f,Segment s){
            var to=s.to();var from=s.from();
            if(from.distance2(to)>.2500001*.2500001||to.y()!=65||from.y()!=65)throw new AssertionError("unsafe sampler");
            double travel=Math.hypot(to.x(),to.z());
            boolean wallBetween=wall&&Math.hypot(from.x(),from.z())<=1.14&&travel>=1.14;
            boolean watery=!dryStart&&(travel<=2||(wetGap&&travel>3));
            return new Sample(stale&&reads==2?CHANGED:GEOM,watery?Surface.WADING_WATER:Surface.DRY,
                !unloaded,true,true,true,!wallBetween,true,!dirty);
        }
        public Commit stepOnce(Frame now,Trace p){
            if(now!=c||p.segments().isEmpty()||p.samples().size()!=p.segments().size())throw new AssertionError();
            eq(START,p.segments().getFirst().from());eq(p.destination(),p.segments().getLast().to());
            commits++;last=p;
            if(uncertain)throw new IllegalStateException("commit uncertain");
            return refuse?Commit.REFUSED:Commit.MOVED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var source=Path.of(args[1]);
        var ground=new Ground();var rules=new Rules(.5,4,10,1,45);
        eq(Outcome.OFF,BuizelTidePursuit.candidateOnly(false,null,null,null,null,null,null).cast(0,0));
        try{BuizelTidePursuit.candidateOnly(true,roots,SERVER,OWNER,rules,ground,Path.of(args[0]));
            throw new AssertionError("wrong source");}catch(java.io.IOException expected){}
        var b=BuizelTidePursuit.candidateOnly(true,roots,SERVER,OWNER,rules,ground,source);
        Target hostile=target(4,65,4,true);
        ground.set(frame(0,hostile,OWNER,false,PlayerClass.WARRIOR));eq(Outcome.REFUSED,b.cast(0,0));
        ground.set(frame(1,hostile,OTHER,true,PlayerClass.WARRIOR));eq(Outcome.REFUSED,b.cast(1,1));
        ground.set(frame(2,hostile,OWNER,true,PlayerClass.HUNTER));eq(Outcome.REFUSED,b.cast(2,2));
        ground.set(frame(3,target(4,65,4,false),OWNER,true,PlayerClass.WARRIOR));eq(Outcome.REFUSED,b.cast(3,3));
        ground.set(frame(4,target(4,65.501,4,true),OWNER,true,PlayerClass.WARRIOR));eq(Outcome.REFUSED,b.cast(4,4));
        ground.set(frame(5,target(.3,65,.3,true),OWNER,true,PlayerClass.WARRIOR));eq(Outcome.BLOCKED,b.cast(5,5));
        ground.set(frame(6,hostile,OWNER,true,PlayerClass.WARRIOR));ground.wall=true;eq(Outcome.BLOCKED,b.cast(6,6));
        ground.wall=false;ground.unloaded=true;
        ground.set(frame(7,hostile,OWNER,true,PlayerClass.WARRIOR));eq(Outcome.BLOCKED,b.cast(7,7));
        ground.unloaded=false;ground.dryStart=true;
        ground.set(frame(8,hostile,OWNER,true,PlayerClass.WARRIOR));eq(Outcome.BLOCKED,b.cast(8,8));
        ground.dryStart=false;ground.wetGap=true;
        ground.set(frame(9,hostile,OWNER,true,PlayerClass.WARRIOR));eq(Outcome.BLOCKED,b.cast(9,9));
        ground.wetGap=false;ground.stale=true;
        ground.set(frame(10,hostile,OWNER,true,PlayerClass.WARRIOR));eq(Outcome.STALE,b.cast(10,10));
        ground.stale=false;
        ground.set(frame(11,hostile,OWNER,true,PlayerClass.WARRIOR));
        ground.c=frame(11,target(4,65,4.1,true),OWNER,true,PlayerClass.WARRIOR);
        eq(Outcome.STALE,b.cast(11,11));eq(0,ground.commits);
        ground.set(frame(12,hostile,OWNER,true,PlayerClass.WARRIOR));ground.refuse=true;
        eq(Outcome.BLOCKED,b.cast(12,12));eq(Outcome.REPLAY,b.cast(12,12));eq(1,ground.commits);
        ground.refuse=false;
        ground.set(frame(13,hostile,OWNER,true,PlayerClass.WARRIOR));eq(Outcome.MOVED,b.cast(13,13));
        if(ground.last.destination().distance2(hostile.feet())<3.9||ground.last.destination().distance2(START)>16)
            throw new AssertionError("overshoot or overlap");
        eq(Surface.WADING_WATER,ground.last.samples().getFirst().surface());
        eq(Surface.DRY,ground.last.samples().getLast().surface());
        ground.set(frame(57,hostile,OWNER,true,PlayerClass.WARRIOR));eq(Outcome.NOT_READY,b.cast(14,57));
        ground.set(frame(58,hostile,OWNER,true,PlayerClass.WARRIOR));ground.uncertain=true;
        eq(Outcome.UNKNOWN,b.cast(15,58));eq(Outcome.OFF,b.cast(16,59));eq(3,ground.commits);
        System.out.println("PASS F009 exact pursuit sweep, water corridor, obstruction and atomic movement plan");
    }
}
