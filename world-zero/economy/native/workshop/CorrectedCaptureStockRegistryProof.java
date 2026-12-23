package origins.workshop;
import com.google.gson.*;
import com.mojang.serialization.JsonOps;
import java.util.*;
import java.nio.charset.StandardCharsets;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import net.minecraft.class_1799;
import net.minecraft.class_3218;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Only actual loaded full Cobblemon registry in exact native corrected scope
 * can construct opaque registry proof. Detached vanilla fixtures must refuse. */
public final class CorrectedCaptureStockRegistryProof{
 public static final String DOMAIN="ORIGINS-STAGE33-CORRECTED-CAPTURE-STOCK-REGISTRY-V1",MODE_UNIT="000b351d1d7b0acd3c4f4159873bcbf2039cc572b4fcd9cf0de4bf3de79ec567";
 public static final class Proof{
  private final byte[] raw;
  private Proof(byte[] r){raw=r.clone();}
  public byte[] canonical(){return raw.clone();}
  public byte[] seal(SecretKey key)throws Exception{
   if(key==null||key.getEncoded()==null||key.getEncoded().length!=32||!"HmacSHA256".equals(key.getAlgorithm()))throw new IllegalArgumentException("independent actual registry key");
   var mac=Mac.getInstance("HmacSHA256");mac.init(key);return mac.doFinal(raw);
  }
 }
 private static String modeUnit(class_1799 stack,class_3218 w){
  var encoded=class_1799.field_24671.encodeStart(w.method_30349().method_57093(JsonOps.INSTANCE),stack.method_46651(1)).result().orElse(null);if(encoded==null)return null;
  byte[] prefix="ORIGINS-STAGE33-CORRECTED-POKE-BALL-UNIT-V1\0".getBytes(StandardCharsets.US_ASCII),json=FinalGatherXpWire.canonical(encoded);
  var both=Arrays.copyOf(prefix,prefix.length+json.length);System.arraycopy(json,0,both,prefix.length,json.length);return FinalPhysicalStageScope.digest(both);
 }
 static boolean exactLoadedRegistry(class_3218 w){try{if(w==null||!w.method_8503().method_18854())return false;var reg=w.method_30349();var ball=NativeCaptureBallStock.stock(NativeCaptureBallStock.BALL,1);return NativeCaptureBallStock.fingerprints(reg)!=null&&ball!=null&&NativeCaptureNurseryPalette.fullNative(reg)&&MODE_UNIT.equals(modeUnit(ball,w));}catch(RuntimeException|LinkageError refused){return false;}}
 public static Proof observe(class_3218 w,CorrectedNativeOwnerFence fence){
  if(w==null||fence==null||!w.method_8503().method_18854())return null;
  try{
   var scope=fence.scope();if(!CorrectedCaptureStockReceipt.STAGE.equals(scope.stage())||!CorrectedCaptureStockReceipt.GEOMETRY.equals(scope.geometry())||!CorrectedCaptureStockReceipt.PACKSET.equals(scope.packset())||!fence.accepts(w.method_8503(),scope))return null;
   var reg=w.method_30349();var units=NativeCaptureBallStock.fingerprints(reg);var ball=NativeCaptureBallStock.stock(NativeCaptureBallStock.BALL,1);
   if(units==null||ball==null||!NativeCaptureNurseryPalette.fullNative(reg)||!MODE_UNIT.equals(modeUnit(ball,w)))return null;
   var s=new JsonObject();s.addProperty("deployment",scope.deployment().toString().replace("-",""));s.addProperty("world",scope.world().toString().replace("-",""));s.addProperty("archive",scope.geometry());s.addProperty("stage",scope.stage());s.addProperty("packset",scope.packset());s.addProperty("policy","1250634fb849a9e41ca7d46e4f420842ab413078e124acc25d1b4fbc2a4f6296");s.addProperty("geometryBasis","cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e");s.addProperty("pairSelection","ee966285b6d20f836d5dcadddf54b662158964a1f21cd4f612517b313c651af1");s.addProperty("soloSelection","cdb955c8a9795a2ffd6d2b4ad89c040b34deb0c2667c0a81c058992cd80e4b09");s.addProperty("modeSchema","corrected-woodland-ordinary-and-capture-v1");s.addProperty("populationPolicy","bd48999fcb94d4facdf429224ebeffe89bc9424d9ddebf72443a43496d9c8e74");
   var o=new JsonObject();o.add("scope",s);o.addProperty("source",CorrectedCaptureStockReceipt.SOURCE);var u=new JsonObject();units.forEach(u::addProperty);o.add("units",u);o.addProperty("modeUnit",MODE_UNIT);var a=new JsonArray();a.add(DOMAIN);a.add(o);return new Proof(FinalGatherXpWire.canonical(a));
  }catch(RuntimeException|LinkageError refused){return null;}
 }
 private CorrectedCaptureStockRegistryProof(){}
}
