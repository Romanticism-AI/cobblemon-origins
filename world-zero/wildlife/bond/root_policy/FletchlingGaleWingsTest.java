package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.FletchlingGaleWings.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class FletchlingGaleWingsTest {
    static final UUID OWNER=new UUID(42,1),PET_ID=new UUID(42,2),FOE_ID=new UUID(42,3),OTHER=new UUID(42,4),
        ITEM=new UUID(42,5),GEN=new UUID(42,6);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),ROOM=new Object(),LIFE=new Object(),REV=new Object(),BOND=new Object(),FOE=new Object(),FOE2=new Object(),
        STACK=new Object(),RAY=new Object(),MOTION=new Object();
    static final V EYE=new V(0,66,0);
    static final Feet REAL=new Feet(ANKLETS,ITEM,GEN,OWNER,STACK,true);
    static Frame f(int tick,Feet shoes,double range,Object target,UUID which,boolean pve){
        var r=new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,"cobblemon:fletchling",
            true,true,true,true);
        return new Frame(new Hunter(r,PlayerClass.HUNTER,Affinity.FLYING,PET_ID,BOND,REV,LIFE,ROOM,EYE,true,true,shoes),
            new Victim(which,target,ROOM,new V(0,66,range),pve,true));
    }
    static Frame home(int tick,Feet shoes,double range){return f(tick,shoes,range,FOE,FOE_ID,true);}
    static class Fixture implements Host {
        Frame a,b;int reads,calls,offset=10;double dist=3;boolean forced,blocked,unknown;Plan last;
        void set(Frame f){a=f;b=f;reads=0;}
        public Frame current(UUID owner,int tick,Step step,Skill s){eq(OWNER,owner);return reads++==0?a:b;}
        public Ray inspect(Frame f,int tick){
            return new Ray(RAY,ACTOR,ROOM,f.target().actor(),EYE,f.target().hit(),tick,true,!blocked,true);
        }
        public Route voluntaryNativeRoute(Frame f,int earliest,int tick){
            return new Route(MOTION,ACTOR,LIFE,ROOM,Math.max(0,tick-offset),tick,tick,dist,true,true,forced);
        }
        public Commit attackOnce(Plan p){
            if(p.exact()!=b||!OWNER.equals(p.owner()))throw new AssertionError();calls++;last=p;
            if(unknown)throw new IllegalStateException();
            return Commit.HIT;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(State a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);var h=new Fixture();
        state(State.OFF,FletchlingGaleWings.candidateOnly(false,null,null,null,null,null).cast(0,0,Step.AIM,Skill.PECK));
        try{FletchlingGaleWings.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var x=FletchlingGaleWings.candidateOnly(true,roots,SERVER,OWNER,h,cat);
        h.set(f(0,REAL,11,FOE,FOE_ID,false));state(State.STALE,x.cast(0,0,Step.AIM,Skill.PECK));
        h.set(home(1,REAL,11.001));state(State.STALE,x.cast(1,1,Step.AIM,Skill.PECK));
        h.set(home(2,REAL,11));eq(new Result(State.WINDUP,6,null),x.cast(2,2,Step.AIM,Skill.PECK));
        h.set(home(5,REAL,11));state(State.NOT_READY,x.cast(3,5,Step.FIRE,Skill.PECK));
        h.set(home(6,REAL,11));h.dist=2.5;
        eq(new Result(State.HIT,-1,Tier.GALE_PECK),x.cast(4,6,Step.FIRE,Skill.PECK));eq(1,h.calls);
        state(State.REPLAY,x.cast(4,6,Step.FIRE,Skill.PECK));
        h.set(home(7,null,12));state(State.WINDUP,x.cast(5,7,Step.AIM,Skill.PASS));
        h.set(home(15,null,12));h.dist=2;h.offset=9;
        eq(new Result(State.HIT,-1,Tier.MATCHED_PASS),x.cast(6,15,Step.FIRE,Skill.PASS));
        h.set(home(105,REAL,11));state(State.NOT_READY,x.cast(7,105,Step.AIM,Skill.PECK));
        h.set(home(106,REAL,11));state(State.WINDUP,x.cast(8,106,Step.AIM,Skill.PECK));
        h.set(home(110,REAL,11));h.dist=3;eq(new Result(State.HIT,-1,Tier.BASE),x.cast(9,110,Step.FIRE,Skill.PECK)); // real Gale ICD
        h.set(home(210,null,11));state(State.WINDUP,x.cast(10,210,Step.AIM,Skill.PECK));
        h.set(home(214,null,11));h.forced=true;eq(new Result(State.HIT,-1,Tier.BASE),x.cast(11,214,Step.FIRE,Skill.PECK));h.forced=false;
        var wrong=new Feet(ANKLETS,ITEM,GEN,OTHER,STACK,true);
        h.set(home(314,wrong,11));state(State.WINDUP,x.cast(12,314,Step.AIM,Skill.PECK));
        h.set(home(318,wrong,11));h.dist=2.6;eq(new Result(State.HIT,-1,Tier.BASE),x.cast(13,318,Step.FIRE,Skill.PECK));
        h.set(f(319,null,12,FOE2,OTHER,true));state(State.WINDUP,x.cast(14,319,Step.AIM,Skill.PASS));
        h.set(f(327,null,12,FOE2,OTHER,true));h.dist=2;eq(new Result(State.HIT,-1,Tier.BASE),x.cast(15,327,Step.FIRE,Skill.PASS));
        h.set(home(418,REAL,11));state(State.WINDUP,x.cast(16,418,Step.AIM,Skill.PECK));
        h.set(home(422,REAL,11));h.dist=2.5;h.offset=31;eq(new Result(State.HIT,-1,Tier.BASE),x.cast(17,422,Step.FIRE,Skill.PECK));
        h.set(home(522,null,11));state(State.WINDUP,x.cast(18,522,Step.AIM,Skill.PECK));
        h.set(home(526,null,11));h.dist=3;h.offset=40;eq(new Result(State.HIT,-1,Tier.GALE_PECK),x.cast(19,526,Step.FIRE,Skill.PECK));
        h.set(home(627,null,12));state(State.WINDUP,x.cast(20,627,Step.AIM,Skill.PASS));
        h.set(home(635,null,12));h.unknown=true;state(State.UNKNOWN,x.cast(21,635,Step.FIRE,Skill.PASS));
        state(State.OFF,x.cast(22,636,Step.AIM,Skill.PASS));eq(9,h.calls);
        System.out.println("PASS F042 real ground movement, same-target Closing Pass and exact Crosswind sidegrade");
    }
}
