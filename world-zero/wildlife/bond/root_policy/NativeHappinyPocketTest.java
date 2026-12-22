package origins.partybond.root;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeHappinyPocketTest{
 private static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var off=NativeHappinyPocket.candidateOnly(false,null,null,null,null,null,null,null,null,null);
    ok(off.cast(new Object(),0,false)==NativeHappinyPocket.State.OFF);
    var a=new V(0,80,0);ok(NativeHappinyPocket.separate(a,new V(5.01,80,0))&&!NativeHappinyPocket.separate(a,new V(5,80,0))&&!NativeHappinyPocket.separate(a,new V(1,85,0)));
    ok(NativeHappinyPocket.inside(new V(2.5,81,0),a,2.5)&&!NativeHappinyPocket.inside(new V(2.51,80,0),a,2.5));
    ok(NativeHappinyPocket.amount(1000,45,1000)==450&&NativeHappinyPocket.amount(1000,45,300)==300);
    System.out.println("PASS F074 OFF Pocket Recovery finite disjoint radius2.5 footprints, capped45%H");
 }
}
