package origins.workshop;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
final class CorrectedLockbankDiscoveryWireTest{
 static void need(boolean v){if(!v)throw new AssertionError("exact corrected Reedglass discovery");}
 public static void main(String[] args)throws Exception{
  var sc=new CorrectedNativeOwnerFence.Scope(new UUID(0,1),new UUID(0,2),CorrectedCaptureStockReceipt.STAGE,CorrectedCaptureStockReceipt.GEOMETRY,CorrectedCaptureStockReceipt.PACKSET,"a".repeat(64));var boot=new UUID(0,777);var key=new SecretKeySpec("Z".repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");
  need(!CorrectedLockbankDiscoveryProof.position(0,0,0)&&!CorrectedLockbankDiscoveryProof.position(Double.NaN,0,0)&&CorrectedLockbankDiscoveryProof.position(1534.5,69.1,672.5));
  byte[] raw=CorrectedLockbankDiscoveryProof.wire(sc,boot,new UUID(0,3),new UUID(0,4),"b".repeat(64),"c".repeat(64),3,1L<<34,999,1534.5,69.1,672.5);
  System.out.println("CORRECTED_LOCKBANK_DISCOVERY_GOLDEN "+HexFormat.of().formatHex(raw)+":"+HexFormat.of().formatHex(CorrectedLockbankDiscoveryProof.seal(raw,key)));
 }
}
