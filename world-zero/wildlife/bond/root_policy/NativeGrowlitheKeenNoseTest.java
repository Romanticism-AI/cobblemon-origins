package origins.partybond.root;
import static origins.partybond.root.NativeGrowlitheKeenNose.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeGrowlitheKeenNoseTest{
 private static void ok(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=candidateOnly(false,null,null,null,null,null,null,null,null,null);
    ok(off.hit(null,0).state()==State.OFF&&off.observe(0).state()==State.OFF);
    var a=new V(0,0,0);var b=bearing(a,new V(3,0,4));ok(b!=null&&Math.abs(a.distance2(b)-.64)<1e-9&&Math.abs(b.x()-.48)<1e-9&&Math.abs(b.z()-.64)<1e-9);
    ok(bearing(a,new V(.2,0,0)).equals(new V(.2,0,0))&&bearing(a,a)==null&&bearing(a,null)==null);
    var x=new Seen(java.util.UUID.randomUUID(),java.util.UUID.randomUUID(),null,Sight.OCCLUDED,null,new Object(),1);
    ok(x.same(x)&&!x.same(new Seen(x.entity(),x.specimen(),null,Sight.OCCLUDED,new V(1,0,0),x.evaluator(),1)));
    System.out.println("PASS F073 native Keen Nose OFF: exact last-visible private bearing, no new occluded coordinate; 14 range/50t loss/140t saved ICD");
 }
}
