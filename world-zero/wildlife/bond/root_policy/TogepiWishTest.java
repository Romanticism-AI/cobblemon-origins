package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.TogepiWish.*;
import static origins.partybond.root.PidgeyKeenEye.V;
public final class TogepiWishTest {
    static final UUID OWNER=new UUID(29,1),PET_ID=new UUID(29,2),ALLY_ID=new UUID(29,3),OTHER=new UUID(29,4);
    static final Object SERVER=new Object(),WORLD=new Object(),ACTOR=new Object(),SESSION=new Object(),POKEPARTY=new Object(),
        PET=new Object(),ALLY=new Object(),ALLY_SESSION=new Object(),ALLY_LIFE=new Object(),PARTY=new Object(),ROOM=new Object(),
        LIFE_OBJ=new Object(),REV=new Object(),BOND=new Object(),CONSENT=new Object(),RAY=new Object(),HEALTH=new Object();
    static final V EYE=new V(0,66,0);
    static Frame f(int tick,boolean self,UUID targetId,Object session,boolean yes,boolean alive,double range){
        var r=new Read(SERVER,WORLD,ACTOR,SESSION,POKEPARTY,PET,tick,OWNER,OWNER,OWNER,PET_ID,"cobblemon:togepi",true,true,true,true);
        var p=new Priest(r,PlayerClass.PRIEST,true,PET_ID,BOND,LIFE_OBJ,REV,PARTY,ROOM,EYE,true,true);
        return new Frame(p,new Recipient(targetId,self?ACTOR:ALLY,self?SESSION:session,self?LIFE_OBJ:ALLY_LIFE,
            PARTY,ROOM,CONSENT,new V(0,66,range),true,alive,yes));
    }
    static Frame ally(int tick,double range){return f(tick,false,ALLY_ID,ALLY_SESSION,true,true,range);}
    static Frame solo(int tick){return f(tick,true,OWNER,SESSION,false,true,0);}
    static class Fixture implements Host {
        Frame a,b;int reads,hp=100,max=200,power=100,calls;boolean blocked,uncertain;
        void set(Frame x){a=x;b=x;reads=0;}
        public Frame current(UUID owner,int tick,Step step){eq(OWNER,owner);return reads++==0?a:b;}
        public Ray observeRay(Frame f,int tick){return new Ray(RAY,WORLD,ROOM,ACTOR,f.exactRecipient().actor(),EYE,
            f.exactRecipient().contact(),tick,true,!blocked);}
        public Health observeEffectiveHealthAndPower(Frame f,int tick){
            return new Health(HEALTH,ACTOR,f.exactRecipient().actor(),f.exactRecipient().life(),tick,hp,max,power);
        }
        public Commit settleWishOnce(Plan p){
            if(p.exact()!=b||p.allowFavor()||p.hp()>max-hp||!OWNER.equals(p.owner()))throw new AssertionError();
            calls++;
            if(uncertain)throw new IllegalStateException("ambiguous");
            return Commit.APPLIED;
        }
    }
    static void eq(Object a,Object b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
    static void state(State a,Result b){eq(a,b.state());}
    public static void main(String[] args)throws Exception{
        var roots=RootBondPolicy.readExact(Path.of(args[0]));var catalog=Path.of(args[1]);var h=new Fixture();
        state(State.OFF,TogepiWish.candidateOnly(false,null,null,null,null,null).wish(0,0,Step.AIM));
        try{TogepiWish.candidateOnly(true,roots,SERVER,OWNER,h,Path.of(args[0]));throw new AssertionError("pin");}
        catch(java.io.IOException expected){}
        var v=TogepiWish.candidateOnly(true,roots,SERVER,OWNER,h,catalog);
        h.set(ally(0,10.001));state(State.STALE,v.wish(0,0,Step.AIM));
        h.set(ally(1,10));state(State.WINDUP,v.wish(1,1,Step.AIM));
        h.set(ally(8,10));state(State.NOT_READY,v.wish(2,8,Step.FINISH));
        h.set(ally(9,10));eq(new Result(State.PENDING,49,0),v.wish(3,9,Step.FINISH));
        h.set(ally(48,12));state(State.NOT_READY,v.wish(4,48,Step.RESOLVE));
        h.set(ally(49,12));eq(new Result(State.HEALED,-1,85),v.wish(5,49,Step.RESOLVE));eq(1,h.calls);
        state(State.REPLAY,v.wish(5,49,Step.RESOLVE));
        h.set(ally(348,8));state(State.NOT_READY,v.wish(6,348,Step.AIM));
        h.set(ally(349,8));state(State.WINDUP,v.wish(7,349,Step.AIM));
        h.set(ally(357,8));state(State.PENDING,v.wish(8,357,Step.FINISH));
        h.set(f(397,false,OTHER,ALLY_SESSION,true,true,8));state(State.STALE,v.wish(9,397,Step.RESOLVE));
        h.set(ally(397,8));state(State.NOT_READY,v.wish(10,397,Step.RESOLVE));eq(1,h.calls);
        h.set(ally(697,8));state(State.WINDUP,v.wish(11,697,Step.AIM));
        h.set(ally(705,8));state(State.PENDING,v.wish(12,705,Step.FINISH));
        h.set(f(745,false,ALLY_ID,ALLY_SESSION,false,true,8));state(State.STALE,v.wish(13,745,Step.RESOLVE));
        h.set(ally(1045,8));state(State.WINDUP,v.wish(14,1045,Step.AIM));
        h.set(ally(1053,8));state(State.PENDING,v.wish(15,1053,Step.FINISH));
        h.set(ally(1093,12.001));state(State.STALE,v.wish(16,1093,Step.RESOLVE));
        h.set(solo(1393));state(State.WINDUP,v.wish(17,1393,Step.AIM));
        h.set(solo(1401));state(State.PENDING,v.wish(18,1401,Step.FINISH));
        h.set(solo(1441));eq(new Result(State.HEALED,-1,60),v.wish(19,1441,Step.RESOLVE));
        h.set(ally(1741,8));state(State.WINDUP,v.wish(20,1741,Step.AIM));
        h.set(ally(1749,8));state(State.PENDING,v.wish(21,1749,Step.FINISH));
        h.set(f(1789,false,ALLY_ID,ALLY_SESSION,true,false,8));state(State.STALE,v.wish(22,1789,Step.RESOLVE));
        h.set(ally(2089,8));state(State.WINDUP,v.wish(23,2089,Step.AIM));
        h.set(ally(2097,8));state(State.PENDING,v.wish(24,2097,Step.FINISH));
        h.set(ally(2137,8));h.hp=198;eq(new Result(State.HEALED,-1,2),v.wish(25,2137,Step.RESOLVE));eq(3,h.calls);
        h.set(ally(2437,8));state(State.WINDUP,v.wish(26,2437,Step.AIM));
        h.set(ally(2445,8));state(State.PENDING,v.wish(27,2445,Step.FINISH));
        h.set(ally(2485,8));h.hp=200;state(State.EMPTY,v.wish(28,2485,Step.RESOLVE));eq(3,h.calls);
        h.set(ally(2785,8));state(State.WINDUP,v.wish(29,2785,Step.AIM));
        h.set(ally(2793,8));state(State.PENDING,v.wish(30,2793,Step.FINISH));
        h.set(ally(2833,8));h.hp=170;h.uncertain=true;state(State.UNKNOWN,v.wish(31,2833,Step.RESOLVE));
        state(State.OFF,v.wish(32,2834,Step.RESOLVE));eq(4,h.calls);
        System.out.println("PASS F029 exact Wish delayed recipient and effective heal cap without Favor");
    }
}
