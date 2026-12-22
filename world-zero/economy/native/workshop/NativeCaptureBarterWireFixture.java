package origins.workshop;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.class_155;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
/** Test-only cross-language golden. Synthetic APR/Ball/file proof, actual
 * detached vanilla raw/metal digest. Never creates a private JointProof. */
final class NativeCaptureBarterWireFixture{
 static String str(JsonObject o,String k){return o.get(k).getAsString();}
 static List<Integer> ints(JsonObject o,String k){var out=new ArrayList<Integer>();for(var e:o.getAsJsonArray(k))out.add(e.getAsInt());return out;}
 static List<NativeCaptureSupplyProjection.Cell> cells(JsonObject o){
  var rows=new ArrayList<NativeCaptureSupplyProjection.Cell>();for(var e:o.getAsJsonArray("cells")){
   if(e.isJsonNull()){rows.add(null);continue;}var v=e.getAsJsonObject();rows.add(new NativeCaptureSupplyProjection.Cell(str(v,"item"),str(v,"digest"),v.get("count").getAsInt(),v.get("plain_stock").getAsBoolean()));
  }return rows;
 }
 static NativeCaptureBarterProjection.Side side(JsonObject p){
  var b=p.getAsJsonObject("before");var a=p.getAsJsonObject("after");
  return new NativeCaptureBarterProjection.Side(str(b,"owner"),ints(b,"credits"),ints(a,"credits"),cells(b),cells(a));
 }
 static NativeCaptureBarterReceipt.Mark mark(JsonObject p,JsonObject f,JsonObject r,String side,String intent,List<String> digests,long tick){
  var s=side(p);var before=p.getAsJsonObject("before");var after=p.getAsJsonObject("after");
  var i=new NativeCaptureBarterReceipt.Identity(s.owner(),str(f,"world"),str(f,"deployment"),str(f,"session"),str(f,"nonce"),str(r,"trade"),str(r,"realm"),side,intent,FinalPhysicalStageScope.digest(FinalGatherXpWire.canonical(f)),after.get("revision").getAsLong(),f.get("revision").getAsLong(),tick,NativeCaptureBarterReceipt.STOCK_SOURCE);
  return NativeCaptureBarterReceiptTest.mark(i,s,str(before,"last_nonce"),digests);
 }
 static JsonObject fixtureSide(NativeCaptureBarterReceipt.Mark m,String file)throws Exception{
  var raw=NativeCaptureBarterReceipt.wire(m,file);var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec("z".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256"));mac.update((NativeCaptureBarterReceipt.WIRE+"\0").getBytes(StandardCharsets.US_ASCII));
  var out=new JsonObject();out.addProperty("raw",new String(raw,StandardCharsets.US_ASCII));out.addProperty("tag",HexFormat.of().formatHex(mac.doFinal(raw)));return out;
 }
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var root=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonObject();var p=root.getAsJsonObject("plan");var a=root.getAsJsonObject("apricornFence");var b=root.getAsJsonObject("metalFence");var r=p.getAsJsonObject("request");
  var digests=new ArrayList<String>();for(var v:p.getAsJsonArray("stockDigests"))digests.add(v.getAsString());
  var stock=new TreeMap<String,String>();for(int i=0;i<4;i++)stock.put(NativeCaptureSupplyProjection.ITEMS.get(i),digests.get(i));
  if(!stock.get(NativeCaptureBallStock.RAW).equals(NativeCaptureBallStock.unitDigest(NativeCaptureBallStock.RAW,reg))||!stock.get(NativeCaptureBallStock.METAL).equals(NativeCaptureBallStock.unitDigest(NativeCaptureBallStock.METAL,reg)))throw new AssertionError("not actual detached vanilla stock digests");
  var x=side(p.getAsJsonObject("apricorn"));var y=side(p.getAsJsonObject("metal"));if(!NativeCaptureBarterProjection.valid(new NativeCaptureBarterProjection.Plan(str(r,"world"),str(r,"trade"),x,y),stock))throw new AssertionError("native dual projection differs");
  String intent=FinalPhysicalStageScope.digest(FinalGatherXpWire.canonical(p));
  if(!str(a,"intent").equals(intent)||!str(b,"intent").equals(intent))throw new AssertionError("Java/Python canonical intent differs");
  long tick=root.get("tick").getAsLong();var ma=mark(p.getAsJsonObject("apricorn"),a,r,"apricorn",intent,digests,tick);var mb=mark(p.getAsJsonObject("metal"),b,r,"metal",intent,digests,tick);
  if(!NativeCaptureBarterReceipt.pair(ma,mb))throw new AssertionError("native pair scope");
  var out=new JsonObject();out.addProperty("fixtureOnly",true);out.addProperty("nativeSavedProof",false);out.add("apricorn",fixtureSide(ma,"e".repeat(64)));out.add("metal",fixtureSide(mb,"f".repeat(64)));
  System.out.println("CAPTURE_BARTER_WIRE_GOLDEN "+out);
 }
}
