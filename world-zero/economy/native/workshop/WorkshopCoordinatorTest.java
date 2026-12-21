package origins.workshop;
import java.nio.file.*;
import java.util.UUID;
final class WorkshopCoordinatorTest{
 static void need(boolean b){if(!b)throw new AssertionError("Workshop coordinator");}
 public static void main(String[] args)throws Exception{
  var e=WorkshopWire.parse(Files.readAllBytes(Path.of(args[0])));need(e!=null);var p=e.plan();
  var seat=new WorkshopAdmission.Seat(p.owner(),p.world(),p.session(),e.tick(),p.revision(),WorkshopAdmission.Realm.ZAPDOS,0,p.stage());
  var lease=new WorkshopAdmission.Lease(new UUID(0,9),p.nonce(),seat,e.tick()+40,WorkshopAdmission.ALL,WorkshopAdmission.Phase.STARTED);
  need(WorkshopCoordinator.permits(lease,seat,e));
  var wrongStage=new WorkshopAdmission.Seat(seat.owner(),seat.world(),seat.session(),seat.tick(),seat.revision(),seat.realm(),seat.leaves(),p.stage().equals(WorkshopAdmission.MAP)?WorkshopAdmission.PHYSICAL_MAP:WorkshopAdmission.MAP);
  need(!WorkshopCoordinator.permits(lease,wrongStage,e));var wrong=new WorkshopWire.Envelope(e.tick()+1,e.previous(),e.beforeProgress(),e.afterProgress(),p);need(!WorkshopCoordinator.permits(lease,seat,wrong));
  var prep=new WorkshopAdmission.Lease(lease.token(),lease.nonce(),seat,lease.expires(),lease.covered(),WorkshopAdmission.Phase.PREPARED);need(!WorkshopCoordinator.permits(prep,seat,e));
  need(WorkshopCoordinator.explicitReview(false,null,null,null,null,null).dispatch(null,null,e).toCompletableFuture().get()==null);
  System.out.println("PASS: exact STARTED lease/tick/wire coordinator policy; closed host");
 }
}
