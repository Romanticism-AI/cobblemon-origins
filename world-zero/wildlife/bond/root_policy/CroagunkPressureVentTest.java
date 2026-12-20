package origins.partybond.root;
import java.nio.file.Path;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.CroagunkPressureVent.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class CroagunkPressureVentTest {
    static final UUID OWNER=new UUID(39,1),PET_ID=new UUID(39,2),ITEM=new UUID(39,3),GEN=new UUID(39,4),ALT=new UUID(39,5);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),ROOM=new Object(),LIFE_OBJ=new Object(),REV=new Object(),BOND=new Object(),STACK=new Object(),EVAL=new Object();
    static final Weapon REAL=new Weapon(GAUNTLETS,ITEM,GEN,OWNER,STACK,true);
    static final V EYE=new V(0,65,0);
    static Warrior w(int tick,Weapon v,PlayerClass role){
        return new Warrior(new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,
            "cobblemon:croagunk",true,true,true,true),role,Affinity.FIGHTING,PET_ID,BOND,REV,LIFE_OBJ,ROOM,EYE,0,1,true,true,v);
    }
    static Rival target(int i,double angle,double radius,boolean allowed){
        var r=Math.toRadians(angle);
        return new Rival(new UUID(390,i),new Object(),ROOM,new V(Math.sin(r)*radius,65,Math.cos(r)*radius),allowed,true,true,true);
    }
    static Hit h(int id,int tick,Skill s,Rival a,boolean proc){
        return new Hit(new UUID(391,id),s,EVAL,ACTOR,a,tick,true,true,proc);
    }
    static class Fixture implements Host {
        Frame a,b;int reads,calls;Plan last;boolean uncertain;
        void set(int tick,Weapon gear,Hit h,List<Rival> r){
            var w=w(tick,gear,PlayerClass.WARRIOR);a=new Frame(w,h,true,r);b=a;reads=0;
        }
        public Frame current(UUID owner,int tick,Step s){eq(OWNER,owner);return reads++==0?a:b;}
        public Commit ventOnce(Frame f,Plan p){
            if(f!=b||!OWNER.equals(p.owner()))throw new AssertionError();
            last=p;calls++;if(uncertain)throw new IllegalStateException();return Commit.APPLIED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(State a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var cat=Path.of(args[1]);var q=new Fixture();
        state(State.OFF,CroagunkPressureVent.candidateOnly(false,null,null,null,null,null).update(0,0,Step.AIM));
        try{CroagunkPressureVent.candidateOnly(true,roots,SERVER,OWNER,q,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var c=CroagunkPressureVent.candidateOnly(true,roots,SERVER,OWNER,q,cat);
        var front=target(1,0,3.5,true);var edge=target(2,44.99,3.2,true);var out=target(3,45.01,3.2,true);
        var far=target(4,0,3.5001,true);var pvp=target(5,0,2,false);
        var list=List.of(front,edge,out,far,pvp,front);
        q.set(0,null,h(0,0,Skill.POISON_JAB,front,false),list);
        q.a=new Frame(w(0,null,PlayerClass.PRIEST),q.a.earned(),true,list);
        state(State.STALE,c.update(0,0,Step.IMPACT));
        q.set(1,null,h(1,1,Skill.POISON_JAB,front,true),list);state(State.INVALID,c.update(1,1,Step.IMPACT));
        q.set(2,null,h(2,2,Skill.REED_STEP,front,false),list);state(State.INVALID,c.update(2,2,Step.IMPACT));
        q.set(3,REAL,h(3,3,Skill.POISON_JAB,front,false),list);state(State.PROGRESS,c.update(3,3,Step.IMPACT));
        q.set(4,REAL,h(3,4,Skill.POISON_JAB,edge,false),list);state(State.REPLAY,c.update(4,4,Step.IMPACT));
        q.set(5,REAL,h(4,5,Skill.POISON_JAB,front,false),list);state(State.PROGRESS,c.update(5,5,Step.IMPACT));
        q.set(6,REAL,h(5,6,Skill.DRAIN_PUNCH,front,false),list);eq(new Result(State.PRESSURE,1,0,null,0),c.update(6,6,Step.IMPACT));
        q.set(7,REAL,h(6,7,Skill.LOW_SWEEP,front,false),list);state(State.PROGRESS,c.update(7,7,Step.IMPACT));
        q.set(8,REAL,h(7,8,Skill.POISON_JAB,front,false),list);state(State.PROGRESS,c.update(8,8,Step.IMPACT));
        q.set(104,new Weapon(GAUNTLETS,ITEM,GEN,ALT,STACK,true),null,list);state(State.STALE,c.update(9,104,Step.AIM));
        q.set(106,REAL,null,list);eq(new Result(State.WINDUP,1,0,Shape.SEALED,0),c.update(10,106,Step.AIM));
        q.set(115,REAL,null,list);state(State.NOT_READY,c.update(11,115,Step.VENT));
        q.set(117,REAL,null,list);eq(new Result(State.CONSUMED,0,1,Shape.SEALED,2),c.update(12,117,Step.VENT));
        eq(1,q.last.reservedPressure());state(State.REPLAY,c.update(12,117,Step.VENT));
        q.set(207,null,h(8,207,Skill.POISON_JAB,front,false),list);state(State.PROGRESS,c.update(13,207,Step.IMPACT));
        q.set(208,null,h(9,208,Skill.DRAIN_PUNCH,front,false),list);state(State.PRESSURE,c.update(14,208,Step.IMPACT));
        q.set(416,null,null,list);state(State.NOT_READY,c.update(15,416,Step.AIM));
        q.set(417,null,null,List.of());eq(new Result(State.WINDUP,0,0,Shape.BASE,0),c.update(16,417,Step.AIM));
        q.set(426,null,null,List.of());eq(new Result(State.CONSUMED,0,0,Shape.BASE,0),c.update(17,426,Step.VENT));
        q.set(726,REAL,null,list);state(State.WINDUP,c.update(18,726,Step.AIM));
        q.set(737,new Weapon(GAUNTLETS,ITEM,ALT,OWNER,STACK,true),null,list);state(State.STALE,c.update(19,737,Step.VENT));
        eq(2,q.calls);
        q.set(738,null,null,list);state(State.WINDUP,c.update(20,738,Step.AIM));
        q.set(747,null,null,list);q.uncertain=true;state(State.UNKNOWN,c.update(21,747,Step.VENT));
        state(State.OFF,c.update(22,748,Step.VENT));
        System.out.println("PASS F039 direct Pressure, exact directional vent, and genuine Reedseal time-only tradeoff");
    }
}
