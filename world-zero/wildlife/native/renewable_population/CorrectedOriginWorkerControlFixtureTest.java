package origins.nativeproof;
import java.util.*;
import java.nio.file.*;
import javax.crypto.spec.SecretKeySpec;
import java.util.concurrent.atomic.AtomicBoolean;
/** Consumes Python actual SQLite-generated detached frame. No client/actor. */
public final class CorrectedOriginWorkerControlFixtureTest {
 public static void main(String[] args)throws Exception{
  if(!new String(CorrectedOriginWire.canonical(Map.of("fresh",true,"tag","a+b/=","#armed/owca_gate",0)),java.nio.charset.StandardCharsets.US_ASCII).equals("{\"#armed/owca_gate\":0,\"fresh\":true,\"tag\":\"a+b/=\"}"))throw new AssertionError("Python exact ASCII boolean, score holder and Base64 wire");
  if(CorrectedStarterServiceInput.actualPath())throw new AssertionError("detached synthetic repair input must be denied");
  var scope=new CorrectedOriginScope(new UUID(0,2),new UUID(0,1),Woodland43NativeRoster.PINS.get("geometry"),Woodland43NativeRoster.REVIEW_STAGE,Full43NativeRoster.PINS.get("providerPackset"),FiftyStage33Roster.POLICY,FiftyStage33Roster.ARCHIVE,CorrectedOriginScope.PAIR,CorrectedOriginScope.SOLO);
  byte[] b=Files.readAllBytes(Path.of(args[0]));byte[] raw=Arrays.copyOfRange(b,32,b.length),tag=Arrays.copyOf(b,32),key=new byte[32];Arrays.fill(key,(byte)'F');var control=new CorrectedOriginWorkerControl(scope,new UUID(0,9),Thread.currentThread(),new SecretKeySpec(key,"HmacSHA256"));
  if(control.install(raw,tag))throw new AssertionError("native thread verification forbidden");
  var accepted=new AtomicBoolean();var worker=new Thread(()->accepted.set(control.install(raw,tag)));worker.start();worker.join();if(!accepted.get())throw new AssertionError("valid actual Python journal frame");
  long tick=(1L<<33)+9;var row=control.current(new UUID(0,3),new UUID(0,4),tick);if(row==null||row.fresh()||row.origin()==null||!row.emptyTalent()||row.guardianClass()!=null||row.permits().size()!=1||control.current(new UUID(0,3),new UUID(0,5),tick)!=null||control.current(new UUID(0,3),new UUID(0,4),tick+21)!=null)throw new AssertionError("exact settled actor session / clock");
  var mutated=row.origin().raw();mutated[0]^=1;if(Arrays.equals(mutated,row.origin().raw()))throw new AssertionError("mutable native bytes");
  worker=new Thread(()->accepted.set(control.install(raw,tag)));worker.start();worker.join();if(accepted.get())throw new AssertionError("replayed frame");
  if(args.length>1){
   byte[] gb=Files.readAllBytes(Path.of(args[1]));var g=new CorrectedOriginWorkerControl(scope,new UUID(0,9),Thread.currentThread(),new SecretKeySpec(key,"HmacSHA256"));worker=new Thread(()->accepted.set(g.install(Arrays.copyOfRange(gb,32,gb.length),Arrays.copyOf(gb,32))));worker.start();worker.join();var gr=g.current(new UUID(0,3),new UUID(0,4),(1L<<33)+60);
   if(!accepted.get()||gr==null||!gr.emptyTalent()||gr.guardianClass()==null||gr.origin()==null||Arrays.equals(gr.guardianClass().raw(),gr.origin().raw()))throw new AssertionError("distinct exact historical Guardian CLASS and current role6 MOUTH");
  }
  System.out.println("Python SQLite exact settled origin frame: 9 + optional Guardian lineage checks PASS (detached, no client)");
 }
}
