package origins.partybond.root;
import static origins.partybond.root.NativeHappinyTravel.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativeHappinyTravelTest{
 public static void main(String[] a)throws Exception{
  var off=candidateOnly(false,null,null,null,null,null,null,null,null,null);
  if(off.cast(new Object(),1,false)!=State.OFF||off.advance(1)||amount(10000,20,4000)!=2000||amount(10000,20,500)!=500||amount(10000,20,0)!=0||!inside(new V(3,0,0),new V(0,0,0),3)||inside(new V(3.001,0,0),new V(0,0,0),3)||inside(new V(0,1.51,0),new V(0,0,0),3)||NativeStage33ClassPaceBank.Source.F074_TRAVEL.duration!=40||!NativeStage33ClassPaceBank.Source.F074_TRAVEL.allows(12)||NativeStage33ClassPaceBank.Source.F074_TRAVEL.allows(8))throw new AssertionError();
  System.out.println("PASS F074 Travel Care OFF 20%H/capped, ray area3,12% pace/40t");
 }
}
