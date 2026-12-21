package origins.partybond.root;
import java.util.*;
import static origins.partybond.root.ShroomishBedPulseBoard.*;
final class ShroomishBedPulseBoardTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args){var b=new ShroomishBedPulseBoard();var weak=UUID.randomUUID();var strong=UUID.randomUUID();var wb=UUID.randomUUID();var sb=UUID.randomUUID();var member=UUID.randomUUID();var body=new Object();var conn=new Object();var life=new Object();
        var a=new Offer(wb,weak,member,body,conn,life,180,40,true);var z=new Offer(sb,strong,member,body,conn,life,360,40,true);ok(b.select(List.of(a,z),40).equals(List.of(z)));
        ok(!b.paid(a,40)&&!b.paid(new Offer(sb,strong,member,body,conn,life,360,40,true),40)&&b.paid(z,40)&&!b.paid(a,40));var x=new Offer(wb,weak,member,body,conn,life,180,79,true);ok(b.select(List.of(x),79).isEmpty());
        var lower=new Offer(wb,weak,member,body,conn,life,180,80,true);var cap=new Offer(sb,strong,member,body,conn,life,360,120,false);ok(b.select(List.of(lower,cap),80).equals(List.of(lower)));var future=new Offer(sb,strong,member,body,conn,life,360,90,false);ok(b.select(List.of(lower,future),80).isEmpty());
        var next=new Offer(sb,strong,member,body,conn,life,360,90,true);ok(b.select(List.of(next),90).equals(List.of(next))&&b.paid(next,90));
        var bad=new Offer(wb,weak,member,new Object(),conn,life,180,90,true);ok(b.select(List.of(bad,next),90)==null&&b.select(List.of(next,next),90)==null);
        System.out.println("PASS F057 active strongest simultaneous/asynchronous suppression, exact recipient identity, 40t once-only effective payment");
    }
}
