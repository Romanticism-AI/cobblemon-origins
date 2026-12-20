package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.MachopGuardbreaker.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class MachopGuardbreakerTest {
    static final UUID OWNER=new UUID(46,1),PET_ID=new UUID(46,2),FOE_ID=new UUID(46,3),ITEM=new UUID(46,4),GEN=new UUID(46,5),
        OTHER=new UUID(46,6),GUARD_ID=new UUID(46,7);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),ROOM=new Object(),LIFE=new Object(),REV=new Object(),BOND=new Object(),FOE=new Object(),
        STACK=new Object(),NATIVE_GUARD=new Object();
    static final Weapon REAL=new Weapon(KNUCKLES,ITEM,GEN,OWNER,STACK,true);
    static final V EYE=new V(0,65,0);
    static Frame f(int tick,Weapon gear,PlayerClass role,TargetKind type,double reach,Impact hit){
        var read=new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,"cobblemon:machop",
            true,true,true,true);
        return new Frame(new Warrior(read,role,true,PET_ID,BOND,LIFE,REV,ROOM,EYE,true,true,gear),
            new Enemy(FOE_ID,FOE,ROOM,new V(0,65,reach),type,true,true,true,true),hit);
    }
    static Frame x(int tick,Weapon gear,TargetKind kind){return f(tick,gear,PlayerClass.WARRIOR,kind,3,null);}
    static Impact h(int id,int tick,boolean direct,boolean front){
        return new Impact(new UUID(460,id),new Object(),FOE,ACTOR,ROOM,tick,1000,direct,front,true);
    }
    static class Fixture implements Host {
        Frame a,b;int reads,cuts,protections,checks;boolean changed,uncertain;Cut last;
        GuardKind kind=GuardKind.ORDINARY;int left=80;
        void set(Frame f){a=f;b=f;reads=checks=0;}
        public Frame current(UUID owner,int tick,Step s){eq(OWNER,owner);return reads++==0?a:b;}
        public Guard exactGuard(Frame e,int tick){
            return kind==GuardKind.NONE?new Guard(null,null,FOE,ROOM,tick,0,kind):
                new Guard(GUARD_ID,changed&&checks++!=0?new Object():NATIVE_GUARD,FOE,ROOM,tick,tick+left,kind);
        }
        public Commit executeCutOnce(Cut p){
            if(p.exact()!=b||!OWNER.equals(p.owner()))throw new AssertionError();
            cuts++;last=p;if(uncertain)throw new IllegalStateException();
            return Commit.HIT;
        }
        public Commit applyGripOnce(Grip g){
            if(g.exact()!=b||g.expected()!=b.incoming()||g.reduce()!=180||g.remaining()!=820)throw new AssertionError();
            protections++;return Commit.APPLIED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(State a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var p=Path.of(args[1]);var h=new Fixture();
        state(State.OFF,MachopGuardbreaker.candidateOnly(false,null,null,null,null,null).update(0,0,Step.AIM));
        try{MachopGuardbreaker.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var x=MachopGuardbreaker.candidateOnly(true,roots,SERVER,OWNER,h,p);
        h.set(f(0,REAL,PlayerClass.ROGUE,TargetKind.NORMAL,3,null));state(State.STALE,x.update(0,0,Step.AIM));
        h.set(f(1,REAL,PlayerClass.WARRIOR,TargetKind.NORMAL,3.001,null));state(State.STALE,x.update(1,1,Step.AIM));
        h.set(x(2,REAL,TargetKind.NORMAL));eq(new Result(State.WINDUP,9,-1,0),x.update(2,2,Step.AIM));
        h.set(x(8,REAL,TargetKind.NORMAL));state(State.NOT_READY,x.update(3,8,Step.CUT));
        h.set(x(9,REAL,TargetKind.NORMAL));h.changed=true;state(State.STALE,x.update(4,9,Step.CUT));h.changed=false;eq(0,h.cuts);
        h.set(x(10,REAL,TargetKind.NORMAL));state(State.WINDUP,x.update(5,10,Step.AIM));
        h.set(x(17,REAL,TargetKind.NORMAL));eq(new Result(State.HIT,-1,57,0),x.update(6,17,Step.CUT));
        eq(37,h.last.capAt());eq(1,h.cuts);
        h.set(f(18,REAL,PlayerClass.WARRIOR,TargetKind.NORMAL,3,h(1,18,false,true)));state(State.BASE,x.update(7,18,Step.PROTECT));
        h.set(f(19,REAL,PlayerClass.WARRIOR,TargetKind.NORMAL,3,h(2,19,true,false)));state(State.BASE,x.update(8,19,Step.PROTECT));
        var n=h(3,20,true,true);
        h.set(f(20,REAL,PlayerClass.WARRIOR,TargetKind.NORMAL,3,n));eq(new Result(State.REDUCED,-1,-1,180),x.update(9,20,Step.PROTECT));
        state(State.REPLAY,x.update(9,20,Step.PROTECT));eq(1,h.protections);
        h.set(x(296,REAL,TargetKind.ELITE));state(State.NOT_READY,x.update(10,296,Step.AIM));
        h.set(x(297,REAL,TargetKind.ELITE));state(State.WINDUP,x.update(11,297,Step.AIM));
        h.set(x(304,REAL,TargetKind.ELITE));h.left=4;state(State.HIT,x.update(12,304,Step.CUT));eq(308,h.last.capAt()); // never extend
        var swapped=new Weapon(KNUCKLES,ITEM,OTHER,OWNER,STACK,true);
        h.set(f(305,swapped,PlayerClass.WARRIOR,TargetKind.NORMAL,3,h(4,305,true,true)));state(State.BASE,x.update(13,305,Step.PROTECT));
        h.set(x(584,REAL,TargetKind.BOSS));state(State.WINDUP,x.update(14,584,Step.AIM));
        h.set(x(591,REAL,TargetKind.BOSS));eq(new Result(State.HIT,-1,-1,0),x.update(15,591,Step.CUT));
        eq(true,h.last.ordinary()==null);eq(-1,h.last.capAt());
        h.set(x(871,REAL,TargetKind.NORMAL));state(State.WINDUP,x.update(16,871,Step.AIM));
        h.set(x(878,REAL,TargetKind.NORMAL));h.kind=GuardKind.SCRIPTED;
        eq(new Result(State.HIT,-1,-1,0),x.update(17,878,Step.CUT));eq(true,h.last.ordinary()==null);
        h.set(x(1158,REAL,TargetKind.NORMAL));state(State.WINDUP,x.update(18,1158,Step.AIM));
        h.set(x(1165,REAL,TargetKind.NORMAL));h.kind=GuardKind.ORDINARY;h.uncertain=true;
        state(State.UNKNOWN,x.update(19,1165,Step.CUT));state(State.OFF,x.update(20,1166,Step.CUT));eq(5,h.cuts);
        System.out.println("PASS F046 Guardbreaker exact native guard state, boss stability and Quarry one-hit protection");
    }
}
