package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.StarlyFlockRhythm.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class StarlyFlockRhythmTest {
    static final UUID OWNER=new UUID(27,1),PET_ID=new UUID(27,2),FOE_ID=new UUID(27,3);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),FOE=new Object(),ROOM=new Object(),LIFE_OBJ=new Object(),REV=new Object(),BOND=new Object(),RAY=new Object();
    static final V FEET=new V(0,65,0),EYE=new V(0,66,0);
    static Ranger hunter(int tick,V feet,PlayerClass role,Object bond){
        return new Ranger(new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,
            "cobblemon:starly",true,true,true,true),role,Affinity.FLYING,PET_ID,bond,LIFE_OBJ,REV,ROOM,
            feet,new V(feet.x(),66,feet.z()),true,true);
    }
    static Gust g(int id,int tick,double distance,boolean manual,boolean hostile){
        return new Gust(new UUID(270,id),new Object(),ACTOR,FOE,FOE_ID,ROOM,tick,new V(0,66,distance),manual,true,hostile);
    }
    static class Fixture implements Host {
        Frame a,b;int reads,calls;boolean clear=true,uncertain;Commit result=Commit.APPLIED_ON_SHOT;
        void set(int tick,V feet,Gust g){a=new Frame(hunter(tick,feet,PlayerClass.HUNTER,BOND),g);b=a;reads=0;}
        public Frame current(UUID owner,int tick,Step step){eq(OWNER,owner);return reads++==0?a:b;}
        public Ray firstContact(Frame f,int tick){
            return new Ray(RAY,f.gust().action(),ACTOR,FOE,ROOM,f.actor().eye(),f.gust().impact(),tick,true,clear,true);
        }
        public Commit commitRhythmOnce(Plan p){
            if(p.exact()!=b||p.trace().evaluator()!=RAY||!OWNER.equals(p.owner()))throw new AssertionError();
            calls++;
            if(uncertain)throw new IllegalStateException();
            return result;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void status(Status a,Result b){eq(a,b.status());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var source=Path.of(args[1]);var h=new Fixture();
        status(Status.OFF,StarlyFlockRhythm.candidateOnly(false,null,null,null,null,null).check(0,0,Step.START));
        try{StarlyFlockRhythm.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var s=StarlyFlockRhythm.candidateOnly(true,roots,SERVER,OWNER,h,source);
        h.set(0,FEET,null);h.a=new Frame(hunter(0,FEET,PlayerClass.WARRIOR,BOND),null);status(Status.STALE,s.check(0,0,Step.START));
        h.set(1,FEET,null);status(Status.WINDUP,s.check(1,1,Step.START));
        h.set(7,FEET,null);status(Status.NOT_READY,s.check(2,7,Step.FINISH));
        h.set(8,FEET,null);eq(new Result(Status.ARMED,new Stance(3,FEET,108)),s.check(3,8,Step.FINISH));
        h.set(9,new V(1.5,65,0),null);status(Status.CURRENT,s.check(4,9,Step.TRACK));
        h.set(10,FEET,g(1,10,7.999,true,true));status(Status.BASE,s.check(5,10,Step.GUST));
        h.set(11,FEET,g(2,11,8,false,true));status(Status.BASE,s.check(6,11,Step.GUST));
        h.set(12,FEET,g(3,12,8,true,false));status(Status.BASE,s.check(7,12,Step.GUST));
        h.set(13,FEET,g(4,13,14.001,true,true));status(Status.BASE,s.check(8,13,Step.GUST));
        var q=g(5,14,8,true,true);h.set(14,FEET,q);h.clear=false;status(Status.STALE,s.check(9,14,Step.GUST));h.clear=true;
        h.set(14,FEET,q);status(Status.REPLAY,s.check(10,14,Step.GUST));
        h.set(15,FEET,g(6,15,8,true,true));status(Status.QUALIFIED,s.check(11,15,Step.GUST));
        status(Status.NO_STANCE,s.check(12,16,Step.TRACK));eq(1,h.calls);
        h.set(247,FEET,null);status(Status.NOT_READY,s.check(13,247,Step.START));
        h.set(248,FEET,null);status(Status.WINDUP,s.check(14,248,Step.START));
        h.set(255,FEET,null);status(Status.ARMED,s.check(15,255,Step.FINISH));
        h.set(256,new V(1.501,65,0),null);status(Status.NO_STANCE,s.check(16,256,Step.TRACK));
        h.set(257,FEET,g(7,257,8,true,true));status(Status.NO_STANCE,s.check(17,257,Step.GUST));
        h.set(495,FEET,null);status(Status.WINDUP,s.check(18,495,Step.START));
        h.set(502,FEET,null);status(Status.ARMED,s.check(19,502,Step.FINISH));
        h.set(503,FEET,g(8,503,14,true,true));h.result=Commit.MISS;status(Status.MISS,s.check(20,503,Step.GUST));
        status(Status.NO_STANCE,s.check(21,504,Step.TRACK));eq(2,h.calls);
        h.set(742,FEET,null);status(Status.WINDUP,s.check(22,742,Step.START));
        h.set(749,FEET,null);status(Status.ARMED,s.check(23,749,Step.FINISH));
        h.set(849,FEET,null);status(Status.NO_STANCE,s.check(24,849,Step.TRACK));
        h.set(989,FEET,null);status(Status.WINDUP,s.check(25,989,Step.START));
        h.set(996,FEET,null);status(Status.ARMED,s.check(26,996,Step.FINISH));
        h.set(997,FEET,g(9,997,8,true,true));h.uncertain=true;
        status(Status.UNKNOWN,s.check(27,997,Step.GUST));status(Status.OFF,s.check(28,998,Step.TRACK));
        System.out.println("PASS F027 exact Flock Rhythm movement radius, manual long Gust and one-use lifecycle");
    }
}
