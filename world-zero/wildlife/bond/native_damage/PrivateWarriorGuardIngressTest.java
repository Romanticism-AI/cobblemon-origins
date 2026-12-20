package origins.partybond.root;
import static origins.partybond.root.WarriorGuardHitCorrelation.*;
public final class PrivateWarriorGuardIngressTest {
    static void check(boolean b){if(!b)throw new AssertionError();}
    private static final Object S=new Object(),W=new Object(),P=new Object(),ENEMY=new Object(),SRC=new Object(),
      HANDLER=new Object(),SESSION=new Object(),AUTH=new Object(),CAST=new Object();
    static Scope scope(int tick,long ordinal){return new Scope(S,W,P,ENEMY,SRC,HANDLER,SESSION,AUTH,CAST,ordinal,tick,45,true);}
    public static void main(String[] args)throws Exception{
        check(PrivateWarriorGuardIngress.arm(false,null,null,null,null,null,null,null)==null);
        check(PrivateWarriorGuardIngress.arm(true,null,null,null,null,null,null,null)==null);
        check(angle(0,0,1)==0&&Math.abs(angle(0,1,0)-90)<1e-8&&angle(0,0,-1)==180);
        check(angle(90,-1,0)==0&&Double.isNaN(angle(0,0,0)));
        var c=new WarriorGuardHitCorrelation();var a=scope(0,1);
        check(c.begin(a,20,5));check(c.expected(0,P,SRC));
        check(c.finish(0,P,SRC,a,17,5,3,false).actualLoss()==3);
        check(c.finish(0,P,SRC,a,17,5,3,false)==null);check(!c.begin(scope(0,2),20,5));
        check(!c.begin(scope(1,1),20,5));check(c.begin(scope(1,2),20,5));
        c.interferingAllow(1,P);check(!c.expected(1,P,SRC));check(!c.begin(scope(1,3),20,5));
        check(c.begin(scope(2,3),20,5));check(!c.expected(2,P,new Object()));check(!c.expected(2,P,SRC));
        check(c.begin(scope(3,4),20,5));check(c.finish(3,P,SRC,scope(3,4),19,5,1,true)==null);
        check(c.begin(scope(4,5),20,5));check(c.finish(4,P,SRC,scope(4,5),20,5,1,false)==null);
        check(c.begin(scope(5,6),20,5));check(c.finish(5,P,SRC,scope(5,6),0,5,20,false)==null);
        check(c.begin(scope(6,7),20,5));check(c.finish(6,P,SRC,scope(6,7),12,5,1,false)==null);
        check(c.begin(scope(7,8),20,5));check(c.finish(7,P,SRC,scope(7,8),19,6,1,false)==null);
        check(c.begin(scope(8,9),20,5));
        var replaced=new Scope(S,W,P,ENEMY,SRC,HANDLER,new Object(),AUTH,CAST,9,8,45,true);
        check(c.finish(8,P,SRC,replaced,19,5,1,false)==null);
        check(c.begin(scope(9,10),20,5));check(c.finish(10,P,SRC,scope(10,10),19,5,1,false)==null);
        check(!c.begin(scope(11,11),Float.NaN,5));var hostileAngle=new Scope(S,W,P,ENEMY,SRC,HANDLER,SESSION,AUTH,CAST,11,11,55.1,true);
        check(!c.begin(hostileAngle,20,5));var otherThread=new java.util.concurrent.atomic.AtomicBoolean(true);
        var other=new Thread(()->otherThread.set(c.begin(scope(11,11),20,5)));other.start();other.join();check(!otherThread.get());
        check(c.begin(scope(11,11),20,5));c.close();check(!c.expected(11,P,SRC));
        System.out.println("PASS pinned Warrior ingress closed factory and exact sole positive frontal hit receipt");
    }
}
