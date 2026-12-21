package origins.iceglass;
import java.util.*;
import java.nio.file.*;
final class IceglassCurrentCoordinatorTest{
 static void need(boolean b){if(!b)throw new AssertionError("current commercial composite");}
 public static void main(String[] args)throws Exception{
  var plan=IceglassNativeWire.decodePlan(Files.readAllBytes(Path.of(args[0])));need(plan!=null&&plan.beforeSeat().geometry().equals(IceglassAdmission.CURRENT_GEOMETRY));
  var s=plan.beforeSeat();var lease=new IceglassAdmission.Lease(new UUID(0,9),plan.nonce(),s,s.tick()+40,IceglassAdmission.ALL,IceglassAdmission.Phase.STARTED);
  need(IceglassCurrentCoordinator.permits(lease,plan,s));var old=new IceglassNativeRead.Seat(s.owner(),s.session(),s.world(),s.tick(),s.revision());need(!IceglassCurrentCoordinator.permits(lease,plan,old));
  var oldPlan=new IceglassNativeMutation.Plan(plan.nonce(),old,plan.selected(),plan.beforeSha(),plan.afterSha(),plan.before(),plan.after());need(!IceglassCurrentCoordinator.permits(lease,oldPlan,s));
  need(IceglassCurrentCoordinator.explicitReview(false,null,null,null,null,null).dispatch(null,null,plan).toCompletableFuture().get()==null);
  System.out.println("PASS: current commercial exact STARTED stage coordinator policy, closed host");
 }
}
