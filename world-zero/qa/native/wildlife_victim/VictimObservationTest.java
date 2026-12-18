package origins.wildlife;
import static origins.wildlife.VictimObservation.*;
import java.util.UUID;
public final class VictimObservationTest {
 static UUID id(long n){return new UUID(0,n);}
 static void check(boolean passed){if(!passed) throw new AssertionError();}
 public static void main(String[] args){
  var live=new Ticket(id(1),id(2),id(3),id(4),id(5),id(6),200);
  var hit=new Snapshot(id(2),id(3),id(4),100);
  check(verify(live,hit).orElseThrow().equals(new Accepted(id(1),id(2),id(3),id(4),id(5),id(6),100,200)));
  check(verify(live,new Snapshot(id(8),id(3),id(4),100)).isEmpty());
  check(verify(live,new Snapshot(id(2),id(8),id(4),100)).isEmpty());
  check(verify(live,new Snapshot(id(2),id(3),id(8),100)).isEmpty());
  check(verify(live,new Snapshot(id(2),id(3),id(4),200)).isEmpty());
  check(verify(live,new Snapshot(id(2),id(3),id(4),99)).isEmpty());
  check(verify(live,new Snapshot(id(2),id(3),id(4),-1)).isEmpty());
  check(verify(null,hit).isEmpty());
  check(verify(live,null).isEmpty());
  check(verify(new Ticket(null,id(2),id(3),id(4),id(5),id(6),200),hit).isEmpty());
  System.out.println("10 pure policy assertions passed; no game objects or event bus were created.");
 }
}
