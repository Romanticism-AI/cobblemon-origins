package origins.nativeproof;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Detached interoperability: Java-produced request, separately authorized
 * Python Ed25519 signer, production Java wire and signature verification. */
public final class CorrectedWoodlandBootSignerTest {
 private static void need(boolean b){if(!b)throw new AssertionError("exact independent boot signature wire");}
 public static void main(String[] args)throws Exception{
  if(args.length!=2)throw new IllegalArgumentException("request|response path");
  var q=CorrectedWoodlandBootSpoolTest.request(3);
  if("request".equals(args[0])){Files.write(Path.of(args[1]),CorrectedWoodlandBootSpool.requestBytes(q));return;}
  var path=Path.of(args[1]);var actual=CorrectedWoodlandBootSpool.parse(q,Files.readAllBytes(path));var pins=Files.readAllLines(Path.of(args[1]+".pins"));
  need(pins.size()==3&&new HashSet<>(pins).size()==3);
  var ob=actual.operatorBinding();var ac=actual.compositionActivation();var of=actual.ownerFenceActivation();
  need(CorrectedWoodlandBootCoordinator.responseMatches(q,actual,java.time.Instant.now().getEpochSecond()));
  byte[] binding=CorrectedWoodlandRuntimeOperator.binding(q.scope(),q.adapters(),q.permitSha(),q.markerSha(),q.stableLoadedIdentity(),q.boot().toString(),pins.get(1),pins.get(0),ob.issued(),ob.expires());
  need(CorrectedWoodlandRuntimeOperator.verified(ob.raw(),binding,ob.signature(),ob.publicDer(),pins.get(0)));
  byte[] activation=CorrectedWoodlandRuntimeComposition.activation(q.scope(),q.adapters(),q.permitSha(),q.markerSha(),q.stableLoadedIdentity(),q.boot().toString(),ac.issued(),ac.expires());
  need(Arrays.equals(ac.raw(),activation)&&CorrectedWoodlandRuntimeComposition.signature(activation,ac.signature(),ac.publicDer(),pins.get(1)));
  var m=CorrectedNativeOwnerFence.class.getDeclaredMethod("activationPayload",CorrectedNativeOwnerFence.Scope.class,String.class,String.class,long.class,long.class);need(m.trySetAccessible());
  byte[] fence=(byte[])m.invoke(null,q.scope(),q.permitSha(),q.markerSha(),of.issued(),of.expires());
  need(Arrays.equals(of.raw(),fence)&&CorrectedWoodlandRuntimeComposition.signature(fence,of.signature(),of.publicDer(),pins.get(2)));
  need(!CorrectedWoodlandRuntimeComposition.signature(fence,of.signature(),of.publicDer(),pins.get(0)));
  need(!CorrectedWoodlandRuntimeComposition.signature(activation,ob.signature(),ac.publicDer(),pins.get(1)));
  System.out.println("PASS exact native Java request, Python master-authorized three independent Ed25519 signatures, Java production wire/payload/pin verification; detached OFF");
 }
}
