package origins.partybond.root;
import static origins.partybond.root.WarriorGuardInputWindow.*;
public final class PrivateWarriorGuardTriggerTest {
    static void check(boolean okay){if(!okay)throw new AssertionError();}
    static final Object B=new Object(), O=new Object(), P=new Object(), W=new Object(), S=new Object();
    static Request request(int t){return new Request(B,O,P,P,W,S,1,1,true,true,true,t);}
    public static void main(String[] args)throws Exception{
        check(PrivateWarriorGuardTrigger.arm(false,null,null,null,null,null)==null);
        check(PrivateWarriorGuardTrigger.arm(true,null,null,null,null,null)==null);
        check(FrostpineGuardCourt.witnessCount()==79);
        check(FrostpineGuardCourt.playerPosition(-1293.5,105,-454.5));
        check(!FrostpineGuardCourt.playerPosition(-1293.8,105,-454.5));
        check(!FrostpineGuardCourt.playerPosition(-1293.5,106,-454.5));
        check(FrostpineGuardCourt.anchorPosition(-1294.5,105,-446.5));
        check(!FrostpineGuardCourt.anchorPosition(-1294.5,105,-445.8));
        var x=new WarriorGuardInputWindow(B,O,P,W,S,0);
        check(x.accept(request(0),1,true)==-1);
        check(x.accept(request(0),0,false)==-1);
        check(x.accept(new Request(B,new Object(),P,P,W,S,1,1,true,true,true,0),0,true)==-1);
        check(x.accept(new Request(B,O,P,P,W,S,1,1,true,true,false,0),0,true)==-1);
        check(x.accept(new Request(B,O,new Object(),P,W,S,1,1,true,true,true,0),0,true)==-1);
        check(x.accept(new Request(B,O,P,P,W,new Object(),1,1,true,true,true,0),0,true)==-1);
        check(x.accept(new Request(B,O,P,P,W,S,1,1,false,true,true,0),0,true)==-1);
        check(x.accept(new Request(B,O,P,P,W,S,1,1,true,false,true,0),0,true)==-1);
        check(x.accept(new Request(B,O,P,P,W,S,1,0,true,true,true,0),0,true)==-1);
        check(x.accept(request(0),0,true)==1);
        check(x.accept(request(0),0,true)==-1);check(x.decrement(0,180)==180);
        check(x.decrement(1,180)==179);check(x.decrement(1,179)==179);
        check(x.accept(request(1),179,true)==-1);check(x.accept(request(0),0,true)==-1);
        var rearmed=new WarriorGuardInputWindow(B,O,P,W,S,1);
        check(rearmed.accept(request(1),179,true)==-1);check(rearmed.decrement(1,179)==179);
        check(rearmed.decrement(2,179)==178);
        var foreign=new java.util.concurrent.atomic.AtomicLong(-2);
        var th=new Thread(()->foreign.set(x.accept(request(2),0,true)));
        th.start();th.join();check(foreign.get()==-1);
        check(x.accept(request(182),0,true)==2);check(x.decrement(182,180)==180);
        x.close();check(x.accept(request(183),0,true)==-1&&x.decrement(183,180)==180);
        System.out.println("PASS native trigger provenance, exact baked court, persistent cooldown and lock negatives");
    }
}
