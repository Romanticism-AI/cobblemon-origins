package origins.equipment;

import com.google.gson.JsonParser;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.SecretKey;
import net.minecraft.class_1799;
import net.minecraft.class_9280;
import net.minecraft.class_9334;
/** Exact review artifact selector. No client authorization, title migration, or issuance. */
final class Stage33BasicVisualIndex {
 static final String INDEX="faaf61e58801599115efc9adab112bccbf87d1e983fcce3761a69412e4a590d4";
 static final String PACK="d271f690f9df6641bdc01f53884a9c400416498c850248cb138c87a1088c3a94";
 private record Visual(int code,String carrier,String model){}
 private final Map<String,Visual> rows;
 Stage33BasicVisualIndex(byte[] raw,Stage33BasicNativeGear.Index basic)throws Exception{
  if(raw==null||basic==null||!INDEX.equals(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw))))throw new IllegalArgumentException("wrong exact optional visual index");
  var j=JsonParser.parseString(new String(raw,StandardCharsets.UTF_8)).getAsJsonObject();
  if(!"origins/stage33-basic-visual-index/1".equals(j.get("schema").getAsString())||!PACK.equals(j.get("packSHA256").getAsString())||!Stage33BasicNativeGear.INDEX.equals(j.get("basicIndex").getAsString())||j.get("mountAuthorized").getAsBoolean())throw new IllegalArgumentException("wrong preview scope");
  var all=new ArrayList<>(basic.identities());Collections.sort(all);var out=new TreeMap<String,Visual>();var slots=new HashSet<Integer>();
  for(var e:j.getAsJsonArray("rows")){
   var r=e.getAsJsonObject();String id=r.get("identity").getAsString(),c=r.get("carrier").getAsString(),model=r.get("modelSHA256").getAsString();
   int code=r.get("code").getAsInt(),i=Collections.binarySearch(all,id);
   if(i<0||code!=670000+2*i||!basic.previewCarrier(id,c)||!model.matches("[a-f0-9]{64}")||!slots.add(code)||!slots.add(code+1)||out.putIfAbsent(id,new Visual(code,c,model))!=null)throw new IllegalArgumentException("invalid exact Tier I model proposal");
  }
  if(out.size()!=42)throw new IllegalArgumentException("missing exact Tier I rows");rows=Map.copyOf(out);
 }
 Set<String> identities(){return rows.keySet();}
 class_1799 detachedPreview(Stage33BasicNativeGear.Index basic,String item,UUID owner,UUID serial,int grade,long epoch,SecretKey key){
  if(item==null)return null;var visual=rows.get(item);if(visual==null)return null;
  var s=Stage33BasicNativeGear.detached(basic,item,owner,serial,grade,epoch,key);if(s==null||!basic.previewCarrier(item,visual.carrier))return null;
  s.method_57379(class_9334.field_49637,new class_9280(visual.code));return s;
 }
 boolean exactPreview(Stage33BasicNativeGear.Index basic,class_1799 actual,SecretKey key){
  var identity=Stage33GearSlotProjection.identity(actual);if(identity==null||identity.family()!=null)return false;
  var expected=detachedPreview(basic,identity.item(),identity.owner(),identity.instance(),identity.grade(),identity.epoch(),key);
  return expected!=null&&class_1799.method_31577(expected,actual);
 }
 static boolean mounted(){return false;}
}
