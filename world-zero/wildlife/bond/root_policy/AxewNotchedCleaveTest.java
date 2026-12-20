package origins.partybond.root;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.AxewNotchedCleave.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class AxewNotchedCleaveTest {
    static final UUID OWNER=new UUID(63,1),PET_ID=new UUID(63,2),ITEM=new UUID(63,3),GEN=new UUID(63,4),ALT=new UUID(63,5);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),LIFE_OBJ=new Object(),REV=new Object(),BOND=new Object(),ROOM=new Object(),STACK=new Object(),EVAL=new Object();
    static final Weapon REAL=new Weapon(AXE,ITEM,GEN,OWNER,STACK,true);
    static final V EYE=new V(0,65,0);
    static Warrior w(int tick,Weapon gear,PlayerClass role){
        return new Warrior(new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,
            "cobblemon:axew",true,true,true,true),role,true,PET_ID,BOND,REV,LIFE_OBJ,ROOM,EYE,0,1,true,true,gear);
    }
    static Rival target(int id,double angle,double radius,boolean valid){
        var r=Math.toRadians(angle);
        return new Rival(new UUID(630,id),new Object(),ROOM,new V(Math.sin(r)*radius,65,Math.cos(r)*radius),
            valid,true,true,true);
    }
    static Hit hit(int id,int tick,Skill s,Rival r,boolean proc){
        return new Hit(new UUID(631,id),s,EVAL,ACTOR,r,tick,true,true,proc);
    }
    static class Fixture implements Host {
        Frame a,b;int reads,calls;boolean unknown;Plan last;
        void set(int tick,Weapon gear,Hit h,List<Rival> r,List<Rival> t){
            var player=w(tick,gear,PlayerClass.WARRIOR);
            a=new Frame(player,h,true,r);b=new Frame(player,h,true,t);reads=0;
        }
        public Frame current(UUID owner,int tick,Step step){eq(OWNER,owner);return reads++==0?a:b;}
        public Commit cleaveOnce(Frame f,Plan p){
            if(f!=b||!OWNER.equals(p.owner()))throw new AssertionError();
            last=p;calls++;if(unknown)throw new IllegalStateException();
            return Commit.APPLIED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(State a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);var h=new Fixture();
        state(State.OFF,AxewNotchedCleave.candidateOnly(false,null,null,null,null,null).update(0,0,Step.AIM));
        try{AxewNotchedCleave.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var x=AxewNotchedCleave.candidateOnly(true,roots,SERVER,OWNER,h,cat);
        var one=target(1,0,3,true);var wide=target(2,50,3,true);var longer=target(3,0,4.1,true);
        var justMiss=target(4,0,4.1001,true);var player=target(5,0,2,false);
        var full=new ArrayList<Rival>();for(int i=6;i<46;i++)full.add(target(i,0,3.5,true));
        full.addAll(List.of(one,wide,longer,justMiss,player,one));var reversed=new ArrayList<>(full);Collections.reverse(reversed);
        h.set(0,null,hit(1,0,Skill.DRAGON_CLAW,one,true),full,reversed);state(State.INVALID,x.update(0,0,Step.IMPACT));
        h.set(1,null,hit(2,1,Skill.DRAGON_CLAW,one,false),full,reversed);state(State.PROGRESS,x.update(1,1,Step.IMPACT));
        h.set(2,null,hit(2,2,Skill.DRAGON_CLAW,wide,false),full,reversed);state(State.REPLAY,x.update(2,2,Step.IMPACT));
        h.set(3,null,hit(3,3,Skill.DRAGON_CLAW,one,false),full,reversed);state(State.PROGRESS,x.update(3,3,Step.IMPACT));
        h.set(4,null,hit(4,4,Skill.ROCK_FURROW,one,false),full,reversed);eq(1,x.update(4,4,Step.IMPACT).notches());
        h.set(5,null,hit(5,5,Skill.EDGE_CHASE,one,false),full,reversed);state(State.PROGRESS,x.update(5,5,Step.IMPACT));
        h.set(6,null,hit(6,6,Skill.DRAGON_CLAW,one,false),full,reversed);eq(2,x.update(6,6,Step.IMPACT).notches());
        h.set(7,null,hit(7,7,Skill.NOTCHED_CLEAVE,one,false),full,reversed);state(State.INVALID,x.update(7,7,Step.IMPACT));
        h.set(8,new Weapon(AXE,ITEM,GEN,ALT,STACK,true),null,full,reversed);state(State.STALE,x.update(8,8,Step.AIM));
        h.set(9,REAL,hit(9,9,Skill.DRAGON_CLAW,one,false),full,reversed);state(State.PROGRESS,x.update(9,9,Step.IMPACT));
        h.set(10,REAL,hit(10,10,Skill.ROCK_FURROW,one,false),full,reversed);eq(2,x.update(10,10,Step.IMPACT).notches());
        h.set(11,REAL,null,full,reversed);eq(new Result(State.WINDUP,2,0,Shape.HONED,0),x.update(11,11,Step.AIM));
        h.set(22,new Weapon(AXE,ITEM,ALT,OWNER,STACK,true),null,full,reversed);state(State.STALE,x.update(12,22,Step.CLEAVE));eq(0,h.calls);
        h.set(23,REAL,null,full,reversed);state(State.WINDUP,x.update(13,23,Step.AIM));
        h.set(34,REAL,null,full,reversed);eq(new Result(State.CONSUMED,0,2,Shape.HONED,42),x.update(14,34,Step.CLEAVE));
        eq(2,h.last.reservedNotches());eq(1,h.calls);
        state(State.REPLAY,x.update(14,34,Step.CLEAVE));
        h.set(333,null,null,full,reversed);state(State.NOT_READY,x.update(15,333,Step.AIM));
        h.set(334,null,null,full,reversed);state(State.WINDUP,x.update(16,334,Step.AIM));
        h.set(345,null,null,full,reversed);eq(new Result(State.CONSUMED,0,0,Shape.BASE,42),x.update(17,345,Step.CLEAVE));
        eq(true,h.last.targets().contains(wide));eq(false,h.last.targets().contains(longer));
        h.set(346,null,hit(11,346,Skill.DRAGON_CLAW,one,false),List.of(),List.of());state(State.PROGRESS,x.update(18,346,Step.IMPACT));
        h.set(347,null,hit(12,347,Skill.ROCK_FURROW,one,false),List.of(),List.of());eq(1,x.update(19,347,Step.IMPACT).notches());
        h.set(645,null,null,List.of(),List.of());eq(new Result(State.WINDUP,0,0,Shape.BASE,0),x.update(20,645,Step.AIM));
        h.set(656,null,null,List.of(),List.of());eq(new Result(State.CONSUMED,0,0,Shape.BASE,0),x.update(21,656,Step.CLEAVE));
        h.set(956,null,null,List.of(),List.of());state(State.WINDUP,x.update(22,956,Step.AIM));
        h.set(967,null,null,List.of(),List.of());h.unknown=true;state(State.UNKNOWN,x.update(23,967,Step.CLEAVE));
        state(State.OFF,x.update(24,968,Step.CLEAVE));
        System.out.println("PASS F063 exact genuine Notches, two Cleave cones and unique armed window");
    }
}
