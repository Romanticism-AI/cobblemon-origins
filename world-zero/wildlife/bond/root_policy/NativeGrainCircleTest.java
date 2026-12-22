package origins.partybond.root;
import static origins.partybond.root.NativeGrainCircle.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeGrainCircleTest{
 public static void main(String[] a)throws Exception{
  var off=candidateOnly(false,null,null,null,null,null,null,null,null,null);var z=new V(0,0,0);
  if(off.cast(new Object(),1,false)!=State.OFF||off.protection(null,null,1)!=null||off.advance(1)||amount(10000,25,5000)!=2500||amount(10000,25,500)!=500||!inside(new V(3,1,0),z,3)||inside(new V(3.001,0,0),z,3)||NativeGrainDotDebit.reduce(100)!=88||NativeGrainDotDebit.reduce(0)!=0)throw new AssertionError();
  System.out.println("PASS F077 Grain Circle OFF radius3, first 25%H capped, ordinary snapshotted DoT 12% postarmor");
 }
}
