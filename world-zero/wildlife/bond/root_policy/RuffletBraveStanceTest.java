package origins.partybond.root;
import java.util.UUID;
import static origins.partybond.root.RuffletBraveStance.*;
public final class RuffletBraveStanceTest {
    private static void ok(boolean v){if(!v)throw new AssertionError();}
    private static Attack attack(Scope scope,int tick){return new Attack(UUID.randomUUID(),new Object(),new Object(),new Object(),scope,tick);}
    public static void main(String[] ignored)throws Exception{
        var s=new Scope(new Object(),new Object(),new Object(),new Object(),UUID.randomUUID(),new Object());
        var p=new RuffletBraveStance(true);var cue=new Object();
        ok(new RuffletBraveStance(false).arm(s,cue,0)==Arm.OFF);
        ok(p.arm(s,cue,10)==Arm.ARMED&&p.arm(s,cue,10)==Arm.REPLAY);
        ok(p.arm(s,new Object(),11)==Arm.COOLDOWN);
        ok(frontal(1,0,1,0)&&frontal(1,0,1,1.7)&&!frontal(1,0,1,1.8)&&!frontal(1,0,-1,0)&&!frontal(1,0,0,0));
        var rear=attack(s,11);ok(p.offer(rear,false,10,20,0)==null&&p.offer(rear,true,10,20,0)==null);
        var a=attack(s,12);var guard=p.offer(a,true,10,20,0);
        ok(guard!=null&&guard.reduced()<10&&10d-guard.reduced()<=1.5);
        var external=new java.util.concurrent.atomic.AtomicBoolean(true);
        Thread.ofPlatform().start(()->external.set(p.finish(guard,a,12,0))).join();ok(!external.get());
        ok(p.finish(guard,a,12,0)&&p.offer(a,true,10,20,0)==null);
        var second=attack(s,59);var again=p.offer(second,true,4,20,2);
        ok(again!=null&&p.finish(again,second,19,0));
        ok(p.offer(attack(s,60),true,4,20,0)==null);
        ok(p.arm(s,new Object(),269)==Arm.COOLDOWN&&p.arm(s,new Object(),270)==Arm.ARMED);
        var other=new Scope(s.session(),s.life(),new Object(),s.bond(),s.rufflet(),s.room());
        ok(p.offer(attack(other,270),true,4,20,0)==null);
        var nested=attack(s,271);ok(p.offer(nested,true,8,20,0)!=null&&p.offer(attack(s,271),true,8,20,0)==null);
        ok(p.arm(s,new Object(),600)==Arm.OFF);
        var q=new RuffletBraveStance(true);ok(q.arm(s,new Object(),0)==Arm.ARMED);
        var edge=attack(s,1);var receipt=q.offer(edge,true,10,20,0);ok(!q.finish(receipt,edge,10,0)); // unmitigated loss
        ok(q.arm(s,new Object(),260)==Arm.OFF);
        System.out.println("PASS F019 Brave Stance exact timing/arc, multiple frontal hits, reduced readback, lifecycle and replay fences");
    }
}
