package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.ZoruaFalseTrail.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class ZoruaFalseTrailTest {
    static final UUID OWNER=new UUID(31,1),PET_ID=new UUID(31,2);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),ROOM=new Object(),LIFE=new Object(),REV=new Object(),BOND=new Object(),GEO=new Object(),COLLIDER=new Object(),
        WRONG=new Object();
    static final V FEET=new V(0,65,0),EYE=new V(0,66,0),DECOY=new V(0,65,5.75);
    static Rogue rogue(int tick,Object bond,boolean rooted,PlayerClass role){
        return new Rogue(new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,"cobblemon:zorua",
            true,true,true,true),role,true,PET_ID,bond,REV,LIFE,ROOM,FEET,EYE,true,true,rooted);
    }
    static class Fixture implements Host {
        Frame a,b;int reads,sweeps,calls;boolean blocked,visible=true,stale,unknown,tooHigh;Sweep last;
        void set(int tick,V point,boolean rooted){a=new Frame(rogue(tick,BOND,rooted,PlayerClass.ROGUE),point);b=a;reads=0;sweeps=0;}
        public Frame current(UUID owner,int tick,Step step){eq(OWNER,owner);return reads++==0?a:b;}
        public Site sight(Rogue p,V at,int tick){return new Site(GEO,ACTOR,WORLD,ROOM,at,tick,true,true,visible);}
        public Sweep safeSweep(Rogue p,V to,int tick){
            return new Sweep(stale&&sweeps++>0?WRONG:COLLIDER,ACTOR,ROOM,FEET,to,tick,tooHigh?1.001:0,
                Math.sqrt(FEET.distance2(to)),true,!blocked,true,true,true,p.rooted());
        }
        public Commit moveExactlyOnce(Frame f,Image used,Sweep s){
            if(f!=b||!s.destination().equals(new V(0,65,4))||!used.point().equals(DECOY))throw new AssertionError();
            calls++;last=s;
            if(unknown)throw new IllegalStateException();
            return Commit.MOVED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(Status a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);var h=new Fixture();
        state(Status.OFF,ZoruaFalseTrail.candidateOnly(false,null,null,null,null,null).update(0,0,Step.TRACK));
        try{ZoruaFalseTrail.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var z=ZoruaFalseTrail.candidateOnly(true,roots,SERVER,OWNER,h,cat);
        h.set(0,DECOY,false);h.a=new Frame(rogue(0,BOND,false,PlayerClass.MAGE),DECOY);
        state(Status.STALE,z.update(0,0,Step.PLACE_AIM));
        h.set(1,new V(0,66,6.001),false);state(Status.INVALID,z.update(1,1,Step.PLACE_AIM));
        h.set(2,DECOY,false);state(Status.WINDUP,z.update(2,2,Step.PLACE_AIM));
        h.set(7,null,false);state(Status.NOT_READY,z.update(3,7,Step.PLACE_FINISH));
        h.set(8,null,false);eq(new Result(Status.PLACED,new Image(4,DECOY,108)),z.update(4,8,Step.PLACE_FINISH));
        h.set(9,null,true);state(Status.BLOCKED,z.update(5,9,Step.MOVE_AIM));eq(0,h.calls);
        h.set(10,null,false);h.tooHigh=true;state(Status.BLOCKED,z.update(6,10,Step.MOVE_AIM));h.tooHigh=false;
        h.set(11,null,false);h.stale=true;state(Status.BLOCKED,z.update(7,11,Step.MOVE_AIM));h.stale=false;
        h.set(12,null,false);state(Status.WINDUP,z.update(8,12,Step.MOVE_AIM));
        h.set(16,null,false);h.blocked=true;state(Status.BLOCKED,z.update(9,16,Step.MOVE_FINISH));h.blocked=false;
        h.set(17,null,false);state(Status.CURRENT,z.update(10,17,Step.TRACK));
        h.set(18,null,false);state(Status.WINDUP,z.update(11,18,Step.MOVE_AIM));
        h.set(22,null,false);state(Status.MOVED,z.update(12,22,Step.MOVE_FINISH));eq(1,h.calls);
        state(Status.REPLAY,z.update(12,22,Step.MOVE_FINISH));
        state(Status.EMPTY,z.update(13,23,Step.TRACK));
        h.set(187,DECOY,false);state(Status.NOT_READY,z.update(14,187,Step.PLACE_AIM));
        h.set(188,DECOY,false);state(Status.WINDUP,z.update(15,188,Step.PLACE_AIM));
        h.set(194,null,false);state(Status.PLACED,z.update(16,194,Step.PLACE_FINISH));
        h.set(195,null,false);state(Status.NOT_READY,z.update(17,195,Step.MOVE_AIM));
        h.set(196,null,false);h.visible=false;state(Status.STALE,z.update(18,196,Step.TRACK));h.visible=true;
        h.set(197,null,false);state(Status.EMPTY,z.update(19,197,Step.TRACK));
        h.set(374,DECOY,false);state(Status.WINDUP,z.update(20,374,Step.PLACE_AIM));
        h.set(380,null,false);state(Status.PLACED,z.update(21,380,Step.PLACE_FINISH));
        h.set(480,null,false);state(Status.EMPTY,z.update(22,480,Step.TRACK));
        h.set(560,DECOY,false);state(Status.WINDUP,z.update(23,560,Step.PLACE_AIM));
        h.set(566,null,false);state(Status.PLACED,z.update(24,566,Step.PLACE_FINISH));
        h.set(567,null,false);state(Status.WINDUP,z.update(25,567,Step.MOVE_AIM));
        h.set(571,null,false);h.unknown=true;state(Status.UNKNOWN,z.update(26,571,Step.MOVE_FINISH));
        state(Status.OFF,z.update(27,572,Step.TRACK));eq(2,h.calls);
        System.out.println("PASS F031 exact visual False Trail and safe one-use displacement");
    }
}
