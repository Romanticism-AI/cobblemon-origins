package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.CaterpieThreadLine.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class CaterpieThreadLineTest {
    static final UUID OWNER=new UUID(37,1),PET_ID=new UUID(37,2),INSTANCE=new UUID(37,3),GEN=new UUID(37,4),OTHER=new UUID(37,5);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),ROOM=new Object(),LIFE=new Object(),REV=new Object(),BOND=new Object(),FOE=new Object(),RAY=new Object(),
        STACK=new Object();
    static final V EYE=new V(0,66,0);
    static final Spool REAL=new Spool(SPOOL,INSTANCE,GEN,OWNER,STACK,true);
    static Frame f(int tick,int n,Kind kind,Spool gear,double d,PlayerClass role){
        var r=new Read(SERVER,WORLD,ACTOR,SESSION,PARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,"cobblemon:caterpie",
            true,true,true,true);
        return new Frame(new Hunter(r,role,true,PET_ID,BOND,REV,LIFE,ROOM,EYE,true,gear),
            new Target(new UUID(370,n),FOE,ROOM,new V(0,66,d),kind,true,true));
    }
    static class Fixture implements Host {
        Frame a,b;int reads,calls;boolean blocked,unknown;Plan last;Commit result=Commit.HIT;
        void set(Frame f){a=f;b=f;reads=0;}
        public Frame current(UUID owner,int tick,Step step,Skill s){eq(OWNER,owner);return reads++==0?a:b;}
        public Ray firstNativeContact(Frame f,int tick){
            return new Ray(RAY,ACTOR,f.target().actor(),ROOM,tick,EYE,f.target().impact(),true,!blocked,true);
        }
        public Commit settleOnce(Plan p){
            if(p.exact()!=b||!OWNER.equals(p.owner())||p.exact().target().kind()==Kind.BOSS&&p.slowPercent()!=0)
                throw new AssertionError();
            last=p;calls++;if(unknown)throw new IllegalStateException();
            return result;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(State a,Result b){eq(a,b.status());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var path=Path.of(args[1]);var h=new Fixture();
        state(State.OFF,CaterpieThreadLine.candidateOnly(false,null,null,null,null,null).shoot(0,0,Step.AIM,Skill.STRING));
        try{CaterpieThreadLine.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError();}
        catch(java.io.IOException expected){}
        var x=CaterpieThreadLine.candidateOnly(true,roots,SERVER,OWNER,h,path);
        h.set(f(0,1,Kind.NORMAL,null,12,PlayerClass.ROGUE));state(State.STALE,x.shoot(0,0,Step.AIM,Skill.STRING));
        h.set(f(1,1,Kind.PLAYER,null,12,PlayerClass.HUNTER));state(State.STALE,x.shoot(1,1,Step.AIM,Skill.STRING));
        h.set(f(2,1,Kind.NORMAL,null,12,trueRole()));state(State.WINDUP,x.shoot(2,2,Step.AIM,Skill.STRING));
        h.set(f(6,1,Kind.NORMAL,null,12,trueRole()));state(State.NOT_READY,x.shoot(3,6,Step.FINISH,Skill.STRING));
        h.set(f(7,1,Kind.NORMAL,null,12,trueRole()));
        eq(new Result(State.HIT,MarkKind.THREADED,107,22),x.shoot(4,7,Step.FINISH,Skill.STRING));eq(40,h.last.slowTicks());
        h.set(f(8,1,Kind.NORMAL,null,10,trueRole()));state(State.WINDUP,x.shoot(5,8,Step.AIM,Skill.REEL));
        h.set(f(16,1,Kind.NORMAL,null,10,trueRole()));eq(new Result(State.HIT,MarkKind.THREADED,-1,35),x.shoot(6,16,Step.FINISH,Skill.REEL));
        eq(30,h.last.slowTicks());state(State.REPLAY,x.shoot(6,16,Step.FINISH,Skill.REEL));
        h.set(f(127,2,Kind.BOSS,REAL,11.001,trueRole()));state(State.STALE,x.shoot(7,127,Step.AIM,Skill.STRING));
        h.set(f(128,2,Kind.BOSS,new Spool(SPOOL,INSTANCE,GEN,OTHER,STACK,true),11,trueRole()));
        state(State.STALE,x.shoot(8,128,Step.AIM,Skill.STRING));
        h.set(f(129,2,Kind.BOSS,REAL,11,trueRole()));state(State.WINDUP,x.shoot(9,129,Step.AIM,Skill.STRING));
        h.set(f(134,2,Kind.BOSS,new Spool(SPOOL,INSTANCE,OTHER,OWNER,STACK,true),11,trueRole()));
        state(State.STALE,x.shoot(10,134,Step.FINISH,Skill.STRING));
        h.set(f(135,2,Kind.BOSS,REAL,11,trueRole()));state(State.WINDUP,x.shoot(11,135,Step.AIM,Skill.STRING));
        h.set(f(140,2,Kind.BOSS,REAL,11,trueRole()));
        eq(new Result(State.HIT,MarkKind.BRACED,260,0),x.shoot(12,140,Step.FINISH,Skill.STRING));eq(0,h.last.slowTicks());
        h.set(f(260,3,Kind.ELIGIBLE_ELITE,null,12,trueRole()));state(State.WINDUP,x.shoot(13,260,Step.AIM,Skill.STRING));
        h.set(f(265,3,Kind.ELIGIBLE_ELITE,null,12,trueRole()));
        eq(new Result(State.HIT,MarkKind.THREADED,365,10),x.shoot(14,265,Step.FINISH,Skill.STRING));eq(20,h.last.slowTicks());
        h.set(f(316,2,Kind.BOSS,null,10,trueRole()));state(State.WINDUP,x.shoot(15,316,Step.AIM,Skill.REEL));
        h.set(f(324,2,Kind.BOSS,null,10,trueRole()));
        eq(new Result(State.HIT,null,-1,0),x.shoot(16,324,Step.FINISH,Skill.REEL));eq(5,h.calls);
        h.set(f(385,4,Kind.BOSS,null,9,trueRole()));state(State.WINDUP,x.shoot(17,385,Step.AIM,Skill.STRING));
        h.set(f(390,4,Kind.BOSS,null,9,trueRole()));h.unknown=true;state(State.UNKNOWN,x.shoot(18,390,Step.FINISH,Skill.STRING));
        state(State.OFF,x.shoot(19,391,Step.AIM,Skill.STRING));
        System.out.println("PASS F037 String Shot Threaded/Braced, one-use Reel & verified Spoolgrip range/time trade");
    }
    static PlayerClass trueRole(){return PlayerClass.HUNTER;}
}
