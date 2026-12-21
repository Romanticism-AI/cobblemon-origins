package origins.partybond.root;
import java.util.*;
import static origins.partybond.root.SolosisPressureBook.*;
final class SolosisPressureBookTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args){var a=new SolosisPressureBook();var b=new SolosisPressureBook();var k=new Key(UUID.randomUUID(),UUID.randomUUID(),new Object());var k2=new Key(UUID.randomUUID(),UUID.randomUUID(),new Object());
        ok(a.grant(k,20)&&a.read(k).count()==1&&a.read(k).expires()==160&&b.read(k)==null);ok(a.grant(k,50)&&a.read(k).count()==2&&a.read(k).expires()==190&&a.grant(k,60)&&a.read(k).count()==2&&a.read(k).expires()==200);
        var stale=a.read(k);ok(a.decrement(stale,61)&&a.read(k).count()==1&&a.read(k).expires()==200);ok(a.grant(k2,61));var fresh=a.read(k);var m2=a.read(k2);
        ok(a.consume(List.of(stale,m2),61)==-1&&a.size()==2&&a.consume(List.of(fresh,fresh),61)==-1&&a.size()==2&&a.consume(List.of(fresh,m2),61)==2&&a.size()==0);
        ok(a.canGrantAll(List.of(k,k2))&&!a.canGrantAll(List.of(k,k))&&!a.canGrantAll(List.of(k,new Key(UUID.randomUUID(),k.pokemon(),new Object()))));ok(a.grant(k,70)&&a.alias(new Key(k.entity(),k.pokemon(),new Object()))&&a.alias(new Key(UUID.randomUUID(),k.pokemon(),new Object()))&&a.size()==1);a.purge(210,m->false);ok(a.size()==0);
        System.out.println("PASS F058 exact per-owner dual identity, capped 2 renewal, split decrement expiry, atomic no stale/duplicate collapse, expiry");
    }
}
