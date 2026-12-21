package origins.workshop;
import java.util.concurrent.CompletableFuture;
final class WorkshopLocalIpcTest{
 public static void main(String[] args)throws Exception{
  var fixture=new WorkshopLocalIpc();Thread game=new Thread();
  boolean success=fixture.exchange(System.in,System.out,game,5000,e->CompletableFuture.completedFuture(new WorkshopFabricReceipt.DurableProof("f".repeat(64),WorkshopFabricReceipt.mark(e.plan(),e.afterProgress()))));
  if(!success||fixture.exchange(System.in,System.out,game,5000,e->null))throw new AssertionError("private Workshop fixture");
  System.err.println("PASS: native Workshop dedicated inherited pipe once");
 }
}
