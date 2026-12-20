package origins.partybond.root;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.RattataSuckerPunch.*;

public final class RattataSuckerPunchTest {
    private static final Object SERVER=new Object(),WORLD=new Object(),PLAYER=new Object(),SESSION=new Object(),
        PARTY=new Object(),RAT=new Object(),BOND=new Object(),ROOM=new Object(),FOE=new Object(),WINDUP=new Object();
    private static final UUID ACCOUNT=new UUID(6,1),MON=new UUID(6,2),WRONG=new UUID(6,3);

    private static Witness state(int tick,PlayerClass role,Object target,Object windup,Phase phase,boolean aimed,
                                 boolean hostile,UUID nativeOwner,Object session,Object room,Object bond,UUID bondedMon) {
        var read=new Read(SERVER,WORLD,PLAYER,session,PARTY,RAT,tick,ACCOUNT,ACCOUNT,nativeOwner,MON,
            "cobblemon:rattata",true,true,true,true);
        return new Witness(read,role,bond,bondedMon,room,target,windup,phase,hostile,aimed);
    }
    private static Witness exact(int tick,Object windup,Phase phase) {
        return state(tick,PlayerClass.ROGUE,FOE,windup,phase,true,true,ACCOUNT,SESSION,ROOM,BOND,MON);
    }
    private static final class Receiver implements Host {
        Witness before,after;
        int reads,hits;
        boolean refuse,throwAfter;
        Effect effect;
        Receiver(Witness before){this(before,before);}
        Receiver(Witness before,Witness after){this.before=before;this.after=after;}
        public Witness current(){return reads++==0?before:after;}
        public boolean confirm(Witness exact,Effect next) {
            if(refuse)return false;
            if(exact!=after)throw new AssertionError("sink did not receive last complete read");
            hits++;effect=next;
            if(throwAfter)throw new IllegalStateException("ambiguous write");
            return true;
        }
    }
    private static void is(Outcome expect,Outcome got){if(expect!=got)throw new AssertionError(expect+" != "+got);}
    private static void check(boolean ok,String message){if(!ok)throw new AssertionError(message);}
    static void verify(RootBondPolicy roots) throws Exception {
        var p=RattataSuckerPunch.candidateOnly(true,roots,SERVER,ACCOUNT);
        var r=new Receiver(exact(9,WINDUP,Phase.WINDUP));
        is(Outcome.OFF,RattataSuckerPunch.candidateOnly(false,null,null,null).cast(1,9,MON,r));
        var result=new java.util.concurrent.atomic.AtomicReference<Outcome>();
        Thread.ofPlatform().start(()->result.set(p.cast(1,9,MON,r))).join();
        is(Outcome.OFF,result.get());check(r.reads==0,"off-thread/off touched host");
        is(Outcome.INVALID,p.cast(1,-1,MON,r));
        long i=1;
        for(var phase:new Phase[]{Phase.IDLE,Phase.RELEASED,Phase.RECOVERY}) {
            var fail=new Receiver(exact(9,WINDUP,phase));
            is(Outcome.NOT_IN_WINDUP,p.cast(i++,9,MON,fail));check(fail.hits==0,"wrong phase damage");
        }
        is(Outcome.NOT_IN_WINDUP,p.cast(i++,9,MON,new Receiver(exact(9,null,Phase.WINDUP))));
        for(var wrong:new Witness[]{
            state(9,PlayerClass.MAGE,FOE,WINDUP,Phase.WINDUP,true,true,ACCOUNT,SESSION,ROOM,BOND,MON),
            state(9,PlayerClass.ROGUE,FOE,WINDUP,Phase.WINDUP,false,true,ACCOUNT,SESSION,ROOM,BOND,MON),
            state(9,PlayerClass.ROGUE,FOE,WINDUP,Phase.WINDUP,true,false,ACCOUNT,SESSION,ROOM,BOND,MON),
            state(9,PlayerClass.ROGUE,FOE,WINDUP,Phase.WINDUP,true,true,WRONG,SESSION,ROOM,BOND,MON),
            state(9,PlayerClass.ROGUE,FOE,WINDUP,Phase.WINDUP,true,true,ACCOUNT,SESSION,ROOM,BOND,WRONG)
        }) {
            var fail=new Receiver(wrong);
            is(Outcome.INELIGIBLE,p.cast(i++,9,MON,fail));check(fail.hits==0,"ineligible damage");
        }
        for(var swapped:new Witness[]{
            exact(9,WINDUP,Phase.RELEASED),exact(9,new Object(),Phase.WINDUP),
            state(9,PlayerClass.ROGUE,new Object(),WINDUP,Phase.WINDUP,true,true,ACCOUNT,SESSION,ROOM,BOND,MON),
            state(9,PlayerClass.ROGUE,FOE,WINDUP,Phase.WINDUP,true,true,ACCOUNT,new Object(),ROOM,BOND,MON),
            state(9,PlayerClass.ROGUE,FOE,WINDUP,Phase.WINDUP,true,true,ACCOUNT,SESSION,new Object(),BOND,MON),
            state(9,PlayerClass.ROGUE,FOE,WINDUP,Phase.WINDUP,true,true,ACCOUNT,SESSION,ROOM,new Object(),MON)
        }) {
            var fail=new Receiver(exact(9,WINDUP,Phase.WINDUP),swapped);
            is(Outcome.STALE,p.cast(i++,9,MON,fail));check(fail.hits==0,"stale hit");
        }
        var blocked=new Receiver(exact(9,WINDUP,Phase.WINDUP));blocked.refuse=true;
        is(Outcome.REFUSED,p.cast(i++,9,MON,blocked));check(blocked.hits==0,"refusal mutated");
        is(Outcome.HIT,p.cast(i++,9,MON,r));check(r.hits==1&&r.effect==Effect.SUCKER_PUNCH_DARK_DIRECT_PVE,"wrong effect");
        is(Outcome.REPLAY,p.cast(i-1,9,MON,r));
        is(Outcome.REPLAY,p.cast(i++,9,MON,r));check(r.hits==1,"same native windup hit twice");
        for(int n=1;n<MAX_CONFIRMED_WINDUPS;n++)
            is(Outcome.HIT,p.cast(i++,9,MON,new Receiver(exact(9,new Object(),Phase.WINDUP))));
        is(Outcome.OFF,p.cast(i,9,MON,new Receiver(exact(9,new Object(),Phase.WINDUP))));
        var unsafe=RattataSuckerPunch.candidateOnly(true,roots,SERVER,ACCOUNT);
        var ambiguous=new Receiver(exact(9,WINDUP,Phase.WINDUP));ambiguous.throwAfter=true;
        is(Outcome.OFF,unsafe.cast(1,9,MON,ambiguous));
        is(Outcome.OFF,unsafe.cast(2,9,MON,ambiguous));check(ambiguous.hits==1,"ambiguous sink retried");
        var revoked=RattataSuckerPunch.candidateOnly(true,roots,SERVER,ACCOUNT);revoked.revoke();
        is(Outcome.OFF,revoked.cast(1,9,MON,r));
    }
    public static void main(String[] args) throws Exception {
        verify(RootBondPolicy.readExact(Path.of(args[0])));
        System.out.println("F006 Sucker Punch: current scoped windup, exact Rattata Bond, one Dark direct hit and refusals PASS");
    }
}
