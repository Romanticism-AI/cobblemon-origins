package origins.partybond.root;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.ScytherCarveArc.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class ScytherCarveArcTest {
    static final UUID OWNER=new UUID(54,1),PET_ID=new UUID(54,2),ITEM=new UUID(54,3),GEN=new UUID(54,4),OTHER=new UUID(54,5);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),ROOM=new Object(),LIFE_OBJ=new Object(),REV=new Object(),BOND=new Object(),EVAL=new Object(),STACK=new Object();
    static final V EYE=new V(0,65,0);
    static final Weapon REAL=new Weapon(SICKLES,ITEM,GEN,OWNER,STACK,true);
    static Rogue r(int tick,Weapon weapon,PlayerClass role){
        return new Rogue(new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,
            "cobblemon:scyther",true,true,true,true),role,Affinity.BUG,PET_ID,BOND,REV,LIFE_OBJ,ROOM,EYE,0,1,true,true,weapon);
    }
    static Rival t(int id,double x,double z,boolean pve){
        return new Rival(new UUID(540,id),new Object(),ROOM,new V(x,65,z),pve,true,true,true);
    }
    static Hit hit(int id,int tick,Skill s,Rival r,boolean proc){
        return new Hit(new UUID(541,id),s,EVAL,ACTOR,r,tick,true,true,proc);
    }
    static class Fixture implements Host {
        Frame a,b;int calls,reads;Plan last;boolean uncertain;
        void set(int tick,Weapon gear,Shape s,Hit h,List<Rival> first,List<Rival> second){
            var r=r(tick,gear,PlayerClass.ROGUE);
            a=new Frame(r,h,s,true,first);b=new Frame(r,h,s,true,second);reads=0;
        }
        public Frame current(UUID owner,int tick,Step s){eq(OWNER,owner);return reads++==0?a:b;}
        public Commit carveOnce(Frame f,Plan p){
            if(f!=b||!OWNER.equals(p.owner()))throw new AssertionError();
            calls++;last=p;if(uncertain)throw new IllegalStateException();
            return Commit.APPLIED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void status(State a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var p=Path.of(args[1]);var h=new Fixture();
        status(State.OFF,ScytherCarveArc.candidateOnly(false,null,null,null,null,null).update(0,0,Step.AIM));
        try{ScytherCarveArc.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var x=ScytherCarveArc.candidateOnly(true,roots,SERVER,OWNER,h,p);
        var front=t(1,0,4,true);var left=t(2,-4,0,true);var right=t(3,4,0,true);
        var foreign=t(4,-2,0,false);var far=t(5,-4.001,0,true);
        var cats=new ArrayList<Rival>();for(int i=6;i<36;i++)cats.add(t(i,-3,0,true));
        cats.addAll(List.of(front,left,right,foreign,far,left));
        var rev=new ArrayList<>(cats);Collections.reverse(rev);
        h.set(0,REAL,Shape.LEFT,null,cats,rev);status(State.STALE,x.update(0,0,Step.AIM));
        h.set(1,REAL,Shape.FRONT,hit(1,1,Skill.CROSS_CUT,front,false),cats,rev);
        h.a=new Frame(r(1,REAL,PlayerClass.WARRIOR),h.a.earned(),Shape.FRONT,true,cats);
        status(State.STALE,x.update(1,1,Step.IMPACT));
        h.set(2,REAL,Shape.FRONT,hit(2,2,Skill.CROSS_CUT,front,true),cats,rev);status(State.INVALID,x.update(2,2,Step.IMPACT));
        h.set(3,REAL,Shape.FRONT,hit(3,3,Skill.CROSS_CUT,front,false),cats,rev);status(State.PROGRESS,x.update(3,3,Step.IMPACT));
        h.set(4,REAL,Shape.FRONT,hit(3,4,Skill.CROSS_CUT,left,false),cats,rev);status(State.REPLAY,x.update(4,4,Step.IMPACT));
        h.set(5,REAL,Shape.FRONT,hit(4,5,Skill.COUNTER_CUT,front,false),cats,rev);eq(1,x.update(5,5,Step.IMPACT).edges());
        h.set(6,REAL,Shape.LEFT,null,cats,rev);status(State.STALE,x.update(6,6,Step.AIM));
        h.set(7,REAL,Shape.FRONT,hit(5,7,Skill.CROSS_CUT,front,false),cats,rev);eq(2,x.update(7,7,Step.IMPACT).edges());
        h.set(8,REAL,Shape.FRONT,hit(6,8,Skill.CARVE_ARC,front,false),cats,rev);status(State.INVALID,x.update(8,8,Step.IMPACT));
        h.set(9,new Weapon(SICKLES,ITEM,GEN,OTHER,STACK,true),Shape.LEFT,null,cats,rev);status(State.STALE,x.update(9,9,Step.AIM));
        h.set(10,REAL,Shape.LEFT,null,cats,rev);stateAtWindup(x.update(10,10,Step.AIM));
        h.set(19,REAL,Shape.LEFT,null,cats,rev);status(State.NOT_READY,x.update(11,19,Step.CARVE));
        h.set(20,new Weapon(SICKLES,ITEM,OTHER,OWNER,STACK,true),Shape.LEFT,null,cats,rev);
        status(State.STALE,x.update(12,20,Step.CARVE));eq(0,h.calls);
        h.set(21,REAL,Shape.LEFT,null,cats,rev);stateAtWindup(x.update(13,21,Step.AIM));
        h.set(31,REAL,Shape.LEFT,null,cats,rev);eq(new Result(State.CONSUMED,0,2,Shape.LEFT,31),x.update(14,31,Step.CARVE));
        eq(false,h.last.targets().contains(front));eq(false,h.last.targets().contains(right));
        eq(2,h.last.reservedEdges());status(State.REPLAY,x.update(14,31,Step.CARVE));
        h.set(311,REAL,Shape.FRONT,null,cats,rev);status(State.WINDUP,x.update(15,311,Step.AIM));
        h.set(321,REAL,Shape.FRONT,null,cats,rev);eq(new Result(State.CONSUMED,0,0,Shape.FRONT,1),x.update(16,321,Step.CARVE));
        h.set(322,null,Shape.FRONT,hit(7,322,Skill.CROSS_CUT,front,false),cats,rev);status(State.PROGRESS,x.update(17,322,Step.IMPACT));
        h.set(402,null,Shape.FRONT,hit(8,402,Skill.COUNTER_CUT,front,false),cats,rev);eq(0,x.update(18,402,Step.IMPACT).edges());
        h.set(403,null,Shape.FRONT,hit(9,403,Skill.CROSS_CUT,front,false),cats,rev);eq(1,x.update(19,403,Step.IMPACT).edges());
        h.set(601,null,Shape.FRONT,null,cats,rev);eq(new Result(State.WINDUP,0,0,Shape.FRONT,0),x.update(20,601,Step.AIM));
        h.set(611,null,Shape.FRONT,null,cats,rev);h.uncertain=true;status(State.UNKNOWN,x.update(21,611,Step.CARVE));
        status(State.OFF,x.update(22,612,Step.AIM));eq(3,h.calls);
        System.out.println("PASS F054 distinct real cut alternation and weapon-only two-Edge lateral Carve");
    }
    static void stateAtWindup(Result r){eq(new Result(State.WINDUP,2,0,Shape.LEFT,0),r);}
}
