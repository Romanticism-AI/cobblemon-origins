package origins.partybond.root;
import java.util.UUID;
import java.util.List;
import static origins.partybond.root.PrivateMitigationArbiter.*;
public final class PrivateMitigationArbiterTest{
    private static final Object S=new Object(),W=new Object(),A=new Object(),SESSION=new Object(),L=new Object(),P=new Object(),ROOM=new Object();
    private static void ok(boolean b){if(!b)throw new AssertionError();}
    private static Frame frame(List<Writer> writers){return new Frame(S,W,A,SESSION,L,P,ROOM,new Object(),new Object(),UUID.randomUUID(),10,writers);}
    private static final class Sink implements Writer{
        final Root root;float result;int before,after,revoked;Runnable reenter;
        Sink(Root root,float result){this.root=root;this.result=result;}
        public Root root(){return root;}
        public float before(Object source,float stock,int t){before++;if(reenter!=null)reenter.run();return result;}
        public void after(Object source,int t){after++;}
        public void revoke(){revoked++;}
    }
    public static void main(String[] ignored)throws Exception{
        var a=new Sink(Root.F016_SHELL_GUARD,6);var b=new Sink(Root.F018_RALTS_WARD,7);
        var f=frame(List.of(a));var off=new PrivateMitigationArbiter(false);
        ok(off.head(f)==Entry.OFF&&off.operand(f,10)==10&&!off.finish(f));
        var c=new PrivateMitigationArbiter(true);var conflicted=frame(List.of(a,b));
        ok(c.head(conflicted)==Entry.CONFLICT&&c.operand(conflicted,10)==10&&c.finish(conflicted)&&a.before==0&&b.before==0);
        ok(c.head(f)==Entry.SELECTED&&c.operand(f,10)==6&&c.finish(f)&&a.before==1&&a.after==1);
        ok(c.head(f)==Entry.REPLAY&&c.operand(f,10)==10&&!c.finish(f));
        var unchanged=new Sink(Root.F019_BRAVE_STANCE,10);var g=frame(List.of(unchanged));
        ok(c.head(g)==Entry.SELECTED&&c.operand(g,10)==10&&c.finish(g)&&unchanged.before==1&&unchanged.after==1);
        var early=frame(List.of(b));ok(c.head(early)==Entry.SELECTED&&c.finish(early)&&b.before==0&&b.after==0);
        var mismatched=frame(List.of(b));ok(c.head(mismatched)==Entry.SELECTED&&c.operand(frame(List.of(b)),10)==10&&c.closed()&&b.revoked==1);
        var n=new PrivateMitigationArbiter(true);var nested=new Sink(Root.F033_IRON_BRACE,7);var q=frame(List.of(nested));
        nested.reenter=()->ok(n.head(frame(List.of(a)))==Entry.OFF);
        ok(n.head(q)==Entry.SELECTED&&n.operand(q,10)==10&&n.closed()&&nested.revoked==1&&nested.after==0);
        var o=new PrivateMitigationArbiter(true);var invalid=new Sink(Root.F016_SHELL_GUARD,Float.NaN);var x=frame(List.of(invalid));
        ok(o.head(x)==Entry.SELECTED&&o.operand(x,10)==10&&o.closed()&&invalid.revoked==1);
        var k=new PrivateMitigationArbiter(true);var good=new Sink(Root.F018_RALTS_WARD,7);var actual=frame(List.of(good));
        ok(k.head(actual)==Entry.SELECTED);
        var external=new java.util.concurrent.atomic.AtomicBoolean(false);
        Thread.ofPlatform().start(()->external.set(k.operand(actual,10)==10&&!k.finish(actual))).join();
        ok(external.get()&&good.before==0&&k.operand(actual,10)==7&&k.finish(actual)&&good.after==1);
        var changed=new PrivateMitigationArbiter(true);var life=new Sink(Root.F019_BRAVE_STANCE,8);var initial=frame(List.of(life));
        ok(changed.head(initial)==Entry.SELECTED&&changed.operand(initial,10)==8);
        var changedLife=new Frame(initial.server(),initial.world(),initial.actor(),initial.session(),new Object(),initial.profile(),initial.room(),initial.source(),initial.operation(),initial.event(),initial.tick(),initial.claims());
        ok(!changed.finish(changedLife)&&life.after==0&&life.revoked==1);
        var dup=new PrivateMitigationArbiter(true);var d=frame(List.of(good,good));
        ok(dup.head(d)==Entry.CONFLICT&&dup.operand(d,10)==10&&dup.finish(d)&&good.before==1);
        var increasing=new PrivateMitigationArbiter(true);var bad=new Sink(Root.F033_IRON_BRACE,11);var z=frame(List.of(bad));
        ok(increasing.head(z)==Entry.SELECTED&&increasing.operand(z,10)==10&&increasing.closed()&&bad.revoked==1);
        var doubleCall=new PrivateMitigationArbiter(true);var exact=new Sink(Root.F016_SHELL_GUARD,6);var twice=frame(List.of(exact));
        ok(doubleCall.head(twice)==Entry.SELECTED&&doubleCall.operand(twice,10)==6&&doubleCall.operand(twice,10)==10
            &&doubleCall.closed()&&exact.before==1&&exact.revoked==1&&!doubleCall.finish(twice));
        var hollow=new Sink(Root.F024_SNOW_HOLLOW,9);var newArbiter=new PrivateMitigationArbiter(true);
        var overlap=frame(List.of(hollow,a));ok(newArbiter.head(overlap)==Entry.CONFLICT&&newArbiter.operand(overlap,10)==10
            &&newArbiter.finish(overlap)&&hollow.before==0);
        var solo=frame(List.of(hollow));ok(newArbiter.head(solo)==Entry.SELECTED&&newArbiter.operand(solo,10)==9&&newArbiter.finish(solo)
            &&hollow.before==1&&hollow.after==1);
        var south=new PrivateMitigationArbiter(true);var southW=new Sink(Root.SOUTH_SUPPORT_WARD,8);var water=new Sink(Root.F088_WATER_ABSORB,9);
        var sf=frame(List.of(southW,water,a));ok(south.head(sf)==Entry.CONFLICT&&south.operand(sf,10)==10&&south.finish(sf)&&southW.before==0&&water.before==0);
        var real=frame(List.of(water));ok(south.head(real)==Entry.SELECTED&&south.operand(real,10)==9&&south.finish(real)&&water.after==1);
        System.out.println("PASS shared mitigation original-frame conflict, unchanged/early return, replay and nested/ambiguous retirement");
    }
}
