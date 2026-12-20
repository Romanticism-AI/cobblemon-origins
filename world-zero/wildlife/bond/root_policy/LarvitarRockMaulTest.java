package origins.partybond.root;
import java.nio.file.Path;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.LarvitarRockMaul.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class LarvitarRockMaulTest {
    static final UUID OWNER=new UUID(76,1),PET_ID=new UUID(76,2),RAM_ID=new UUID(76,3),GEN=new UUID(76,4),OTHER=new UUID(76,5);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),ROOM=new Object(),LIFE=new Object(),REV=new Object(),BOND=new Object(),STACK=new Object(),EVAL=new Object();
    static final V FEET=new V(0,65,0),EYE=new V(0,66,0);
    static final Weapon REAL=new Weapon(RAM,RAM_ID,GEN,OWNER,STACK,true);
    static Warrior w(int tick,Weapon gear,PlayerClass role){
        return new Warrior(new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,
            "cobblemon:larvitar",true,true,true,true),role,Affinity.ROCK,PET_ID,BOND,LIFE,REV,ROOM,FEET,EYE,0,1,true,true,true,gear);
    }
    static Rival r(int i,double degrees,double distance,boolean hostile){
        var angle=Math.toRadians(degrees);
        return new Rival(new UUID(760,i),new Object(),ROOM,new V(Math.sin(angle)*distance,66,Math.cos(angle)*distance),
            true,hostile,true,true);
    }
    static class Fixture implements Host {
        Frame a,b;int reads,barriers,swings;boolean unknown,shifted;double motion=.5;Swing last;
        void set(int tick,Weapon w,boolean wedge,List<Rival> t){
            a=new Frame(w(tick,w,PlayerClass.WARRIOR),wedge,1000,true,t);b=a;reads=0;
        }
        public Frame current(UUID owner,int tick,Step step){eq(OWNER,owner);return reads++==0?a:b;}
        public Pose nativeMotionSince(Frame f,long cast,int from,int tick){
            return new Pose(EVAL,ACTOR,LIFE,ROOM,cast,from,tick,motion+(shifted&&reads>1?.001:0),true,false);
        }
        public Commit barrierOnce(Barrier x){
            if(x.exact()!=b||x.hpUnits()!=300||x.until()!=b.warrior().root().tick()+60)throw new AssertionError();
            barriers++;return Commit.APPLIED;
        }
        public Commit maulOnce(Swing x){
            if(x.exact()!=b||!OWNER.equals(x.owner()))throw new AssertionError();
            last=x;swings++;if(unknown)throw new IllegalStateException();
            return Commit.APPLIED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(State a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var path=Path.of(args[1]);var h=new Fixture();
        state(State.OFF,LarvitarRockMaul.candidateOnly(false,null,null,null,null,null).act(0,0,Step.MAUL_AIM));
        try{LarvitarRockMaul.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var x=LarvitarRockMaul.candidateOnly(true,roots,SERVER,OWNER,h,path);
        var forward=r(1,0,3.5,true);var wide=r(2,49.99,2.84,true);var inside=r(3,0,2.85,true);
        var beyond=r(4,50.001,2.5,true);var far=r(5,0,2.8501,true);var pvp=r(6,0,2,false);
        var list=List.of(forward,wide,inside,beyond,far,pvp,wide);
        h.set(0,REAL,true,list);state(State.STALE,x.act(0,0,Step.MAUL_AIM)); // no Grit for wedge
        h.set(1,null,false,list);state(State.WINDUP,x.act(1,1,Step.BRACE_AIM));
        h.set(14,null,false,list);h.motion=.501;state(State.STALE,x.act(2,14,Step.BRACE_FINISH));eq(0,h.barriers);
        h.set(15,null,false,list);state(State.WINDUP,x.act(3,15,Step.BRACE_AIM));
        h.set(27,null,false,list);state(State.NOT_READY,x.act(4,27,Step.BRACE_FINISH));
        h.set(28,null,false,list);h.motion=.5;eq(new Result(State.BRACED,true,null,0,0),x.act(5,28,Step.BRACE_FINISH));eq(1,h.barriers);
        h.set(29,new Weapon(RAM,RAM_ID,GEN,OTHER,STACK,true),true,list);state(State.STALE,x.act(6,29,Step.MAUL_AIM));
        h.set(30,REAL,true,list);state(State.WINDUP,x.act(7,30,Step.MAUL_AIM));
        h.set(41,new Weapon(RAM,RAM_ID,OTHER,OWNER,STACK,true),true,list);state(State.STALE,x.act(8,41,Step.MAUL_FINISH));eq(0,h.swings);
        h.set(42,REAL,true,list);state(State.WINDUP,x.act(9,42,Step.MAUL_AIM));
        h.set(53,REAL,true,list);eq(new Result(State.MAULED,false,Shape.WEDGE,2,57),x.act(10,53,Step.MAUL_FINISH));
        eq(true,h.last.grit());eq(57,h.last.recoveryUntil());eq(true,h.last.targets().contains(wide));eq(false,h.last.targets().contains(forward));
        state(State.REPLAY,x.act(10,53,Step.MAUL_FINISH));
        h.set(188,null,false,list);state(State.WINDUP,x.act(11,188,Step.BRACE_AIM));
        h.set(201,null,false,list);state(State.BRACED,x.act(12,201,Step.BRACE_FINISH));
        h.set(330,REAL,true,list);state(State.WINDUP,x.act(13,330,Step.MAUL_AIM));
        h.set(341,REAL,true,list);state(State.STALE,x.act(14,341,Step.MAUL_FINISH)); // grit expires exactly at due
        h.set(342,REAL,false,list);state(State.WINDUP,x.act(15,342,Step.MAUL_AIM));
        h.set(353,REAL,false,list);eq(new Result(State.MAULED,false,Shape.BASE,3,353),x.act(16,353,Step.MAUL_FINISH));
        eq(false,h.last.grit());eq(false,h.last.targets().contains(wide));eq(true,h.last.targets().contains(forward));eq(2,h.swings);
        h.set(361,null,false,list);state(State.WINDUP,x.act(17,361,Step.BRACE_AIM));
        h.set(374,null,false,list);h.shifted=true;state(State.STALE,x.act(18,374,Step.BRACE_FINISH));h.shifted=false;eq(2,h.barriers);
        h.set(513,null,false,list);state(State.WINDUP,x.act(19,513,Step.MAUL_AIM));
        h.set(524,null,false,list);h.unknown=true;state(State.UNKNOWN,x.act(20,524,Step.MAUL_FINISH));
        state(State.OFF,x.act(21,525,Step.MAUL_AIM));
        System.out.println("PASS F076 intentional Dirt Brace, genuine one-use Grit and Strata Ram cone tradeoff");
    }
}
