package origins.nativeproof;
import java.nio.file.*;
import net.minecraft.class_243;
final class CorrectedFlightCorridorGateTest{
 public static void main(String[] args)throws Exception{
  var raw=Files.readAllBytes(Path.of(args[0]));var b=new CorrectedFlightCorridorGate.Book(raw);int n=0;
  for(var r:b.all()){if(r.waypoints().size()!=6||!r.waypoints().get(0).equals(r.waypoints().get(5)))throw new AssertionError();
   for(int i=0;i+1<r.waypoints().size();i++){if(!r.air().containsAll(CorrectedFlightCorridorGate.sweep(r,r.waypoints().get(i),r.waypoints().get(i+1))))throw new AssertionError();n++;}}
  if(n!=65)throw new AssertionError();var original=new class_243(1,2,3);if(CorrectedFlightCorridorGate.choose(null,()->original)!=original)throw new AssertionError();
  if(CorrectedFlightCorridorGate.candidate(false,null,null,null,null,null,null)!=null)throw new AssertionError();
  raw[0]^=1;try{new CorrectedFlightCorridorGate.Book(raw);throw new AssertionError();}catch(IllegalArgumentException expected){}
  System.out.println("PASS "+n+" exact native-flight corridor edges, 13 held physical sites, stock unmanaged target unchanged and candidate OFF");
 }
}
