package origins.partybond.root;
import java.util.UUID;
import origins.partybond.root.SolosisPressureBook.Key;
final class WeedleVenomBookTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args){var a=new WeedleVenomBook();var b=new WeedleVenomBook();var k=new Key(UUID.randomUUID(),UUID.randomUUID(),new Object());
        ok(a.grant(k,1)&&a.grant(k,2)&&a.grant(k,3)&&a.grant(k,4)&&a.read(k).count()==3&&a.read(k).expires()==144&&b.read(k)==null);
        var d=a.read(k);ok(a.consume(d,1,5)==1&&a.read(k).count()==2&&a.read(k).expires()==144&&a.consume(d,1,5)==-1);ok(a.consume(a.read(k),2,5)==2&&a.size()==0);
        ok(a.grant(k,6)&&a.alias(new Key(UUID.randomUUID(),k.pokemon(),new Object()))&&a.consume(a.read(k),1,146)==-1);a.purge(146,q->false);ok(a.size()==0);
        System.out.println("PASS F062 exact own 3 doses renewal/140t, one or all atomic identity consume, stale/cross-entity aliases refused");}
}
