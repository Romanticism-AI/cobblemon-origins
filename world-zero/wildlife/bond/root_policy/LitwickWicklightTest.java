package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.LitwickWicklight.*;
import static origins.partybond.root.PidgeyKeenEye.V;

public final class LitwickWicklightTest {
    static final UUID OWNER=new UUID(14,1),PET_ID=new UUID(14,2),OTHER=new UUID(14,3);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),PARTY=new Object(),
        PET=new Object(),BOND=new Object(),LIFE=new Object(),ROOM=new Object(),REV=new Object(),COLLIDER=new Object(),CHANGED=new Object();
    static final V EYE=new V(0,65,0),LEFT=new V(0,65,12),RIGHT=new V(2,65,6);
    static Mage mage(int tick,V eye,PlayerClass role,UUID owner,Object session,Object bond,boolean living){
        var read=new Read(SERVER,WORLD,ACTOR,session,PARTY,PET,tick,OWNER,OWNER,owner,PET_ID,"cobblemon:litwick",
            true,true,true,true);
        return new Mage(read,role,Affinity.GHOST,PET_ID,bond,REV,LIFE,ROOM,eye,living,true);
    }
    static class Fixture implements Host {
        Input a,b;int reads;boolean blocked,changed,loaded=true;
        void set(int tick,V eye,V aim){
            a=new Input(mage(tick,eye,PlayerClass.MAGE,OWNER,SESSION,BOND,true),aim);
            b=a;reads=0;
        }
        public Input current(UUID owner,int tick,Step s){eq(OWNER,owner);return reads++==0?a:b;}
        public Ray ray(Mage m,V point,int tick){
            return new Ray(changed&&reads>1?CHANGED:COLLIDER,WORLD,ROOM,ACTOR,m.eye(),point,loaded,true,!blocked,true);
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(State a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var p=Path.of(args[1]);var f=new Fixture();
        eq(State.OFF,LitwickWicklight.candidateOnly(false,null,null,null,null,null).update(0,0,Step.AIM).state());
        try{LitwickWicklight.candidateOnly(true,roots,SERVER,OWNER,f,Path.of(args[0]));throw new AssertionError("pin");}
        catch(java.io.IOException expected){}
        var w=LitwickWicklight.candidateOnly(true,roots,SERVER,OWNER,f,p);
        f.set(0,EYE,LEFT);f.a=new Input(mage(0,EYE,PlayerClass.WARRIOR,OWNER,SESSION,BOND,true),LEFT);
        state(State.STALE,w.update(0,0,Step.AIM));
        f.set(1,EYE,new V(0,65,12.001));state(State.STALE,w.update(1,1,Step.AIM));
        f.set(2,EYE,LEFT);f.loaded=false;state(State.STALE,w.update(2,2,Step.AIM));f.loaded=true;
        f.set(3,EYE,LEFT);f.changed=true;state(State.STALE,w.update(3,3,Step.AIM));f.changed=false;
        f.set(4,EYE,LEFT);f.b=new Input(mage(4,EYE,PlayerClass.MAGE,OTHER,SESSION,BOND,true),LEFT);
        state(State.STALE,w.update(4,4,Step.AIM));
        f.set(5,EYE,LEFT);state(State.WINDUP,w.update(5,5,Step.AIM));
        f.set(10,EYE,RIGHT);state(State.INVALID,w.update(6,10,Step.FINISH));
        f.set(11,EYE,RIGHT);eq(new Result(State.PLACED,new Focus(7,LEFT,11,191)),w.update(7,11,Step.FINISH));
        f.set(12,new V(0,65,-2),null);state(State.CURRENT,w.update(8,12,Step.VALIDATE));
        f.set(13,EYE,RIGHT);state(State.COOLDOWN,w.update(9,13,Step.AIM));
        f.set(131,EYE,RIGHT);state(State.WINDUP,w.update(10,131,Step.AIM));
        f.set(137,EYE,LEFT);eq(new Result(State.PLACED,new Focus(11,RIGHT,137,317)),w.update(11,137,Step.FINISH));
        f.set(138,EYE,null);eq(new Result(State.CURRENT,new Focus(11,RIGHT,137,317)),w.update(12,138,Step.VALIDATE));
        f.set(139,EYE,null);f.blocked=true;state(State.NO_FOCUS,w.update(13,139,Step.VALIDATE));f.blocked=false;
        f.set(140,EYE,null);state(State.NO_FOCUS,w.update(14,140,Step.VALIDATE));
        state(State.REPLAY,w.update(14,140,Step.VALIDATE));
        f.set(257,EYE,LEFT);state(State.WINDUP,w.update(15,257,Step.AIM));
        f.set(264,EYE,LEFT);state(State.INVALID,w.update(16,264,Step.FINISH));
        f.set(265,EYE,LEFT);state(State.WINDUP,w.update(17,265,Step.AIM));
        f.set(271,EYE,LEFT);state(State.PLACED,w.update(18,271,Step.FINISH));
        f.set(272,new V(0,65,-2.001),null);state(State.NO_FOCUS,w.update(19,272,Step.VALIDATE));
        f.set(391,EYE,LEFT);state(State.WINDUP,w.update(20,391,Step.AIM));
        f.set(397,EYE,LEFT);state(State.PLACED,w.update(21,397,Step.FINISH));
        f.set(576,EYE,null);state(State.CURRENT,w.update(22,576,Step.VALIDATE));
        f.set(577,EYE,null);state(State.NO_FOCUS,w.update(23,577,Step.VALIDATE));
        f.set(578,EYE,LEFT);state(State.WINDUP,w.update(24,578,Step.AIM));
        f.set(584,EYE,LEFT);state(State.PLACED,w.update(25,584,Step.FINISH));
        f.set(585,EYE,null);f.a=new Input(mage(585,EYE,PlayerClass.MAGE,OWNER,SESSION,new Object(),true),null);f.b=f.a;
        state(State.NO_FOCUS,w.update(26,585,Step.VALIDATE));
        f.set(704,EYE,LEFT);state(State.WINDUP,w.update(27,704,Step.AIM));
        f.set(710,EYE,LEFT);var placed=w.update(28,710,Step.FINISH);state(State.PLACED,placed);
        var exact=placed.focus();var equalCopy=new Focus(exact.generation(),exact.at(),exact.created(),exact.expires());
        f.set(711,EYE,null);eq(false,w.consumeExact(29,711,equalCopy));eq(true,w.consumeExact(30,711,exact));state(State.NO_FOCUS,w.update(31,711,Step.VALIDATE));eq(false,w.consumeExact(32,711,exact));
        w.revoke();state(State.OFF,w.update(33,712,Step.AIM));
        System.out.println("PASS F014 Wicklight exact cast, cooldown, lifetime, LOS, replacement and lifecycle");
    }
}
