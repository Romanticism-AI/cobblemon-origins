package origins.workshop;
import java.util.concurrent.CompletableFuture;
final class FieldUseLocalIpcTest{
 public static void main(String[] args){
  var pipe=new FieldUseLocalIpc();var game=new Thread();
  if(!pipe.exchange(System.in,System.out,game,5000,e->CompletableFuture.completedFuture(new FieldUseFabricReceipt.Proof("e".repeat(64),e.intent().mark())))||pipe.exchange(System.in,System.out,game,5000,e->null))throw new AssertionError("field pipe");
  System.err.println("PASS: current field native inherited private HMAC pipe once");
 }
}
