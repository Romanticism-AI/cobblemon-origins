package origins.partybond.root;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeGibleEdgeLeapTest{
 private static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
    var pair=new GibleFissureLine.Pair(new V(-2.5,80,0),new V(2.5,80,0));
    ok(GibleLeapCrossing.crosses(new V(0,80,-2),new V(0,80,2),pair));
    ok(!GibleLeapCrossing.crosses(new V(3,80,-2),new V(3,80,2),pair));
    ok(!GibleLeapCrossing.crosses(new V(0,81,-2),new V(0,81,2),pair));
    ok(!GibleLeapCrossing.crosses(new V(0,80,0),new V(0,80,2),pair));
    System.out.println("PASS F072 detached exact own finite line crossing excludes start-only, beyond-cap and above-line");
 }
}
