package origins.partybond.root;
import java.util.concurrent.atomic.AtomicBoolean;
import static origins.partybond.root.WarriorBracedGuardPermit.*;
public final class PrivateWarriorBracedGuardWriterTest{
    private static final Object W=new Object(),P=new Object(),H=new Object(),S=new Object(),A=new Object(),O=new Object();
    private static void check(boolean b){if(!b)throw new AssertionError();}
    private static Cast c(long id,int t){return new Cast(W,P,H,S,A,O,id,t,1,2,1,180,true,true);}
    public static void main(String[] args)throws Exception{
        check(PrivateWarriorBracedGuardWriter.arm(false,null,null,null,null,null,null)==null);
        check(PrivateWarriorBracedGuardWriter.arm(true,null,null,null,null,null,null)==null);
        check(DURATION_TICKS==60&&AMPLIFIER==0&&ORIGINAL_RECOVERY_TICKS==180);
        var p=new WarriorBracedGuardPermit();
        var effects=new java.util.concurrent.atomic.AtomicInteger();
        ExactWriter write=()->{effects.incrementAndGet();return true;};
        var a=c(1,1);
        check(p.settle(a,new Cast(W,P,H,S,A,O,1,1,6,2,1,180,true,true),false,write)==Result.INVALID);
        var b=new Cast(W,P,H,S,A,O,1,1,1,2,2,180,true,true);
        check(p.settle(b,b,false,write)==Result.INVALID);
        var d=new Cast(W,P,H,S,A,O,1,1,1,2,1,160,true,true);
        check(p.settle(d,d,false,write)==Result.INVALID);
        var noSuppression=new Cast(W,P,H,S,A,O,1,1,1,2,1,180,true,false);
        check(p.settle(noSuppression,noSuppression,false,write)==Result.INVALID);
        var forged=new Cast(W,P,H,new Object(),A,O,1,1,1,2,1,180,true,true);
        check(p.settle(a,forged,false,write)==Result.INVALID);
        check(p.settle(a,a,true,write)==Result.RESISTANCE_PRESENT);check(p.settle(a,a,false,write)==Result.REPLAY);
        var g=c(2,2);var offThread=new AtomicBoolean(false);
        var worker=new Thread(()->offThread.set(p.settle(g,g,false,write)==Result.CLOSED));
        worker.start();worker.join();check(offThread.get()&&effects.get()==0);
        check(p.settle(g,g,false,()->{check(p.settle(c(3,2),c(3,2),false,write)==Result.CLOSED);return write.applyReviewedStockEffect();})
              ==Result.APPLIED&&effects.get()==1);
        check(p.settle(g,g,false,write)==Result.REPLAY);
        var old=c(3,1);check(p.settle(old,old,false,write)==Result.REPLAY);
        var clear=c(3,3);check(p.settle(clear,clear,false,()->false)==Result.NATIVE_REFUSED);
        check(p.settle(clear,clear,false,write)==Result.REPLAY);
        var amb=c(4,4);
        check(p.settle(amb,amb,false,()->{throw new IllegalStateException("unknown native outcome");})==Result.AMBIGUOUS_RETIRED);
        check(p.settle(c(5,5),c(5,5),false,write)==Result.CLOSED&&effects.get()==1);
        System.out.println("PASS verified vanilla Braced Guard gate one 60t application, no overwrite/replay or role-B fallback");
    }
}
