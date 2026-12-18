package origins.wildlife;
import static origins.wildlife.VictimLeasePolicy.*;
import java.util.UUID;
public final class VictimLeasePolicyTest {
 static UUID id(long i){return new UUID(0,i);}
 static void check(boolean valid){if(!valid)throw new AssertionError();}
 static Scope hit(long actor,long entity,long specimen,long session,long epoch,String world,String realm,long tick){
    return new Scope(id(actor),id(entity),id(specimen),id(session),id(epoch),world,realm,tick);
 }
 public static void main(String[] args){
    String w="minecraft:overworld",r="articuno";
    var a=new Lease(id(1),id(2),id(3),id(4),id(5),id(6),w,r,100,250);
    var b=new Lease(id(9),id(2),id(7),id(8),id(5),id(6),w,r,100,250);
    var first=hit(2,3,4,5,6,w,r,100); var second=hit(2,7,8,5,6,w,r,100);
    var ta=authorize(a,first).orElseThrow(); var tb=authorize(b,second).orElseThrow();
    check(ta.entity().equals(id(3)) && tb.entity().equals(id(7)) && ta.until()==200);
    check(authorize(a,second).isEmpty()); check(authorize(b,first).isEmpty());
    check(authorize(a,hit(2,7,4,5,6,w,r,100)).isEmpty());
    check(authorize(a,hit(2,3,8,5,6,w,r,100)).isEmpty());
    check(authorize(a,hit(2,3,4,9,6,w,r,100)).isEmpty());
    check(authorize(a,hit(2,3,4,5,9,w,r,100)).isEmpty());
    check(authorize(a,hit(9,3,4,5,6,w,r,100)).isEmpty());
    check(authorize(a,hit(2,3,4,5,6,"minecraft:the_nether",r,100)).isEmpty());
    check(authorize(a,hit(2,3,4,5,6,w,"zapdos",100)).isEmpty());
    check(authorize(a,hit(2,3,4,5,6,w,r,250)).isEmpty());
    var event=VictimObservation.verify(ta,new VictimObservation.Snapshot(id(2),id(3),id(4),100)).orElseThrow();
    check(matches(ta,event,100));check(!matches(tb,event,100));check(!matches(ta,event,101));check(!matches(null,event,100));
    var rejoined=authorize(new Lease(id(1),id(2),id(3),id(4),id(5),id(99),w,r,100,250),
        hit(2,3,4,5,99,w,r,100)).orElseThrow();
    var reloaded=authorize(new Lease(id(1),id(2),id(3),id(4),id(99),id(6),w,r,100,250),
        hit(2,3,4,99,6,w,r,100)).orElseThrow();
    check(!matches(rejoined,event,100));check(!matches(reloaded,event,100));
    System.out.println("17 lease assertions passed using data-only rows, no authenticated actors.");
 }
}
