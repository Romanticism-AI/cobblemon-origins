package origins.equipment;
import java.util.*;
import java.nio.charset.StandardCharsets;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import com.google.gson.Gson;
final class Stage33BasicCraftRankProofTest{
 static int cases;static UUID u(int i){return new UUID(0,i);}static void n(boolean b){cases++;if(!b)throw new AssertionError("rank "+cases);}
 static Stage33BasicCraftRankProof.Signed sign(Map<String,Object> fields,SecretKeySpec key)throws Exception{
  var raw=new Gson().toJson(new TreeMap<>(fields)).getBytes(StandardCharsets.US_ASCII);var mac=Mac.getInstance("HmacSHA256");mac.init(key);mac.update((Stage33BasicCraftRankProof.SCHEMA+"\0").getBytes(StandardCharsets.US_ASCII));
  return new Stage33BasicCraftRankProof.Signed(raw,mac.doFinal(raw));
 }
 public static void main(String[] args)throws Exception{
  var scope=new Stage33GearOperationReceipt.Scope(u(1),u(2),u(3),u(4),u(5),Stage33GearOperationReceipt.STAGE,Stage33GearOperationReceipt.GEOMETRY);
  long tick=(1L<<33)+1;var detail=new Stage33BasicCraftReceipt.Detail("origins_equipment:articuno/frostpine_fur_hood","Articuno","Artisan",2,2,2,0,u(6),tick,1,"a".repeat(64),"b".repeat(64),Stage33BasicCraftProjection.INDEX,"f".repeat(64));
  var mark=new Stage33BasicCraftReceipt.Mark(scope,detail);
  var m=new TreeMap<String,Object>();m.put("schema",Stage33BasicCraftRankProof.SCHEMA);m.put("owner",u(1).toString());m.put("world",u(3).toString());m.put("deployment",u(4).toString());m.put("session",u(2).toString());m.put("nonce",u(5).toString());m.put("intent",Stage33BasicCraftReceipt.planSha(mark));m.put("item",detail.item());m.put("profession",detail.profession());m.put("professionXp",80);m.put("professionLevel",4);m.put("rank",2);m.put("observed",tick);m.put("expires",tick+20);m.put("sourceSha","c".repeat(64));
  var key=new SecretKeySpec("r".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");
  var good=sign(m,key);var proof=Stage33BasicCraftRankProof.verify(good,mark,tick+3,key);n(proof!=null&&proof.same(Stage33BasicCraftRankProof.verify(good,mark,tick+4,key)));
  n(Stage33BasicCraftRankProof.verify(good,mark,tick+21,key)==null);
  var bad=new TreeMap<>(m);bad.put("professionXp",79);n(Stage33BasicCraftRankProof.verify(sign(bad,key),mark,tick,key)==null);
  bad=new TreeMap<>(m);bad.put("professionLevel",5);n(Stage33BasicCraftRankProof.verify(sign(bad,key),mark,tick,key)==null);
  bad=new TreeMap<>(m);bad.put("rank",3);n(Stage33BasicCraftRankProof.verify(sign(bad,key),mark,tick,key)==null);
  bad=new TreeMap<>(m);bad.put("owner",u(7).toString());n(Stage33BasicCraftRankProof.verify(sign(bad,key),mark,tick,key)==null);
  bad=new TreeMap<>(m);bad.put("expires",tick+41);n(Stage33BasicCraftRankProof.verify(sign(bad,key),mark,tick,key)==null);
  n(Stage33BasicCraftRankProof.verify(new Stage33BasicCraftRankProof.Signed(good.raw(),new byte[32]),mark,tick,key)==null);
  System.out.println("Basic rank golden="+new String(good.raw(),StandardCharsets.US_ASCII));
  System.out.println("Basic rank tag="+HexFormat.of().formatHex(good.tag()));
  System.out.println("PASS "+cases+" exact signed earned rank/level/receipt scope and clock; no rank writer");
 }
}
