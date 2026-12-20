package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.DeinoBlindjaw.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class DeinoBlindjawTest {
    static final UUID OWNER=new UUID(68,1),PET_ID=new UUID(68,2),FOE_ID=new UUID(68,3),OTHER=new UUID(68,4),
        ITEM=new UUID(68,5),GEN=new UUID(68,6);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),ROOM=new Object(),LIFE_OBJ=new Object(),REV=new Object(),BOND=new Object(),FOE=new Object(),FOE2=new Object(),
        RAY=new Object(),POSE=new Object(),STACK=new Object();
    static final V EYE=new V(0,66,0),FEET=new V(0,65,0);
    static final Weapon REAL=new Weapon(CESTUS,ITEM,GEN,OWNER,STACK,true);
    static Frame f(int tick,Weapon weapon,PlayerClass role,Object foe,UUID target,double range,Kind kind,boolean admitted){
        var read=new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,
            "cobblemon:deino",true,true,true,true);
        return new Frame(new Warrior(read,role,Affinity.DRAGON,PET_ID,BOND,REV,LIFE_OBJ,ROOM,FEET,EYE,0,1,true,true,weapon),
            new Victim(target,foe,ROOM,new V(0,66,range),kind,true,admitted));
    }
    static Frame one(int tick,Weapon g,double dist){return f(tick,g,PlayerClass.WARRIOR,FOE,FOE_ID,dist,Kind.NORMAL,true);}
    static class Fixture implements Host {
        Frame a,b;int reads,calls,stillCalls;boolean blocked,travel,uncertain;Plan last;
        void set(Frame x){a=x;b=x;reads=0;}
        public Frame current(UUID owner,int tick,Step s,Skill skill){eq(OWNER,owner);return reads++==0?a:b;}
        public Contact inspect(Frame f,int tick){
            return new Contact(RAY,ACTOR,f.victim().actor(),ROOM,EYE,f.victim().aim(),tick,true,!blocked,true,true);
        }
        public Still standing(Frame f,long cast,int from,int tick){
            stillCalls++;
            return new Still(POSE,ACTOR,LIFE_OBJ,ROOM,cast,from,tick,!travel,travel);
        }
        public Commit attackOnce(Plan p){
            if(p.exact()!=b||!OWNER.equals(p.owner()))throw new AssertionError();
            calls++;last=p;if(uncertain)throw new IllegalStateException();
            return Commit.HIT;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(State a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var path=Path.of(args[1]);var h=new Fixture();
        state(State.OFF,DeinoBlindjaw.candidateOnly(false,null,null,null,null,null).bite(0,0,Step.AIM,Skill.PROBE));
        try{DeinoBlindjaw.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var d=DeinoBlindjaw.candidateOnly(true,roots,SERVER,OWNER,h,path);
        h.set(f(0,null,PlayerClass.ROGUE,FOE,FOE_ID,2,Kind.NORMAL,true));state(State.STALE,d.bite(0,0,Step.AIM,Skill.PROBE));
        h.set(f(1,null,PlayerClass.WARRIOR,FOE,FOE_ID,2,Kind.NORMAL,false));state(State.STALE,d.bite(1,1,Step.AIM,Skill.PROBE));
        h.set(one(2,null,2.801));state(State.STALE,d.bite(2,2,Step.AIM,Skill.PROBE));
        h.set(one(3,null,2.8));eq(new Result(State.WINDUP,10,false,false,0),d.bite(3,3,Step.AIM,Skill.PROBE));
        h.set(one(10,null,2.8));state(State.HIT,d.bite(4,10,Step.FINISH,Skill.PROBE));
        h.set(one(11,REAL,3.5));eq(new Result(State.WINDUP,19,true,false,0),d.bite(5,11,Step.AIM,Skill.CLAMP));
        h.set(one(19,REAL,3.5));h.travel=true;state(State.STALE,d.bite(6,19,Step.FINISH,Skill.CLAMP));
        h.set(one(20,REAL,3));eq(new Result(State.WINDUP,31,false,false,0),d.bite(7,20,Step.AIM,Skill.CLAMP));
        int poses=h.stillCalls;
        h.set(one(31,REAL,3));eq(new Result(State.HIT,-1,false,false,30),d.bite(8,31,Step.FINISH,Skill.CLAMP));
        eq(poses,h.stillCalls);eq(2,h.calls);h.travel=false;
        h.set(one(90,null,2.8));state(State.WINDUP,d.bite(9,90,Step.AIM,Skill.PROBE));
        h.set(one(97,null,2.8));state(State.HIT,d.bite(10,97,Step.FINISH,Skill.PROBE)); // pair ICD: no re-read
        h.set(f(177,null,PlayerClass.WARRIOR,FOE2,OTHER,2.8,Kind.BOSS,true));state(State.WINDUP,d.bite(11,177,Step.AIM,Skill.PROBE));
        h.set(f(184,null,PlayerClass.WARRIOR,FOE2,OTHER,2.8,Kind.BOSS,true));state(State.HIT,d.bite(12,184,Step.FINISH,Skill.PROBE));
        h.set(one(191,REAL,3.5));eq(new Result(State.WINDUP,202,false,false,0),d.bite(13,191,Step.AIM,Skill.CLAMP));
        h.set(one(202,REAL,3.5));eq(new Result(State.HIT,-1,false,true,30),d.bite(14,202,Step.FINISH,Skill.CLAMP));
        eq(5,h.calls);state(State.REPLAY,d.bite(14,202,Step.FINISH,Skill.CLAMP));
        h.set(f(362,REAL,PlayerClass.WARRIOR,FOE2,OTHER,3.5,Kind.BOSS,true));state(State.WINDUP,d.bite(15,362,Step.AIM,Skill.CLAMP));
        h.set(f(373,new Weapon(CESTUS,ITEM,OTHER,OWNER,STACK,true),PlayerClass.WARRIOR,FOE2,OTHER,3.5,Kind.BOSS,true));
        state(State.STALE,d.bite(16,373,Step.FINISH,Skill.CLAMP));eq(5,h.calls);
        h.set(f(374,REAL,PlayerClass.WARRIOR,FOE2,OTHER,3,Kind.BOSS,true));state(State.WINDUP,d.bite(17,374,Step.AIM,Skill.CLAMP));
        h.set(f(385,REAL,PlayerClass.WARRIOR,FOE2,OTHER,3,Kind.BOSS,true));
        eq(new Result(State.HIT,-1,false,false,0),d.bite(18,385,Step.FINISH,Skill.CLAMP));
        h.set(one(546,REAL,3));state(State.WINDUP,d.bite(19,546,Step.AIM,Skill.CLAMP));
        h.set(one(557,REAL,3));h.uncertain=true;state(State.UNKNOWN,d.bite(20,557,Step.FINISH,Skill.CLAMP));
        state(State.OFF,d.bite(21,558,Step.AIM,Skill.CLAMP));
        System.out.println("PASS F068 exact per-target reading, ongoing stationary Cestus extension and base rollback");
    }
}
