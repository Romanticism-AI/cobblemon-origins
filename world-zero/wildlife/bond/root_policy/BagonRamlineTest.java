package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.BagonRamline.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class BagonRamlineTest {
    static final UUID OWNER=new UUID(64,1),PET_ID=new UUID(64,2),FOE_ID=new UUID(64,3),ITEM=new UUID(64,4),GEN=new UUID(64,5),
        OTHER=new UUID(64,6);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),ROOM=new Object(),LIFE_OBJ=new Object(),REV=new Object(),BOND=new Object(),FOE=new Object(),
        TRACE=new Object(),STACK=new Object();
    static final V FEET=new V(0,65,0);
    static final Helm REAL=new Helm(HELM,ITEM,GEN,OWNER,STACK,true);
    static Warrior w(int tick,Helm g,V f,double x,double z,PlayerClass role){
        return new Warrior(new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,
            "cobblemon:bagon",true,true,true,true),role,true,PET_ID,BOND,REV,LIFE_OBJ,ROOM,f,x,z,true,true,true,g);
    }
    static class Fixture implements Host {
        Warrior a,b;int reads,writes;boolean unsafe,unknown;End e=End.HIT_FIRST;Plan last;
        void set(Warrior w){a=w;b=w;reads=0;}
        public Warrior current(UUID owner,int tick,Step phase){eq(OWNER,owner);return reads++==0?a:b;}
        public Sweep sweep3(Warrior w,V dst,int tick){
            double len=e==End.CLEAR_MISS?3:e==End.HIT_FIRST?2:1;
            var stop=new V(w.feet().x()+len*w.fx(),w.feet().y(),w.feet().z()+len*w.fz());
            var t=e==End.HIT_FIRST?new Target(FOE_ID,FOE,ROOM,stop,true,true,true):null;
            return new Sweep(TRACE,ACTOR,WORLD,ROOM,w.feet(),dst,stop,tick,len,e,t,true,!unsafe,true);
        }
        public Commit ramOnce(Plan p){
            if(p.exact()!=b||!OWNER.equals(p.owner()))throw new AssertionError();
            last=p;writes++;
            if(unknown)throw new IllegalStateException();
            return switch(e){case HIT_FIRST->Commit.HIT;case TERRAIN_BEFORE_TARGET->Commit.TERRAIN_COLLISION;case CLEAR_MISS->Commit.MISS;};
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void status(State a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception {
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var path=Path.of(args[1]);var h=new Fixture();
        status(State.OFF,BagonRamline.candidateOnly(false,null,null,null,null,null).update(0,0,Step.RAM_AIM));
        try{BagonRamline.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var x=BagonRamline.candidateOnly(true,roots,SERVER,OWNER,h,path);
        h.set(w(0,REAL,FEET,0,1,PlayerClass.MAGE));status(State.STALE,x.update(0,0,Step.STANCE_AIM));
        h.set(w(1,REAL,FEET,0,1,PlayerClass.WARRIOR));eq(new Result(State.WINDUP,4,0,0),x.update(1,1,Step.STANCE_AIM));
        h.set(w(4,REAL,FEET,0,1,PlayerClass.WARRIOR));eq(new Result(State.STANCE,-1,0,15),x.update(2,4,Step.STANCE_FINISH));
        h.set(w(5,REAL,FEET,0,1,PlayerClass.WARRIOR));status(State.WINDUP,x.update(3,5,Step.RAM_AIM));
        h.set(w(14,REAL,FEET,0,1,PlayerClass.WARRIOR));eq(new Result(State.HIT,-1,25,12),x.update(4,14,Step.RAM_FINISH));
        eq(true,h.last.usedStance());eq(false,h.last.collisionHelmEligible());eq(1,h.writes);
        h.set(w(15,REAL,FEET,1,0,PlayerClass.WARRIOR));eq(new Result(State.TRACKED,-1,25,12),x.update(5,15,Step.TRACK));
        status(State.NOT_READY,x.update(6,15,Step.STANCE_AIM)); // rotation did not escape recovery
        h.set(w(54,REAL,FEET,0,1,PlayerClass.WARRIOR));eq(new Result(State.TRACKED,-1,25,0),x.update(7,54,Step.TRACK));
        h.set(w(164,REAL,FEET,0,1,PlayerClass.WARRIOR));status(State.WINDUP,x.update(8,164,Step.STANCE_AIM));
        h.set(w(167,REAL,FEET,0,1,PlayerClass.WARRIOR));status(State.STANCE,x.update(9,167,Step.STANCE_FINISH));
        h.set(w(168,REAL,new V(1.001,65,0),0,1,PlayerClass.WARRIOR));eq(new Result(State.TRACKED,-1,25,0),x.update(10,168,Step.TRACK));
        h.set(w(213,REAL,FEET,0,1,PlayerClass.WARRIOR));status(State.NOT_READY,x.update(11,213,Step.RAM_AIM));
        h.set(w(214,REAL,FEET,0,1,PlayerClass.WARRIOR));status(State.WINDUP,x.update(12,214,Step.RAM_AIM));
        h.set(w(223,REAL,FEET,0,1,PlayerClass.WARRIOR));h.e=End.TERRAIN_BEFORE_TARGET;
        eq(new Result(State.COLLIDED,-1,231,0),x.update(13,223,Step.RAM_FINISH));eq(true,h.last.collisionHelmEligible());
        h.set(w(423,REAL,FEET,0,1,PlayerClass.WARRIOR));status(State.WINDUP,x.update(14,423,Step.RAM_AIM));
        var replaced=new Helm(HELM,ITEM,OTHER,OWNER,STACK,true);
        h.set(w(432,replaced,FEET,0,1,PlayerClass.WARRIOR));eq(new Result(State.COLLIDED,-1,443,0),x.update(15,432,Step.RAM_FINISH));
        eq(false,h.last.collisionHelmEligible());eq(3,h.writes);
        h.set(w(632,REAL,FEET,0,1,PlayerClass.WARRIOR));status(State.WINDUP,x.update(16,632,Step.RAM_AIM));
        h.set(w(641,REAL,FEET,0,1,PlayerClass.WARRIOR));h.unsafe=true;status(State.STALE,x.update(17,641,Step.RAM_FINISH));h.unsafe=false;
        eq(3,h.writes);
        h.set(w(642,REAL,FEET,0,1,PlayerClass.WARRIOR));status(State.WINDUP,x.update(18,642,Step.RAM_AIM));
        h.set(w(651,REAL,FEET,0,1,PlayerClass.WARRIOR));h.e=End.CLEAR_MISS;
        eq(new Result(State.MISS,-1,662,0),x.update(19,651,Step.RAM_FINISH));eq(false,h.last.collisionHelmEligible());
        status(State.REPLAY,x.update(19,651,Step.RAM_FINISH));
        h.set(w(851,REAL,FEET,0,1,PlayerClass.WARRIOR));status(State.WINDUP,x.update(20,851,Step.RAM_AIM));
        h.set(w(860,REAL,FEET,0,1,PlayerClass.WARRIOR));h.unknown=true;status(State.UNKNOWN,x.update(21,860,Step.RAM_FINISH));
        status(State.OFF,x.update(22,861,Step.TRACK));eq(5,h.writes);
        System.out.println("PASS F064 safe Ramline trajectory, no recovery cancel, collision-only Helm sidegrade");
    }
}
