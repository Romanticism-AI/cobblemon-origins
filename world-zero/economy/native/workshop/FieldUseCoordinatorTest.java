package origins.workshop;
import java.util.*;
final class FieldUseCoordinatorTest{
 static void need(boolean b){if(!b)throw new AssertionError("closed native field coordinator");}
 public static void main(String[] args)throws Exception{
  UUID owner=new UUID(0,1),world=new UUID(0,2),session=new UUID(0,3),nonce=new UUID(0,4);
  var seat=new FieldUseAdmission.Seat(owner,world,session,100,0,1,WorkshopAdmission.Realm.ZAPDOS,"reedlock_poultice",3);
  var lease=new FieldUseAdmission.Lease(new UUID(0,5),nonce,seat,140,WorkshopAdmission.ALL,WorkshopAdmission.Phase.STARTED);
  var cells=Collections.<WorkshopNativeProjection.Cell>nCopies(41,null);var p=new FieldUseNativeProjection.Plan(owner,nonce,0,"reedlock_poultice",3,-1,-1,false,100,cells,cells,null);
  var mark=new FieldUseFabricReceipt.Mark(WorkshopNativeProjection.PHYSICAL_STAGE,owner.toString(),world.toString(),nonce.toString(),1,p.beforeSha(),p.afterSha(),List.of(),200);
  var i=new FieldUseCoordinator.Intent(p,mark);need(FieldUseCoordinator.permits(lease,seat,i));
  var wrong=new FieldUseFabricReceipt.Mark(mark.stage(),mark.owner(),mark.world(),mark.nonce(),2,mark.before(),mark.after(),mark.wear(),mark.speedUntil());need(!FieldUseCoordinator.permits(lease,seat,new FieldUseCoordinator.Intent(p,wrong)));
  var prep=new FieldUseAdmission.Lease(lease.token(),nonce,seat,140,lease.covered(),WorkshopAdmission.Phase.PREPARED);need(!FieldUseCoordinator.permits(prep,seat,i));need(FieldUseCoordinator.explicitReview(false,null,null,null,null,null).dispatch(null,null,i).toCompletableFuture().get()==null);
  System.out.println("PASS: exact field STARTED lease/marker coordinator, no registration");
 }
}
