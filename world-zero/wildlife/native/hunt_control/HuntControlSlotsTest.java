package origins.hunt.control;

import java.util.UUID;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicReference;
import static origins.hunt.control.HuntControlSlots.*;

final class HuntControlSlotsTest {
    private static int checks;
    private static void need(boolean value){if(!value)throw new AssertionError("case "+(checks+1));checks++;}
    private static Object o(){return new Object();}
    private static UUID id(int x){return new UUID(4,x);}
    private static Scope scope(int i){return new Scope(o(),o(),o(),o(),o(),o(),o(),id(i),id(i+1),id(i+2),id(i+3));}
    private static Scope rewrite(Scope a,int index,Object ref){
        Object[] x={a.server(),a.world(),a.actor(),a.connection(),a.signedSession(),a.entity(),a.specimen(),
            a.deployment(),a.accountId(),a.entityId(),a.specimenId()};
        x[index]=ref;
        return new Scope(x[0],x[1],x[2],x[3],x[4],x[5],x[6],(UUID)x[7],(UUID)x[8],(UUID)x[9],(UUID)x[10]);
    }

    public static void main(String[] args)throws InterruptedException {
        var a=scope(100);
        var b=scope(200);
        var c=scope(300);
        var d=scope(400);
        need(reserve(null,a)==null&&reserve(Kind.FROSTPINE_WARNING,null)==null);
        for(int j=0;j<11;j++)need(reserve(Kind.FROSTPINE_WARNING,rewrite(a,j,null))==null);
        need(reserve(Kind.FROSTPINE_WARNING,rewrite(a,8,new UUID(0,0)))==null);
        need(reserve(Kind.FROSTPINE_WARNING,rewrite(a,5,a.actor()))==null);
        need(reserve(Kind.FROSTPINE_WARNING,rewrite(a,8,a.entityId()))==null);
        need(!current(null)&&!beginEffect(null));
        markClosing(null);finishRelease(null);endEffect(null);

        var ta=reserve(Kind.FROSTPINE_WARNING,a);
        need(ta!=null&&current(ta));
        need(reserve(Kind.FROSTPINE_WARNING,b)==null);
        for(int j=2;j<=6;j++){
            Object[] x={a.actor(),a.connection(),a.signedSession(),a.entity(),a.specimen()};
            need(reserve(Kind.RUSHWATER_PURSUIT,rewrite(b,j,x[j-2]))==null);
        }
        need(reserve(Kind.RUSHWATER_PURSUIT,rewrite(b,8,a.accountId()))==null); // exact profile on new socket/instance
        need(reserve(Kind.RUSHWATER_PURSUIT,rewrite(b,9,a.entityId()))==null);
        need(reserve(Kind.RUSHWATER_PURSUIT,rewrite(b,10,a.specimenId()))==null);
        need(reserve(Kind.RUSHWATER_PURSUIT,rewrite(b,9,a.specimenId()))==null);
        need(reserve(Kind.RUSHWATER_PURSUIT,rewrite(b,10,a.entityId()))==null);
        var tb=reserve(Kind.RUSHWATER_PURSUIT,b); var tc=reserve(Kind.EMBER_REFUGE,c); var td=reserve(Kind.SNOWCAP_REST,d);
        need(tb!=null&&tc!=null&&td!=null);
        need(reserve(Kind.SNOWCAP_REST,scope(500))==null);
        var icewash=scope(550);
        need(reserve(Kind.ICEWASH_BRACE,rewrite(icewash,10,d.specimenId()))==null);
        var ice=reserve(Kind.ICEWASH_BRACE,icewash);
        need(ice!=null&&current(ice));
        need(reserve(Kind.ICEWASH_BRACE,scope(570))==null);
        var backswale=scope(580);
        need(reserve(Kind.BACKSWALE_CRY,rewrite(backswale,8,icewash.accountId()))==null);
        var quiet=reserve(Kind.BACKSWALE_CRY,backswale);
        need(quiet!=null&&current(quiet));
        need(reserve(Kind.BACKSWALE_CRY,scope(590))==null);
        var ledge=scope(610);
        need(reserve(Kind.FROSTPINE_CHIME,rewrite(ledge,9,backswale.specimenId()))==null);
        var bell=reserve(Kind.FROSTPINE_CHIME,ledge);
        need(bell!=null&&current(bell));
        need(reserve(Kind.FROSTPINE_CHIME,scope(630))==null);
        var bench=scope(650);
        need(reserve(Kind.CALCITE_GLINT,rewrite(bench,2,ledge.actor()))==null);
        var glint=reserve(Kind.CALCITE_GLINT,bench);
        need(glint!=null&&current(glint));
        need(reserve(Kind.CALCITE_GLINT,scope(670))==null);
        var fold=scope(680);
        need(reserve(Kind.HUSHSTONE_WITHDRAWAL,rewrite(fold,10,bench.entityId()))==null);
        var withdraw=reserve(Kind.HUSHSTONE_WITHDRAWAL,fold);
        need(withdraw!=null&&current(withdraw));
        need(reserve(Kind.HUSHSTONE_WITHDRAWAL,scope(694))==null);
        var receiver=scope(710);
        need(reserve(Kind.RECEIVER_HOOT,rewrite(receiver,8,fold.accountId()))==null);
        var hoot=reserve(Kind.RECEIVER_HOOT,receiver);
        need(hoot!=null&&current(hoot));
        need(reserve(Kind.RECEIVER_HOOT,scope(730))==null);
        var meleeScope=scope(760);
        need(reserve(Kind.RUSHWATER_MELEE,rewrite(meleeScope,9,b.entityId()))==null);
        var melee=reserve(Kind.RUSHWATER_MELEE,meleeScope);
        need(melee!=null&&current(melee));
        need(reserve(Kind.RUSHWATER_MELEE,scope(780))==null);
        var shellScope=scope(800);
        need(reserve(Kind.REEDGLASS_ARON,rewrite(shellScope,8,meleeScope.accountId()))==null);
        need(reserve(Kind.REEDGLASS_ARON,rewrite(shellScope,10,icewash.specimenId()))==null);
        var shell=reserve(Kind.REEDGLASS_ARON,shellScope);
        need(shell!=null&&current(shell));
        need(reserve(Kind.REEDGLASS_ARON,scope(820))==null);
        need(beginEffect(shell));
        markClosing(shell);
        finishRelease(shell);
        need(reserve(Kind.ICEWASH_BRACE,shellScope)==null);
        endEffect(shell);
        var shellRetry=reserve(Kind.REEDGLASS_ARON,shellScope);
        need(shellRetry!=null);
        var frostScope=scope(840);
        need(reserve(Kind.WHITEOUT_SNORUNT,rewrite(frostScope,8,shellScope.accountId()))==null);
        need(reserve(Kind.WHITEOUT_SNORUNT,rewrite(frostScope,9,meleeScope.entityId()))==null);
        var frost=reserve(Kind.WHITEOUT_SNORUNT,frostScope);
        need(frost!=null&&current(frost));
        need(reserve(Kind.WHITEOUT_SNORUNT,scope(860))==null);
        var coilScope=scope(880);
        need(reserve(Kind.ASHFORD_EKANS,rewrite(coilScope,8,frostScope.accountId()))==null);
        var coil=reserve(Kind.ASHFORD_EKANS,coilScope);
        need(coil!=null&&current(coil));
        need(reserve(Kind.ASHFORD_EKANS,scope(900))==null);
        var starScope=scope(920);
        need(reserve(Kind.MORAINE_STARLY,rewrite(starScope,8,coilScope.accountId()))==null);
        var star=reserve(Kind.MORAINE_STARLY,starScope);
        need(star!=null&&current(star));need(reserve(Kind.MORAINE_STARLY,scope(940))==null);
        finishRelease(star);
        finishRelease(coil);
        finishRelease(frost);
        finishRelease(shellRetry);
        finishRelease(melee);
        finishRelease(hoot);finishRelease(withdraw);finishRelease(glint);finishRelease(bell);finishRelease(quiet);finishRelease(ice);finishRelease(tb);finishRelease(tc);finishRelease(td);

        need(beginEffect(ta)&&!beginEffect(ta)); // no recursive effect
        var offthread=new AtomicBoolean();
        var external=new Thread(()->{
            endEffect(ta); // another thread must not clear an already-committed writer
            markClosing(ta);
            finishRelease(ta);
            offthread.set(!current(ta)&&!beginEffect(ta)&&reserve(Kind.EMBER_REFUGE,rewrite(b,8,a.accountId()))==null);
        });
        external.start();external.join();
        need(offthread.get());
        need(reserve(Kind.FROSTPINE_WARNING,b)==null); // pending committed writer, even though stop requested
        endEffect(ta);
        var newSeat=reserve(Kind.EMBER_REFUGE,rewrite(b,8,a.accountId()));
        need(newSeat!=null&&current(newSeat)&&!current(ta));
        finishRelease(ta);
        need(current(newSeat)); // stale close cannot burn rejoin
        markClosing(newSeat);
        need(!current(newSeat)&&!beginEffect(newSeat));
        need(reserve(Kind.RUSHWATER_PURSUIT,a)==null);
        finishRelease(newSeat);
        var released=reserve(Kind.RUSHWATER_PURSUIT,a);
        need(released!=null);
        need(beginEffect(released));
        markClosing(released);
        endEffect(released);
        // Closing alone never releases in quarantine: a path stop still needs a native proof.
        need(reserve(Kind.EMBER_REFUGE,a)==null);
        finishRelease(released);

        var latch=new CountDownLatch(1);
        var left=new AtomicReference<Ticket>();
        var right=new AtomicReference<Ticket>();
        Thread t1=new Thread(()->reserveOn(latch,left,Kind.EMBER_REFUGE,a));
        Thread t2=new Thread(()->reserveOn(latch,right,Kind.SNOWCAP_REST,rewrite(d,10,a.specimenId())));
        t1.start();t2.start();latch.countDown();t1.join();t2.join();
        need((left.get()==null)!=(right.get()==null));
        finishRelease(left.get());finishRelease(right.get());
        var finalTicket=reserve(Kind.FROSTPINE_WARNING,a);
        need(finalTicket!=null&&current(finalTicket));
        finishRelease(finalTicket);
        System.out.println(checks+" exact shared hunt occupancy, concurrent reservations and teardown assertions passed");
    }
    private static void reserveOn(CountDownLatch start,AtomicReference<Ticket> result,Kind kind,Scope s){
        try{start.await();result.set(reserve(kind,s));}
        catch(InterruptedException e){throw new AssertionError(e);}
    }
}
